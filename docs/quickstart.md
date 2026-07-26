# 快速上手

## 环境要求

- Python 3.8+
- （可选）Infinite-Canvas 正在运行
- （可选）ComfyUI 正在运行且已配置好模型

## 安装

MSE 不需要安装到系统，直接将仓库 clone 下来即可使用：

```bash
git clone https://github.com/chengyansen-ai/Manga-Storyline-Engine.git
cd Manga-Storyline-Engine
```

MSE 依赖 Python 标准库，不需要额外的 pip 包。

## 三步体验

### 第一步：运行示例

```bash
python examples/轨道清道夫示例.py
```

你会看到输出：

```
============================================================
MSE 漫剧故事线引擎 — 轨道清道夫示例
============================================================

>> 生成 ComfyUI 提示词...
  [1-01] 已生成 (387 字符)
  [1-02] 已生成 (386 字符)
  [1-03] 已生成 (357 字符)

>> 生成 Bernini 视频提示词...
  [1-01] 已生成 (491 字符)
  [1-02] 已生成 (469 字符)
  [1-03] 已生成 (467 字符)

>> 导出提示词文件...

>> 打包存档: 轨道清道夫.manga

[OK] 完成！
```

生成的文件在 `examples/output/轨道清道夫/` 下。

### 第二步：查看生成的提示词

打开 `examples/output/轨道清道夫/1-01.txt`，你会看到自动生成的 ComfyUI 提示词：

```
(masterpiece:1.2), (best quality:1.2), high resolution, ultra-detailed, wide shot,
extreme wide, grand landscape, ultra-wide angle, epic scale,
astronaut in reinforced orange-gray spacesuit with recycled-material patches,
helmet visor reflecting debris, medium build, professional space worker,
远处一个小橙色喷气背包火焰在碎片带中移动,
低地球轨道碎片带，地球蓝色曲线占据画面下半部分，破碎的太阳能板漂浮,
lighting: 右上角刺眼阳光，地球蓝光补亮碎片阴影面
```

同时 `bernini_prompts/` 目录下还生成了对应的 Bernini 视频提示词。

### 第三步：用你的数据替换

编辑 `examples/轨道清道夫示例.py`，找到这些地方替换成你自己的内容：

```python
# 1. 替换角色
builder.register_character(
    name="你的角色名",
    reference_image_path="你的设定图路径",
    prompt_description="角色的英文 prompt 描述",
    gender="male 或 female",
)

# 2. 替换分镜
builder.add_shot(
    number="1-01",
    sequence=1,
    scene_type="远景",  # 远景/全景/中景/近景/特写
    action="动作描述",
    environment="环境描述",
    lighting="光线描述",
    camera_movement="固定镜头",  # 或"缓慢推进""平移"等
    duration_sec=5.0,
    characters=["你的角色名"],
)
```

然后重新运行：

```bash
python examples/轨道清道夫示例.py
```

## 与 ComfyUI 配合使用

MSE 生成的 prompt 文件可以直接复制到 ComfyUI 的工作流中使用。

如果你想自动注入角色参考图（让 ComfyUI 自动加载设定图作为 img2img 参考），可以参考 `mse/workflow_utils/injector.py` 中的示例代码。

详见 [modules.md](modules.md) 中的工作流注入器一节。
