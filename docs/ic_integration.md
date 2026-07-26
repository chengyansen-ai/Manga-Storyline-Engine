# 与 Infinite-Canvas 集成

## 关系说明

MSE 不是 Infinite-Canvas 的复刻或分支。两者的关系是：

- **Infinite-Canvas**：一个通用的 AI 画布工具，负责节点编排、多引擎调用、资产管理
- **MSE**：在 IC 之上叠加的一层漫剧创作专用逻辑

MSE 通过 IC 的 API 和文件系统与 IC 交互，不修改 IC 的源码。

## 什么是 IC 适配桥

`mse/ic_adapter/bridge.py` 中的 `SceneBuilder` 是 MSE 和 IC 之间的桥梁。

它的工作方式：

```
你的代码 ──→ SceneBuilder ──→ 读写 IC 的 data/ 目录
                                  │
                                  ├── 读取画布节点状态
                                  ├── 提交生成任务到 ComfyUI
                                  └── 写回生成结果到画布
```

## IC 适配桥主要能力

### 1. 工作流配置读写

读取 IC 工作流目录下的 `.config.json` 和 `.json` 文件：

```python
from mse.ic_adapter.bridge import load_ic_workflow_config, load_ic_workflow_json

config = load_ic_workflow_config("白玉+Krea2_同族精修")
workflow = load_ic_workflow_json("白玉+Krea2_同族精修")
```

### 2. 构建生成任务

利用 MSE 的角色锚点和分镜数据，自动构建适配 IC 的生成参数：

```python
from mse.ic_adapter.bridge import SceneBuilder

builder = SceneBuilder(
    manga_dir="./轨道清道夫",
    comfy_output_dir="E:/ComfyUI-aki-v3/output",
    workflows_dir="E:/Infinite-Canvas/workflows",
)

# 注册角色 + 添加分镜（见 workflow.md）
# ...

# 生成 prompt 并导出
builder.export_prompts_to_files("./output")
```

### 3. 存档管理

```python
# 保存为 .manga 文件（存档中包含 IC 工作流引用）
builder.save_manga("轨道清道夫.manga")

# 从存档恢复
restored = SceneBuilder.load_manga("轨道清道夫.manga")
```

## 使用场景

### 场景A：你主要在 ComfyUI 界面操作

1. 用 MSE 生成所有 prompt 文本文件
2. 手动复制到 ComfyUI 工作流中
3. 出图后手动导入 Bernini

这是最简单的方式，不需要 IC。

### 场景B：你用 IC 智能画布编排节点

1. 用 MSE 的 SceneBuilder 构建全部分镜数据
2. 导出 prompt 文件
3. 在 IC 画布中手动创建节点、粘贴 prompt
4. 逐个运行生成

### 场景C：全自动化（需要额外开发）

1. 用 MSE 的 WorkflowInjector 修改工作流 JSON
2. 通过 IC API 提交生成任务
3. 结果自动回填到画布

这个场景需要写额外的胶水代码，目前 MSE 提供的是模块和示例，不是开箱即用的自动化流水线。

## IC 中的 ComfyUI 模式设置

在 IC 智能画布中，要让 MSE 的工作流正确工作：

1. 在引擎选择下拉框中选 **ComfyUI 生成**
2. 在 ComfyUI 模式中选择 **自定义**
3. 选择对应的 MSE 工作流
4. 在参数面板中填写 prompt 和其他参数

> 注意：IC 的「文生图」模式会强制使用自带的 Z-Image.json，不会调用你的自定义工作流。
> 必须切换到「自定义」模式才能选择 MSE 提供的工作流。
