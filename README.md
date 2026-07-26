# Manga Storyline Engine (MSE)

> AI 漫剧/微电影创作的 Python 辅助框架 — 角色锚点、分镜生成、ComfyUI 工作流注入、.manga 存档格式。

---

## 这解决什么问题？

做 AI 漫剧最头疼的几个问题：

| 问题 | 说明 |
|------|------|
| 角色崩脸 | 同一个角色，上一镜还是这个人，下一镜就换了张脸 |
| 分镜全靠手写 | 每个镜头都要手动构建 prompt，十个镜头就是十次重复劳动 |
| 流程断裂 | ComfyUI 出图 → Bernini 出视频，中间全靠手抄 |
| 没有存档 | 图片散落在不同文件夹，下次打开全凭记忆 |

**MSE 就是为这些场景设计的。**

---

## 核心模块

```
mse/
├── core/               # 核心逻辑
│   ├── character_anchor.py     → 角色锚点系统
│   └── storyboard_generator.py → 分镜流生成器
├── ic_adapter/
│   └── bridge.py               → Infinite-Canvas 适配桥
├── workflow_utils/
│   └── injector.py             → ComfyUI 工作流注入器
└── formats/
    └── manga_archive.py        → .manga 存档格式
```

| 模块 | 作用 |
|------|------|
| **角色锚点** | 一张设定图 + LoRA，锁住角色在多镜头中不崩。不依赖 UI 框架，纯 Python 调用 |
| **分镜流生成器** | 剧本 → 分镜列表 → 自动生成 ComfyUI prompt 和 Bernini 视频 prompt |
| **工作流注入器** | 在任意 ComfyUI 工作流 JSON 中动态注入 img2img 参考图节点，不破坏原结构 |
| **.manga 存档** | ZIP + JSON 格式，一个文件打包整个漫剧项目（角色、分镜、生成记录、二进制资源） |
| **IC 适配桥** | 通过 Infinite-Canvas 的文件 API 和 HTTP API 对接，不修改 IC 源码 |

---

## 快速体验

```bash
pip install -e ./mse
python examples/轨道清道夫示例.py
```

输出：
```
>> 生成 ComfyUI 提示词...
  [1-01] 已生成 (387 字符)
  [1-02] 已生成 (386 字符)
  [1-03] 已生成 (357 字符)

>> 生成 Bernini 视频提示词...
  [1-01] 已生成 (491 字符)

>> 打包存档: 轨道清道夫.manga

[OK] 完成！
```

---

## 与 Infinite-Canvas 的关系

MSE **不是** Infinite-Canvas 的复刻或分支，两者的关系是：

- **Infinite-Canvas**（[hero8152/Infinite-Canvas](https://github.com/hero8152/Infinite-Canvas)）— 通用的 AI 画布工具，负责节点编排、多引擎调用、资产管理
- **MSE** — 在 IC 之上叠加的一层漫剧创作专用逻辑，通过 IC 的 API 接口对接

MSE 可以：
- 独立使用（纯生成 prompt 文本）
- 配合 IC 使用（通过适配桥读写 IC 画布状态）

详见 [docs/ic_integration.md](docs/ic_integration.md)。

---

## 项目结构

```
├── mse/                    # MSE Python 库
│   ├── core/               # 角色锚点、分镜生成
│   ├── ic_adapter/         # Infinite-Canvas 适配桥
│   ├── workflow_utils/     # ComfyUI 工作流注入
│   └── formats/            # .manga 存档格式
├── docs/                   # 文档
├── examples/               # 轨道清道夫示例
├── pyproject.toml          # Python 包配置
├── main.py                 # Infinite-Canvas 入口（第三方）
├── static/                 # Infinite-Canvas 前端（第三方）
└── ...
```

---

## 许可证

| 组件 | 许可证 |
|------|--------|
| **MSE**（`mse/` 目录） | Apache 2.0 |
| **Infinite-Canvas**（仓库内第三方代码） | 禁止商业用途。详见 [LICENSE](LICENSE) |
