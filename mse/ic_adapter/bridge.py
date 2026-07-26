"""
IC 适配桥 (ICBridge)
======================

核心定位：
  在 Infinite-Canvas 的智能画布和 MSE 核心模块之间建立连接。
  不修改 IC 源码，通过IC的 API 接口和智能画布的节点系统对接。

实现方式：
  1. 通过 IC 的 Python API (/api/canvas-comfy-tasks) 提交生成任务
  2. 通过写 canvas JSON 数据在画布里创建/修改节点
  3. 读取 IC 的 project/canvas 文件来获取画布状态

使用前提：
  - Infinite-Canvas 的后端 (main.py) 正在运行
  - ComfyUI 后端正在运行且已在 IC 中配置

设计原则：
  - 所有对 IC 的操作都通过文件 API（读/写 JSON）或 HTTP API
  - 不 import 任何 IC 内部模块，保持松耦合
"""

import json
import os
import time
from typing import List, Optional, Dict, Any
from dataclasses import asdict

# MSE 核心
from ..core.character_anchor import CharacterRegistry, CharacterProfile, LoraConfig
from ..core.storyboard_generator import StoryboardGenerator, Shot
from ..formats.manga_archive import MangaArchive, MangaProject, GenerationRecord


# ── 路径配置 ──────────────────────────────────────────────────
# 这些路径需要用户根据自己的环境修改
DEFAULT_IC_DATA_DIR = os.path.expanduser("E:/Infinite-Canvas/data")
DEFAULT_COMFYUI_OUTPUT_DIR = os.path.expanduser("E:/ComfyUI-aki-v3/output")
DEFAULT_WORKFLOWS_DIR = os.path.expanduser("E:/Infinite-Canvas/workflows")


# ── IC 工作流配置读写 ──────────────────────────────────────────

