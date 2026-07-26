"""
角色锚点系统 (CharacterAnchor)
================================

核心定位：
  在 ComfyUI 多镜头生成中保持角色外观一致性。
  通过加载一张角色设定图作为 img2img 参考，并结合 LoRA 模型，
  让同一角色在不同分镜中保持面部、服装、体型的稳定。

使用场景：
  1. 设定图导入 → 注册为"角色锚点"
  2. 后续每个分镜生成时，自动注入参考图路径和 LoRA 参数
  3. 锚点可附带文字描述，用于自动拼入 prompt

设计原则：
  - 不依赖任何特定 UI 框架，核心逻辑可被任何 Python 代码调用
  - 与 Infinite-Canvas 的适配通过 ic_adapter 层完成，core 层保持纯净
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any
from enum import Enum
import json
import hashlib
import os


class AnchorType(Enum):
    """角色锚点类型"""
    FACE = "face"           # 仅锁面部
    FULL_BODY = "full_body" # 锁全身（服装+体态+面部）
    STYLE = "style"         # 仅锁画风/色调
    PROP = "prop"           # 道具/场景物件


@dataclass
class LoraConfig:
    """LoRA 模型配置"""
    name: str                  # LoRA 文件名（不含路径）
    strength: float = 0.8      # 权重
    trigger_words: str = ""    # 触发词，拼入 prompt


@dataclass
class CharacterProfile:
    """
    角色档案 —— 存储一个角色在所有分镜中需要保持一致的全部信息。

    Attributes:
        id: 唯一标识，自动由名称+时间生成
        name: 角色名（如"林夕"）
        anchor_type: 锚定类型
        reference_image_path: 角色设定图的本地路径
        prompt_description: 角色的文字描述，自动注入每个分镜的 prompt
        loras: 该角色使用的 LoRA 模型列表
        gender: 性别，用于 prompt 自动用语
        tags: 附加标签（如"主角""反派""NPC"），供筛选
        metadata: 扩展字段
    """
    id: str = ""
    name: str = ""
    anchor_type: AnchorType = AnchorType.FULL_BODY
    reference_image_path: str = ""
    prompt_description: str = ""
    loras: List[LoraConfig] = field(default_factory=list)
    gender: str = "unknown"
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.id:
            raw = f"{self.name}_{os.path.getmtime(self.reference_image_path) if os.path.exists(self.reference_image_path) else ''}"
            self.id = hashlib.md5(raw.encode()).hexdigest()[:12]

    def to_prompt_segment(self) -> str:
        """将角色档案渲染为一段可拼入文生图 prompt 的文字"""
        parts = []
        if self.gender == "male":
            parts.append("1boy")
        elif self.gender == "female":
            parts.append("1girl")
        if self.prompt_description:
            parts.append(self.prompt_description)
        for lora in self.loras:
            if lora.trigger_words:
                parts.append(lora.trigger_words)
        return ", ".join(parts)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["anchor_type"] = self.anchor_type.value
        d["loras"] = [asdict(l) for l in self.loras]
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "CharacterProfile":
        d["anchor_type"] = AnchorType(d.get("anchor_type", "full_body"))
        d["loras"] = [LoraConfig(**l) for l in d.get("loras", [])]
        return cls(**d)


class CharacterRegistry:
    """
    角色注册中心 —— 管理当前项目的所有角色锚点。

    职责：
      - 注册/注销角色
      - 根据名称或标签查找角色
      - 序列化到文件（与 .manga 存档联动）
    """

    def __init__(self):
        self._characters: Dict[str, CharacterProfile] = {}

    def register(self, profile: CharacterProfile) -> str:
        """注册一个角色锚点，返回其 ID"""
        if profile.id in self._characters:
            raise ValueError(f"角色 {profile.name}({profile.id}) 已存在")
        self._characters[profile.id] = profile
        return profile.id

    def update(self, profile: CharacterProfile):
        """更新已注册的角色"""
        if profile.id not in self._characters:
            raise KeyError(f"角色 {profile.name}({profile.id}) 未注册")
        self._characters[profile.id] = profile

    def unregister(self, character_id: str):
        """注销角色"""
        self._characters.pop(character_id, None)

    def get(self, character_id: str) -> Optional[CharacterProfile]:
        return self._characters.get(character_id)

    def find_by_name(self, name: str) -> Optional[CharacterProfile]:
        for c in self._characters.values():
            if c.name == name:
                return c
        return None

    def find_by_tag(self, tag: str) -> List[CharacterProfile]:
        return [c for c in self._characters.values() if tag in c.tags]

    def all(self) -> List[CharacterProfile]:
        return list(self._characters.values())

    def to_dict(self) -> dict:
        return {cid: profile.to_dict() for cid, profile in self._characters.items()}

    @classmethod
    def from_dict(cls, d: dict) -> "CharacterRegistry":
        registry = cls()
        for cid, data in d.items():
            registry._characters[cid] = CharacterProfile.from_dict(data)
        return registry

    def save_json(self, path: str):
        """将角色注册表序列化到 JSON 文件"""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def load_json(cls, path: str) -> "CharacterRegistry":
        """从 JSON 文件加载角色注册表"""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.from_dict(data)
