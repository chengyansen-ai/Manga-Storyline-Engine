# Manga Storyline Engine (MSE)

> 漫剧故事线引擎 — AI 漫剧/微电影创作的辅助框架，整合 Infinite Canvas 无限画布工具。

---

## 项目简介

这是一个 **两条产品线合一** 的仓库，服务于 AI 漫剧和微电影的完整创作流程：

| 层级 | 名称 | 定位 | 技术栈 |
|------|------|------|--------|
| Web 应用 | **Infinite Canvas** | AI 创作无限画布 — 多引擎调用、节点编排、素材管理 | Flask + HTML/JS/CSS |
| Python 库 | **MSE** | 漫剧故事线引擎 — 角色一致性、分镜生成、项目存档 | Python 3.10+ |

---

## 功能特性

### Infinite Canvas

| 功能 | 说明 |
|------|------|
| API 集成 | OpenAI 协议 / 异步协议 / Gemini 协议 / 方舟协议 |
| ComfyUI | 支持调用本地局域网 ComfyUI 工作流 |
| 即梦 CLI | 文生图、图生图、文生视频、图生视频 |
| 第三方引擎 | RunningHub 工作流 / 火山引擎 / Modelscope 免费模型 |
| 工具箱 | 360° 全景图预览 / 视频帧抽取 / 循环节点 |
| 插件扩展 | Chrome 批量采集插件、PS 直连画布插件 |

### MSE

| 模块 | 作用 |
|------|------|
| 角色锚点 | 一张设定图 + LoRA，锁住角色在全剧中不崩 |
| 分镜流生成器 | 填分镜表，自动出 ComfyUI prompt 和 Bernini 视频 prompt |
| 工作流注入器 | 往任意 ComfyUI 工作流自动插入参考图节点 |
| .manga 存档 | 一个文件打包整个项目，下次打开全部恢复 |
| IC 适配桥 | 把 MSE 的能力接到 Infinite Canvas 画布里 |

---

## 快速开始

### Infinite Canvas

```bash
python main.py
# 浏览器访问 http://localhost:5000
```

### MSE

```bash
# 安装
pip install -e ./mse

# 运行示例（无需 ComfyUI）
python examples/轨道清道夫示例.py
```

---

## 项目结构

```
├── main.py                 # Infinite Canvas 入口
├── static/                 # Web 前端
├── mse/                    # MSE Python 库
│   ├── core/               # 角色锚点、分镜生成
│   ├── ic_adapter/         # Infinite Canvas 适配
│   ├── workflow_utils/     # 工作流注入
│   └── formats/            # .manga 存档格式
├── docs/                   # MSE 文档
├── examples/               # 示例
├── CLI/                    # 即梦 CLI 工具
├── tools/                  # Chrome/PS 插件
├── tests/                  # 测试
└── workflows/              # ComfyUI 工作流
```

---

## 架构

```
┌──────────────────────────────────────┐
│          Infinite Canvas             │
│  (Web UI — 画布/节点编排/引擎调用)   │
├──────────────────────────────────────┤
│        MSE 适配桥 (ic_adapter)       │
├──────────────────────────────────────┤
│       MSE 故事线引擎 (角色/分镜/存档) │
├──────────────────────────────────────┤
│    AI 引擎层 (ComfyUI/OpenAI/即梦…)  │
└──────────────────────────────────────┘
```

---

## 许可证

| 组件 | 许可证 |
|------|--------|
| **Infinite Canvas**（Web 应用） | 禁止商业用途。个人和公司可使用，禁止修改/封装成商业产品。商用须取得授权。基于本代码二次开发必须保持开源并注明来源作者。 |
| **MSE**（`mse/` 目录） | Apache 2.0 |
