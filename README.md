<p align="center">
  <img src="https://github.com/user-attachments/assets/8469923b-f7a2-403c-9c37-e6e789211f28" alt="Manga Storyline Engine" width="100%"/>
</p>

<h1 align="center">Manga Storyline Engine (MSE)</h1>
<h3 align="center">漫剧故事线引擎 &middot; Infinite Canvas</h3>

<p align="center">
  <em>从一张图到一部漫剧 — AI 漫剧/微电影创作的完整工作站</em>
</p>

---

## 项目概览

这是一个 **两条产品线合一** 的仓库，服务于 AI 漫剧和微电影的完整创作流程：

| 层级 | 名称 | 定位 | 技术栈 |
|------|------|------|--------|
| Web 应用 | **Infinite Canvas** | AI 创作的无限画布 — 支持多引擎调用、节点编排、素材管理 | Flask + HTML/JS/CSS |
| Python 库 | **MSE (Manga Storyline Engine)** | 漫剧故事线引擎 — 角色一致性、分镜生成、项目存档 | Python 3.10+ |

**MSE 不是 IC 的替代品，而是叠在 IC 之上的漫剧专业管线。** 两者可独立使用，也可以联合使用。

---

## 第一部分：Infinite Canvas — AI 创作无限画布

### 功能特性

| 功能 | 说明 |
|------|------|
| **多引擎 API 集成** | OpenAI 协议 / 异步协议 / Gemini 协议 / 方舟协议 |
| **ComfyUI 集成** | 支持调用本地局域网 ComfyUI 工作流 |
| **即梦 CLI 调用** | 文生图、图生图、文生视频、图生视频 |
| **模型商店集成** | RunningHub 工作流调用 / 火山引擎 / Modelscope 免费模型 |
| **360° 全景图预览** | 沉浸式预览 |
| **视频帧抽取** | 从视频中抽帧作为素材 |
| **循环节点** | 批量处理自动化 |
| **Chrome 采集插件** | 批量采集图片/视频/文字到素材库 |
| **PS 直连插件** | Photoshop 中直接调用画布功能 |

### 快速启动

```bash
# 1. 启动服务
python main.py

# 2. 浏览器访问
http://localhost:5000
```

### 关联工具