def load_ic_workflow_config(workflow_name: str, workflows_dir: str = DEFAULT_WORKFLOWS_DIR) -> Optional[dict]:
    """
    加载 IC 工作流的 .config.json。

    IC 的工作流以两个文件表示：
      - {name}.json          实际的 ComfyUI API 工作流
      - {name}.config.json   描述字段的配置文件
    """
    config_path = os.path.join(workflows_dir, f"{workflow_name}.config.json")
    if not os.path.exists(config_path):
        # 尝试把 name 本身当完整文件名
        config_path = os.path.join(workflows_dir, workflow_name)
        if not config_path.endswith(".config.json"):
            config_path = config_path.replace(".json", ".config.json")
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def load_ic_workflow_json(workflow_name: str, workflows_dir: str = DEFAULT_WORKFLOWS_DIR) -> Optional[dict]:
    """加载 IC 工作流的实际 JSON（ComfyUI API 格式）"""
    wf_path = os.path.join(workflows_dir, workflow_name)
    if not wf_path.endswith(".json"):
        wf_path += ".json"
    if os.path.exists(wf_path):
        with open(wf_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


# ── 项目场景构建 ──────────────────────────────────────────────

class SceneBuilder:
    """
    场景构建器 —— 从 MSE 模型到 IC 可执行的生成任务。

    典型用法：
        1. 注册角色锚点
        2. 定义分镜表
        3. 调用 build_and_export() 导出 prompt 文件供 IC 使用

    这是用户今日在"轨道清道夫"项目中手动完成的工作的自动化版本。
    """

    def __init__(
        self,
        manga_dir: str = "",
        comfy_output_dir: str = DEFAULT_COMFYUI_OUTPUT_DIR,
        workflows_dir: str = DEFAULT_WORKFLOWS_DIR,
    ):
        self.registry = CharacterRegistry()
        self.shots: List[Shot] = []
        self.manga_dir = manga_dir
        self.comfy_output_dir = comfy_output_dir
        self.workflows_dir = workflows_dir

    def register_character(
        self,
        name: str,
        reference_image_path: str,
        prompt_description: str,
        lora_name: str = "",
        lora_strength: float = 0.8,
        gender: str = "female",
        tags: List[str] = None,
    ) -> str:
        """注册一个角色锚点"""
        loras = []
        if lora_name:
            loras.append(LoraConfig(
                name=lora_name,
                strength=lora_strength,
            ))
        profile = CharacterProfile(
            name=name,
            reference_image_path=reference_image_path,
            prompt_description=prompt_description,
            loras=loras,
            gender=gender,
            tags=tags or [],
        )
        return self.registry.register(profile)

    def add_shot(
        self,
        number: str,
        sequence: int,
        scene_type: str,
        action: str,
        environment: str,
        lighting: str = "",
        camera_movement: str = "固定镜头",
        duration_sec: float = 5.0,
        characters: List[str] = None,
    ):
        """添加一个分镜"""
        shot = Shot(
            number=number,
            sequence=sequence,
            scene_type=scene_type,
            action=action,
            environment=environment,
            lighting=lighting,
            camera_movement=camera_movement,
            duration_sec=duration_sec,
            characters=characters or [],
        )
        self.shots.append(shot)

    def build_prompts(self) -> Dict[str, str]:
        """
        为所有分镜生成完整 prompt。

        Returns:
            {shot_number: full_prompt} 的字典
        """
        char_descs = {
            name: (lambda p: p.to_prompt_segment() if p else None)(self.registry.find_by_name(name))
            for name in set(
                c for shot in self.shots for c in shot.characters
            )
        }
        # 过滤 None
        char_descs = {k: v for k, v in char_descs.items() if v}

        result = {}
        for shot in self.shots:
            prompt = StoryboardGenerator.shot_to_prompt(shot, char_descs)
            result[shot.number] = prompt
        return result

    def build_bernini_prompts(self) -> Dict[str, str]:
        """生成 Bernini 视频 prompt"""
        char_descs = {
            name: (lambda p: p.to_prompt_segment() if p else None)(self.registry.find_by_name(name))
            for name in set(
                c for shot in self.shots for c in shot.characters
            )
        }
        char_descs = {k: v for k, v in char_descs.items() if v}

        result = {}
        for shot in self.shots:
            prompt = StoryboardGenerator.shot_to_bermini_prompt(shot, char_descs)
            result[shot.number] = prompt
        return result

    def export_prompts_to_files(self, output_dir: str):
        """导出所有 prompt 为 txt 文件，和今日手动操作一致"""
        os.makedirs(output_dir, exist_ok=True)
        comfy_prompts = self.build_prompts()
        bernini_prompts = self.build_bernini_prompts()

        for num, prompt in comfy_prompts.items():
            path = os.path.join(output_dir, f"{num}.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write(prompt)

        # Bernini 目录
        bernini_dir = os.path.join(output_dir, "bernini_prompts")
        os.makedirs(bernini_dir, exist_ok=True)
        for num, prompt in bernini_prompts.items():
            path = os.path.join(bernini_dir, f"{num}_video.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write(prompt)

    def save_manga(self, path: str):
        """保存为 .manga 存档"""
        project = MangaProject(
            title=os.path.basename(self.manga_dir) if self.manga_dir else "未命名漫剧",
            characters=self.registry.to_dict(),
            shots=[s.to_dict() for s in self.shots],
        )
        archive = MangaArchive(project)
        archive.save(path, asset_dir=self.manga_dir if os.path.isdir(self.manga_dir) else "")

    @classmethod
    def load_manga(cls, path: str, extract_to: str = "") -> "SceneBuilder":
        """从 .manga 文件恢复场景"""
        archive = MangaArchive.load(path, extract_assets_to=extract_to)
        builder = cls()
        if archive.project.characters:
            builder.registry = CharacterRegistry.from_dict(archive.project.characters)
        if archive.project.shots:
            builder.shots = [Shot.from_dict(d) for d in archive.project.shots]
        return builder
