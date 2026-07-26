"""
工作流注入器 (WorkflowInjector)
=================================

核心定位：
  修改 ComfyUI 工作流 JSON，将角色锚点图注入为 img2img 参考。
  在不破坏原工作流结构的前提下，动态添加/替换节点和连线。

设计原则：
  - 输入是完整工作流 JSON，输出也是完整工作流 JSON
  - 非破坏性：只添加节点，不删除原节点
  - 可配置：由用户指定哪个 KSampler 作为注入点
"""

import json
import copy
from typing import Dict, Any, Optional


# 注入时新增的节点 ID 起始值，避免与原工作流冲突
_INJECT_NODE_BASE = 9000


def inject_img2img_reference(
    workflow: dict,
    reference_image_path: str,
    target_sampler_id: str = "6",
    inject_base: int = _INJECT_NODE_BASE,
) -> dict:
    """
    在 ComfyUI 工作流中注入图生图参考节点。

    原理：
        1. 添加 LoadImage 节点加载参考图
        2. 添加 VAEEncode 节点将参考图编码为 latent
        3. 将原 KSampler 的 latent_image 输入改为指向新的 VAEEncode
        4. 调整 KSampler 的 denoise 参数（<1.0 表示基于参考图重绘）

    Args:
        workflow: 原始工作流 JSON（API 格式，节点 ID 为 key）
        reference_image_path: 参考图路径（相对于 ComfyUI 的 input 目录）
        target_sampler_id: 目标 KSampler 的节点 ID
        inject_base: 新增节点 ID 起始值

    Returns:
        修改后的工作流 JSON
    """
    workflow = copy.deepcopy(workflow)

    nid = inject_base
    load_image_id = str(nid); nid += 1
    vae_encode_id = str(nid); nid += 1

    # 获取原 VAE 来源（从 VaeDecoder 或 VaeLoader 反查）
    vae_source = _find_vae_source(workflow, target_sampler_id)

    # 添加 LoadImage 节点
    workflow[load_image_id] = {
        "class_type": "LoadImage",
        "inputs": {
            "image": reference_image_path
        },
        "_meta": {
            "title": "[MSE] 角色锚点参考图"
        }
    }

    # 添加 VAEEncode 节点
    vae_encode_inputs = {
        "pixels": [load_image_id, 0],  # 来自 LoadImage 的输出
    }
    if vae_source:
        vae_encode_inputs["vae"] = vae_source
    workflow[vae_encode_id] = {
        "class_type": "VAEEncode",
        "inputs": vae_encode_inputs,
        "_meta": {
            "title": "[MSE] 参考图编码"
        }
    }

    # 替换目标 KSampler 的 latent_image 输入
    target = workflow.get(target_sampler_id)
    if target:
        target["inputs"]["latent_image"] = [vae_encode_id, 0]
        # 强制 denoise < 1.0 以启用图生图模式
        if "denoise" in target["inputs"]:
            current = target["inputs"]["denoise"]
            if isinstance(current, (int, float)) and current >= 1.0:
                target["inputs"]["denoise"] = 0.7
        elif "noise" in target["inputs"]:
            pass  # Flux 等架构用 noise 控制，保留原样

    return workflow


def inject_lora(
    workflow: dict,
    lora_name: str,
    lora_strength: float = 0.8,
    target_model_output: tuple = None,
    inject_base: int = _INJECT_NODE_BASE + 10,
) -> dict:
    """
    在工作流中注入 LoRA 加载节点。

    Args:
        workflow: 原始工作流 JSON
        lora_name: LoRA 文件名（不含路径）
        lora_strength: LoRA 权重
        target_model_output: (node_id, output_index) 指定插入位置
        inject_base: 新增节点 ID 起始值

    Returns:
        修改后的工作流 JSON
    """
    workflow = copy.deepcopy(workflow)
    nid = inject_base
    lora_id = str(nid)

    # 如果没有指定目标模型输出，尝试自动查找 CheckpointLoader 或 UNETLoader 的输出
    if target_model_output is None:
        target_model_output = _find_model_output(workflow)

    if target_model_output is None:
        raise ValueError("无法自动定位模型加载节点，请手动指定 target_model_output")

    workflow[lora_id] = {
        "class_type": "LoraLoader",
        "inputs": {
            "model": list(target_model_output),
            "clip": [target_model_output[0], 1] if target_model_output[1] == 0 else ["0", 0],
            "lora_name": lora_name,
            "strength_model": lora_strength,
            "strength_clip": lora_strength,
        },
        "_meta": {
            "title": f"[MSE] LoRA: {lora_name}"
        }
    }

    # 找到所有引用原模型输出的 KSampler，重定向到 LoRA 输出
    for node_id, node in workflow.items():
        if node_id == lora_id:
            continue
        if isinstance(node, dict):
            for input_key, input_val in node.get("inputs", {}).items():
                if (isinstance(input_val, list) and len(input_val) == 2
                        and input_val[0] == str(target_model_output[0])
                        and input_val[1] == target_model_output[1]):
                    node["inputs"][input_key] = [lora_id, 0]

    return workflow


def _find_vae_source(workflow: dict, sampler_id: str) -> Optional[list]:
    """从工作流中查找 VAE 来源（VAELoader 或已连接的 VAE 节点）"""
    for node_id, node in workflow.items():
        if node.get("class_type") == "VAELoader":
            return [node_id, 0]
        if node.get("class_type") == "VAEDecode":
            vae_input = node.get("inputs", {}).get("vae")
            if isinstance(vae_input, list) and len(vae_input) == 2:
                return vae_input
    return None


def _find_model_output(workflow: dict) -> Optional[tuple]:
    """自动查找主模型加载节点的输出"""
    for node_id, node in workflow.items():
        ct = node.get("class_type", "")
        if ct in ("CheckpointLoaderSimple", "UNETLoader"):
            return (node_id, 0)
    return None