- Chrome 采集插件：[Infinite Canvas 图像视频文字抓取工具](https://chromewebstore.google.com/detail/infinite-canvas-%E5%9B%BE%E5%83%8F%E8%A7%86%E9%A2%91%E6%96%87%E5%AD%97%E6%8A%93%E5%8F%96%E5%B7%A5/ajfhnbklbmpfaaookhfakohabnpmlcic)
- 视频教程：[B站空间](https://space.bilibili.com/78652351)

---

## 第二部分：MSE — 漫剧故事线引擎

### 这解决什么问题？

做 AI 漫剧你一定会碰到的痛点：

| 问题 | 描述 |
|------|------|
| **角色变脸** | 同一个角色，上一镜还是这个人，下一镜就换了张脸 |
| **流程断裂** | ComfyUI 出图 &rarr; Bernini 出视频，提示词全靠手抄 |
| **分镜全靠手写** | 每张图的 prompt 都要手动构建 |
| **首尾不接** | 第二幕和第一幕的视觉风格对不上 |
| **没有存档** | 图片散落，prompt 不知道存哪 |

### 核心模块

```
mse/
├── core/
│   ├── character_anchor.py     &rarr; 角色锚点系统
│   └── storyboard_generator.py &rarr; 分镜流生成器
├── ic_adapter/
│   └── bridge.py               &rarr; Infinite-Canvas 适配桥
├── workflow_utils/
│   └── injector.py             &rarr; 工作流注入器
└── formats/
    └── manga_archive.py        &rarr; .manga 存档格式
```

| 模块 | 一句话 |
|------|--------|
| **角色锚点** | 一张设定图 + LoRA，锁住角色在全剧中不崩 |
| **分镜流生成器** | 填分镜表，自动出 ComfyUI prompt 和 Bernini 视频 prompt |
| **工作流注入器** | 往任何 ComfyUI 工作流里自动插入参考图节点 |
| **.manga 存档** | 一个文件打包整个项目，下次打开全部恢复 |
| **IC 适配桥** | 把 MSE 的能力接到 Infinite-Canvas 画布里 |

### 一条龙流程

```mermaid
flowchart LR
    A[剧本文字] --> B[分镜表]
    B --> C[角色锚点注册]
    C --> D1[ComfyUI 静态图 prompt]
    C --> D2[Bernini 视频 prompt]
    D1 --> E[工作流注入]
    D2 --> E
    E --> F1[ComfyUI 批量出图]
    E --> F2[Bernini 视频生成]
    F1 --> G[.manga 存档打包]
    F2 --> G
```

### 快速体验

```bash
# 安装 MSE
cd mse/
pip install -e ..

# 运行示例（无需 ComfyUI，纯代码演示）
python examples/轨道清道夫示例.py
```

输出：
```
examples/output/轨道清道夫/
├── 1-01.txt               &larr; ComfyUI 提示词
├── 1-02.txt
├── 1-03.txt
├── bernini_prompts/       &larr; Bernini 视频提示词
│   ├── 1-01_video.txt
│   ├── 1-02_video.txt
│   └── 1-03_video.txt
└── 轨道清道夫.manga        &larr; 完整项目存档
```

---

## 架构总览

```
┌─────────────────────────────────────────────────┐
│                  Infinite Canvas                 │
│  (Web UI — 画布 / 节点编排 / 引擎调用 / 素材库) │
├─────────────────────────────────────────────────┤
│                  MSE 适配桥                       │
│  (ic_adapter/bridge.py — 注入角色锚点、增强工作流)│
├─────────────────────────────────────────────────┤
│              MSE 故事线引擎                        │
│  (角色锚点 / 分镜生成 / .manga 存档 / 工作流注入) │
├─────────────────────────────────────────────────┤
│               AI 引擎层                           │
│  (ComfyUI / OpenAI API / 即梦 CLI / 火山引擎 ···) │
└─────────────────────────────────────────────────┘
```

---

## 截图

<img width="1865" alt="image" src="https://github.com/user-attachments/assets/f4030201-67c6-4845-b08b-b6fdf304afaa"/>
<img width="1696" alt="image" src="https://github.com/user-attachments/assets/0a6090fb-a8dd-4c3d-adee-b1f9233a2d91"/>
<img width="1525" alt="image" src="https://github.com/user-attachments/assets/6f61fcf9-746c-425b-9e36-cfc8d252da7c"/>
<img width="1261" alt="image" src="https://github.com/user-attachments/assets/57f3e230-3134-488f-8179-d97e7d15383a"/>
<img width="1530" alt="image" src="https://github.com/user-attachments/assets/9990e42d-22d5-4a10-a1e1-ad35a634edd2"/>
<img width="1735" alt="image" src="https://github.com/user-attachments/assets/d8328ff8-bbe0-4f1c-9ffa-7b56e8a1a51d"/>
<img width="2258" alt="image" src="https://github.com/user-attachments/assets/4a752d99-885d-4ba9-8b86-91b495786b5c"/>
<img width="1531" alt="image" src="https://github.com/user-attachments/assets/0af79e38-0955-4740-9e65-5c9bb057f58c"/>
<img width="2196" alt="image" src="https://github.com/user-attachments/assets/6d823668-cde2-4836-8332-1858efe5f520"/>
<img width="2214" alt="image" src="https://github.com/user-attachments/assets/52e10958-753f-45ba-a50e-3bbec27be436"/>

---

## API 推荐

> 由于很多 API 网址关停，以下为已验证的稳定渠道：

- [apib.ai](https://apib.ai/register?aff=1uyAbb) — 包含所有生图模型/视频模型/LLM 模型
- [fhl.mom](https://www.fhl.mom/register?aff=86L574B4T2N9) — 包含 Codex 和 GPT Image 2 模型

---

## 版本

每次更新会更新 `VERSION` 文件。导航栏的 GitHub 按键会根据版本号提示新版本（如果不需要提示可删除 `VERSION` 文件）。

---

## 许可证

项目包含两部分，遵循不同的许可证：

| 组件 | 许可证 |
|------|--------|
| **Infinite Canvas**（Web 应用核心代码） | **禁止商业用途。** 个人和公司可使用，禁止修改/封装成商业产品。商用须取得授权。基于本代码二次开发必须保持开源并注明原作者。 |
| **MSE**（`mse/` 目录） | **Apache 2.0** — 详见 [LICENSE](LICENSE) |

---

## 链接

- Chrome 插件：[Infinite Canvas 图像视频文字抓取工具](https://chromewebstore.google.com/detail/infinite-canvas-%E5%9B%BE%E5%83%8F%E8%A7%86%E9%A2%91%E6%96%87%E5%AD%97%E6%8A%93%E5%8F%96%E5%B7%A5/ajfhnbklbmpfaaookhfakohabnpmlcic)
- 视频教程 / 联系作者：[B站 — 78652351](https://space.bilibili.com/78652351)
- 视频教程：[YouTube](https://youtu.be/r_y_9ALr7fg)

---

<p align="center">
  <sub>如果你觉得这个项目有帮助，欢迎 ⭐ 和 fork</sub>
</p>
