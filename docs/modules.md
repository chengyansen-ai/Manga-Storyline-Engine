# 模块详解

## 角色锚点系统 (CharacterAnchor)

### 解决的问题

ComfyUI 文生图每次独立采样，同一个角色在不同分镜中长相不固定。

### 工作方式

```
设定图 ──→ LoadImage ──→ VAEEncode ──→ KSampler.latent_image (替换原空白潜空间)
                                              │
                                         denoise = 0.7
                                              │
                                         输出带参考特征的结果
```

### 关键类

#### CharacterProfile

单个角色的描述数据：

```python
from mse.core.character_anchor import CharacterProfile, LoraConfig, AnchorType

profile = CharacterProfile(
    name="林夕",
    reference_image_path="characters/linxi.png",
    prompt_description="young woman with long black hair, traditional xianxia robes, jade hairpin",
    loras=[LoraConfig(name="xiaoxia-lora.safetensors", strength=0.8)],
    gender="female",
    tags=["主角"],
)
```

#### CharacterRegistry

角色注册中心，管理所有角色：

```python
from mse.core.character_anchor import CharacterRegistry

registry = CharacterRegistry()
registry.register(profile)

# 查找
p = registry.find_by_name("林夕")
p = registry.find_by_tag("主角")

# 序列化
registry.save_json("characters.json")
loaded = CharacterRegistry.load_json("characters.json")
```

---

## 分镜流生成器 (StoryboardGenerator)

### 解决的问题

从剧本到分镜到 prompt，纯人工操作效率低、易出错。

### 关键类

#### Shot

单个镜头的完整描述：

```python
from mse.core.storyboard_generator import Shot

shot = Shot(
    number="1-01",
    sequence=1,
    scene_type="远景",
    action="角色从远处走来",
    environment="古风城镇，日落时分",
    lighting="暖金色夕阳",
    camera_movement="缓慢推进",
    duration_sec=6.0,
    characters=["林夕"],
)
```

#### StoryboardGenerator

生成 prompt 的静态方法：

```python
from mse.core.storyboard_generator import StoryboardGenerator

# 生成 ComfyUI prompt
prompt = StoryboardGenerator.shot_to_prompt(shot, character_descriptions)
print(prompt)
# 输出: (masterpiece:1.2), wide shot, young woman ..., 角色从远处走来...

# 生成 Bernini 视频 prompt
video_prompt = StoryboardGenerator.shot_to_bermini_prompt(shot, character_descriptions)
print(video_prompt)
# 输出: Short instruction: A 远景 view showing 角色从远处走来...
```

### 景别模板

MSE 内置了六种景别的 prompt 模板：

| 景别 | prompt 前缀 | 权重 |
|------|-------------|------|
| 远景 | wide shot, extreme wide... | 1.0 |
| 全景 | full shot, full body visible... | 1.0 |
| 中景 | medium shot, waist up... | 1.0 |
| 近景 | medium close-up, chest up... | 1.0 |
| 特写 | close-up, extreme close-up... | 1.2 |
| 过肩 | over-the-shoulder shot... | 1.0 |

---

## 工作流注入器 (WorkflowInjector)

### 解决的问题

手动修改工作流 JSON 加入图生图参考节点，操作复杂且易出错。

### 使用方法

```python
from mse.workflow_utils.injector import inject_img2img_reference, inject_lora
import json

with open("your_workflow.json", "r") as f:
    workflow = json.load(f)

# 注入参考图
modified = inject_img2img_reference(
    workflow,
    reference_image_path="characters/linxi.png",
    target_sampler_id="6",  # 目标 KSampler 的节点 ID
)

# 注入 LoRA
modified = inject_lora(
    modified,
    lora_name="xiaoxia-lora.safetensors",
    lora_strength=0.8,
)

with open("modified_workflow.json", "w") as f:
    json.dump(modified, f, indent=2)
```

### 注入原理

```
注入前：
CheckpointLoader → KSampler (latent_image ← EmptyLatentImage)

注入后：
CheckpointLoader → KSampler (latent_image ← [VAEEncode, 0])
                                        ↑
                              LoadImage (← reference_image_path)

新增的节点（ID 从 9000 开始）不会和原工作流节点冲突。
```

---

## .manga 存档格式 (MangaArchive)

### 解决的问题

漫剧项目没有统一存档格式，多幕之间无法衔接、无法版本管理。

### 文件结构

一个 `.manga` 文件实际上是一个 ZIP 包：

```
project.manga
├── manga.json                    ← 结构化数据（角色/分镜/prompt/生成记录）
├── assets/
│   ├── character_anchors/       ← 角色设定图
│   ├── shots/                   ← 每个分镜的输出图
│   └── outputs/                 ← 视频成品
└── workflows/                   ← 引用的 ComfyUI 工作流 JSON
```

### 使用方法

```python
from mse.formats.manga_archive import MangaArchive, MangaProject, GenerationRecord

# 创建项目
project = MangaProject(
    title="轨道清道夫",
    author="你的名字",
    description="太空垃圾回收员的日常",
)

archive = MangaArchive(project)
archive.save("轨道清道夫.manga", asset_dir="./output_images")

# 加载项目
loaded = MangaArchive.load("轨道清道夫.manga")
print(loaded.project.title)  # "轨道清道夫"

# 导出 prompt 为 txt 文件
loaded.export_prompts_to_files("./prompts_export")
```
