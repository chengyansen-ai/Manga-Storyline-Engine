# 架构设计

## 定位

MSE 不是一个独立的应用程序，它是一套**可以嵌入到现有 ComfyUI + Infinite-Canvas 生态中的 Python 模块**。

## 分层架构

```
┌─────────────────────────────────────────────────────────────┐
│                     你写的漫剧项目代码                        │
│            (examples/ 或你自己的创作脚本)                     │
├─────────────────────────────────────────────────────────────┤
│                       MSE 适配桥                              │
│              mse/ic_adapter/bridge.py                        │
│          ┌─────────────────────────────────┐                │
│          │  SceneBuilder                    │                │
│          │  场景构建器：把剧本+角色+分镜      │                │
│          │  组织成一条可执行的管线            │                │
│          └─────────────────────────────────┘                │
├──────────────────┬──────────────────┬──────────────────────┤
│  角色锚点系统     │  分镜流生成器     │  .manga 存档格式      │
│  character_anchor│  storyboard_     │  manga_archive       │
│  .py             │  generator.py    │  .py                 │
├──────────────────┴──────────────────┴──────────────────────┤
│                   工作流注入器                                │
│              mse/workflow_utils/injector.py                  │
│          ┌─────────────────────────────────┐                │
│          │  WorkflowInjector               │                │
│          │  修改 ComfyUI 工作流 JSON，       │                │
│          │  非破坏性地注入参考图/LoRA节点    │                │
│          └─────────────────────────────────┘                │
├─────────────────────────────────────────────────────────────┤
│                  Infinite-Canvas / ComfyUI                   │
│            (外部依赖，MSE 通过 API 或文件与之交互)              │
└─────────────────────────────────────────────────────────────┘
```

## 设计原则

### 1. 层间松耦合

- `core/` 下的模块不依赖任何 UI 框架，纯 Python 数据类 + 逻辑
- `ic_adapter/` 是唯一知道 Infinite-Canvas 存在的模块
- `workflow_utils/` 只操作 JSON，不关心 JSON 来自哪里

这意味着你可以：
- 在 Jupyter Notebook 里用 MSE 生成 prompt
- 写一个 CLI 脚本批量出图
- 把它嵌入到 Gradio 界面里
- 以后切换到其他前端（不一定是 IC）也只需要重写适配层

### 2. 非破坏性工作流注入

`WorkflowInjector.inject_img2img_reference()` 不会删除或修改原工作流中的任何节点。
它只做三件事：

1. 添加新节点（LoadImage、VAEEncode）
2. 修改目标 KSampler 的 latent_image 引用
3. 调整 denoise 参数

原工作流的其他所有连接保持不变。

### 3. 档案即项目

`.manga` 文件是一个 ZIP 包，里面包含：
- `manga.json` — 完整的结构化数据（角色、分镜、prompt、生成记录）
- `assets/` — 所有图片和视频资源
- `workflows/` — 引用的工作流 JSON

这意味着：**一个 .manga 文件 = 一个漫剧项目的全部可恢复状态**。
你可以把它发给别人，对方解压后就能复现你的整个创作过程。

## 依赖关系图

```
character_anchor.py     storyboard_generator.py
        │                        │
        └────────┬───────────────┘
                 │
         manga_archive.py
                 │
         ic_adapter/bridge.py
                 │
         workflow_utils/injector.py
                 │
         ComfyUI API / IC API
```

- `bridge.py` 同时依赖 core 模块和 formats 模块
- `injector.py` 是独立的，只操作 JSON
- 各 core 模块之间不互相依赖
