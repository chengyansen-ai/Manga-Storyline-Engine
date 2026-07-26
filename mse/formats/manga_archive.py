"""
漫剧存档格式 (MangaArchive)
==============================

核心定位：
  .manga 文件是 MSE 项目的完整存档格式，包含：
    - 项目元信息（标题、作者、创建时间）
    - 角色锚点注册表
    - 分镜表（含每个分镜的 prompt）
    - 生成记录（每张图/视频的输出路径和参数）
    - 引用的工作流列表

  一个 .manga 文件 = 一个漫剧项目的全部可恢复状态。

设计原则：
  - 基于 ZIP + JSON，任何人可以用任意解压工具查看内容
  - 图片等二进制资源直接打包在 ZIP 内
  - 不绑定任何特定框架
"""

import json
import zipfile
import os
import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any


MANGA_ARCHIVE_VERSION = "0.1.0"


@dataclass
class GenerationRecord:
    """单次生成的记录"""
    shot_number: str = ""            # 对应分镜编号
    engine: str = ""                 # comfy / bernini / manual
    prompt: str = ""                 # 使用的提示词
    output_path: str = ""            # 输出文件在存档中的路径
    params: Dict[str, Any] = field(default_factory=dict)  # 生成参数快照
    created_at: str = ""


@dataclass
class MangaProject:
    """漫剧项目数据结构"""
    title: str = ""
    author: str = ""
    description: str = ""
    version: str = MANGA_ARCHIVE_VERSION
    created_at: str = ""
    updated_at: str = ""
    characters: dict = field(default_factory=dict)       # CharacterRegistry.to_dict()
    shots: List[dict] = field(default_factory=list)      # Shot.to_dict() 列表
    generations: List[dict] = field(default_factory=list) # GenerationRecord.to_dict()
    workflows: Dict[str, str] = field(default_factory=dict)  # 引用的工作流 {name: json_content}
    metadata: Dict[str, Any] = field(default_factory=dict)


class MangaArchive:
    """
    .manga 存档读写器

    文件结构（ZIP）：
      manga.json         ← 项目元数据 + 序列化的结构化数据
      assets/            ← 打包的图片/视频/音频
        character_anchors/
        shots/
        outputs/
      workflows/         ← 引用的工作流 JSON
    """

    def __init__(self, project: Optional[MangaProject] = None):
        self.project = project or MangaProject()

    @staticmethod
    def _timestamp() -> str:
        return datetime.datetime.now().isoformat()

    def add_generation_record(self, record: GenerationRecord):
        """添加一条生成记录"""
        self.project.generations.append(asdict(record))
        self.project.updated_at = self._timestamp()

    def save(self, path: str, asset_dir: str = ""):
        """
        将项目保存为 .manga 文件。

        Args:
            path: 输出路径（应包含 .manga 后缀）
            asset_dir: 如果提供，将 asset_dir 下的文件按路径结构打包到存档的 assets/ 下
        """
        if not self.project.created_at:
            self.project.created_at = self._timestamp()
        self.project.updated_at = self._timestamp()

        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            # 写入元数据 JSON
            meta = asdict(self.project)
            zf.writestr("manga.json", json.dumps(meta, ensure_ascii=False, indent=2))

            # 打包资产目录
            if asset_dir and os.path.isdir(asset_dir):
                for root, dirs, files in os.walk(asset_dir):
                    for fn in files:
                        full = os.path.join(root, fn)
                        rel = os.path.relpath(full, asset_dir)
                        zf.write(full, f"assets/{rel}")

    @classmethod
    def load(cls, path: str, extract_assets_to: str = "") -> "MangaArchive":
        """
        从 .manga 文件加载项目。

        Args:
            path: .manga 文件路径
            extract_assets_to: 如果提供，将资产文件解压到此目录

        Returns:
            MangaArchive 实例
        """
        with zipfile.ZipFile(path, "r") as zf:
            with zf.open("manga.json") as f:
                meta = json.loads(f.read().decode("utf-8"))
            project = MangaProject(**meta)

            if extract_assets_to:
                os.makedirs(extract_assets_to, exist_ok=True)
                for name in zf.namelist():
                    if name.startswith("assets/"):
                        zf.extract(name, extract_assets_to)

        return cls(project)

    def export_prompts_to_files(self, output_dir: str):
        """
        将存档中所有分镜的 prompt 导出为独立 txt 文件，
        方便复制到 ComfyUI 或 Bernini Studio 使用。
        """
        os.makedirs(output_dir, exist_ok=True)
        for shot_data in self.project.shots:
            shot_num = shot_data.get("number", "unknown")
            prompt = shot_data.get("generated_prompt", "") or shot_data.get("custom_prompt", "")
            if prompt:
                path = os.path.join(output_dir, f"{shot_num}.txt")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(prompt)

        # 如果还有 generation records，也导出 Bernini 视频 prompt
        for gen_data in self.project.generations:
            shot_num = gen_data.get("shot_number", "unknown")
            prompt = gen_data.get("prompt", "")
            if prompt:
                path = os.path.join(output_dir, f"{shot_num}_video.txt")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(prompt)
