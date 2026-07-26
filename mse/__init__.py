"""
Manga Storyline Engine (MSE) — 漫剧故事线引擎

一个面向 AI 漫剧/微电影创作的辅助框架，提供角色一致性保持、
分镜流生成、跨工作流桥接、漫剧存档管理等能力。
"""
__version__ = "0.1.0"
__author__ = "你的名字"

from .core.character_anchor import CharacterProfile, CharacterRegistry, LoraConfig, AnchorType
from .core.storyboard_generator import StoryboardGenerator, Shot, Script
from .formats.manga_archive import MangaArchive, MangaProject, GenerationRecord
