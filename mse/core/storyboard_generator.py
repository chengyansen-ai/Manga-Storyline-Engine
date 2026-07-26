"""
分镜流生成器 (StoryboardGenerator)
====================================

核心定位：
  将剧本文字拆解为分镜列表，自动为每个分镜生成 ComfyUI 可用的 prompt。
  支持手动输入分镜表或通过 LLM 辅助拆分。

使用场景：
  1. 输入一段剧本 → 自动拆分为分镜
  2. 每个分镜指定景别、角色、动作、环境
  3. 自动拼接角色锚点描述和场景描述，生成完整 prompt
  4. 导出为批量生成的工作流参数

设计原则：
  - 分镜核心数据类独立可序列化
  - prompt 生成逻辑可被 ComfyUI API 调用模式复用
  - 不强制 LLM 依赖，纯规则也能运作
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
import json


@dataclass
class Shot:
    """
    单镜头数据

    Attributes:
        number: 镜头编号（如 "1-01"，表示第一幕第1镜）
        sequence: 所属幕号
        scene_type: 景别（远景/全景/中景/特写/过肩等）
        duration_sec: 预估镜头时长（秒）
        characters: 本镜涉及的角色名列表
        action: 动作描述
        environment: 环境/场景描述
        lighting: 光线描述
        camera_movement: 运镜方式
        custom_prompt: 如果用户想手工覆写，填此字段
        generated_prompt: 系统自动生成的完整 prompt
        extra_params: 扩展字段
    """
    number: str = ""
    sequence: int = 1
    scene_type: str = "全景"
    duration_sec: float = 5.0
    characters: List[str] = field(default_factory=list)
    action: str = ""
    environment: str = ""
    lighting: str = ""
    camera_movement: str = "固定镜头"
    custom_prompt: str = ""
    generated_prompt: str = ""
    extra_params: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Shot":
        return cls(**d)


@dataclass
class Script:
    """剧本：一幕一组分镜"""
    title: str = ""
    synopsis: str = ""
    shots: List[Shot] = field(default_factory=list)


# ============================================================
# Prompt 模板
# ============================================================

PROMPT_TEMPLATES = {
    "远景": {
        "prefix": "wide shot, extreme wide, grand landscape, ultra-wide angle, epic scale",
        "weight": 1.0,
    },
    "全景": {
        "prefix": "full shot, full body visible, environmental context",
        "weight": 1.0,
    },
    "中景": {
        "prefix": "medium shot, waist up, balanced view of character and surroundings",
        "weight": 1.0,
    },
    "近景": {
        "prefix": "medium close-up, chest up, facial expression visible",
        "weight": 1.0,
    },
    "特写": {
        "prefix": "close-up, extreme close-up, detailed focus on subject",
        "weight": 1.2,
    },
    "过肩": {
        "prefix": "over-the-shoulder shot, depth with foreground subject",
        "weight": 1.0,
    },
}


class StoryboardGenerator:
    """
    分镜流生成器
    """

    @staticmethod
    def shot_to_prompt(
        shot: Shot,
        character_descriptions: Dict[str, str] = None,
        negative_prompt: str = "",
        style_prefix: str = "(masterpiece:1.2), (best quality:1.2), high resolution, ultra-detailed"
    ) -> str:
        """
        根据分镜数据和角色描述生成完整的文生图 prompt。

        Args:
            shot: 分镜数据
            character_descriptions: 角色名→角色 prompt 段的映射（来自 CharacterRegistry）
            negative_prompt: 全局负向提示词
            style_prefix: 画风前缀

        Returns:
            完整的 prompt 字符串
        """
        if shot.custom_prompt:
            return shot.custom_prompt

        parts = [style_prefix]

        # 景别
        tmpl = PROMPT_TEMPLATES.get(shot.scene_type, PROMPT_TEMPLATES["全景"])
        parts.append(tmpl["prefix"])
        weight_suffix = f":{tmpl['weight']}" if tmpl["weight"] != 1.0 else ""

        # 角色
        if character_descriptions and shot.characters:
            for char_name in shot.characters:
                desc = character_descriptions.get(char_name, "")
                if desc:
                    parts.append(desc)

        # 动作
        if shot.action:
            parts.append(shot.action)

        # 环境
        if shot.environment:
            parts.append(shot.environment)

        # 光线
        if shot.lighting:
            parts.append(f"lighting: {shot.lighting}")

        # 运镜
        if shot.camera_movement and shot.camera_movement != "固定镜头":
            parts.append(f"camera: {shot.camera_movement}")

        prompt = ", ".join(parts)
        shot.generated_prompt = prompt
        return prompt

    @staticmethod
    def shot_to_bermini_prompt(shot: Shot, character_descriptions: Dict[str, str] = None) -> str:
        """
        将同一分镜转换为 Bernini Studio 视频 prompt 格式。
        视频 prompt 比静态图更强调运镜、时长、氛围延续。
        """
        parts = [f"Short instruction: A {shot.scene_type} view"]

        if shot.action:
            parts[-1] += f" showing {shot.action}"

        if shot.environment:
            parts[-1] += f" in {shot.environment}"

        # 长描述
        long_parts = [f"Generate a video where we see a {shot.scene_type.lower()} scene."]

        if shot.characters and character_descriptions:
            long_parts.append("Characters in the scene: " + "; ".join(
                f"{name} ({character_descriptions.get(name, '')})" 
                for name in shot.characters
            ))

        if shot.action:
            long_parts.append(f"Action: {shot.action}")

        if shot.environment:
            long_parts.append(f"Environment: {shot.environment}")

        if shot.lighting:
            long_parts.append(f"Lighting: {shot.lighting}")

        if shot.camera_movement:
            long_parts.append(f"Camera: {shot.camera_movement}")

        long_parts.append(f"The entire shot lasts approximately {shot.duration_sec} seconds")

        return "\n\n".join([
            " ".join(parts),
            " ".join(long_parts)
        ])

    @classmethod
    def export_shots_json(cls, shots: List[Shot], path: str):
        """导出分镜表为 JSON"""
        data = [s.to_dict() for s in shots]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def import_shots_json(cls, path: str) -> List[Shot]:
        """从 JSON 导入分镜表"""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [Shot.from_dict(d) for d in data]
