"""
轨道清道夫 —— MSE 漫剧示例

这个示例展示了如何使用 MSE 复现我们在"轨道清道夫"项目中
手动完成的全部工作流程：定义角色锚点 → 设定分镜表 →
自动生成 ComfyUI prompt 和 Bernini 视频 prompt → 导出文件 → 打包存档。

运行方式：
  python examples/轨道清道夫示例.py

输出位置：
  ./output/轨道清道夫/  （prompt 文件、.manga 存档）
"""

import os
import sys

# 将项目根目录加入路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mse.ic_adapter.bridge import SceneBuilder


def main():
    # ── 1. 创建场景构建器 ──────────────────────────────────
    output_dir = os.path.join(os.path.dirname(__file__), "output", "轨道清道夫")
    builder = SceneBuilder(manga_dir=output_dir)

    # ── 2. 注册角色锚点 ────────────────────────────────────
    # 这是我们之前手动设定的"太空垃圾回收员"
    builder.register_character(
        name="回收员",
        reference_image_path="轨道清道夫_角色设定图.png",  # 在 assets/ 目录下
        prompt_description=(
            "astronaut in reinforced orange-gray spacesuit with recycled-material patches, "
            "helmet visor reflecting debris, medium build, professional space worker"
        ),
        gender="male",
        tags=["主角"],
    )

    # ── 3. 定义分镜表 ──────────────────────────────────────
    # 数据来自我们之前写的 03_分镜表.md
    builder.add_shot(
        number="1-01",
        sequence=1,
        scene_type="远景",
        action="远处一个小橙色喷气背包火焰在碎片带中移动",
        environment="低地球轨道碎片带，地球蓝色曲线占据画面下半部分，破碎的太阳能板漂浮",
        lighting="右上角刺眼阳光，地球蓝光补亮碎片阴影面",
        camera_movement="固定镜头",
        duration_sec=6.0,
        characters=["回收员"],
    )
    builder.add_shot(
        number="1-02",
        sequence=1,
        scene_type="中景",
        action="回收员接近一块废弃卫星残骸，手持切割工具启动",
        environment="废弃卫星残骸附近，周围散布金属碎片和电缆",
        lighting="工具前端发出蓝色切割光，头盔灯照亮面部",
        camera_movement="缓慢推进",
        duration_sec=5.0,
        characters=["回收员"],
    )
    builder.add_shot(
        number="1-03",
        sequence=1,
        scene_type="特写",
        action="切割工具接触卫星外壳，火花四溅，金属碎片在零重力下飘散",
        environment="切割点特写，焊花照亮周围的黑暗",
        lighting="切割火花作为主光源，产生橙蓝色对比",
        camera_movement="固定镜头",
        duration_sec=4.0,
        characters=["回收员"],
    )

    # ── 4. 生成并导出提示词 ────────────────────────────────
    print("=" * 60)
    print("MSE 漫剧故事线引擎 — 轨道清道夫示例")
    print("=" * 60)

    print("\n>> 生成 ComfyUI 提示词...")
    comfy_prompts = builder.build_prompts()
    for num, prompt in comfy_prompts.items():
        print(f"  [{num}] 已生成 ({len(prompt)} 字符)")

    print("\n>> 生成 Bernini 视频提示词...")
    bernini_prompts = builder.build_bernini_prompts()
    for num, prompt in bernini_prompts.items():
        print(f"  [{num}] 已生成 ({len(prompt)} 字符)")

    print(f"\n>> 导出提示词文件到: {output_dir}")
    builder.export_prompts_to_files(output_dir)

    # ── 5. 保存为 .manga 存档 ─────────────────────────────
    manga_path = os.path.join(output_dir, "轨道清道夫.manga")
    print(f"\n>> 打包存档: {manga_path}")
    builder.save_manga(manga_path)

    print("\n" + "=" * 60)
    print("[OK] 完成！文件结构：")
    print(f"  {output_dir}/")
    print(f"    ├── 1-01.txt           ← ComfyUI prompt")
    print(f"    ├── 1-02.txt")
    print(f"    ├── 1-03.txt")
    print(f"    ├── bernini_prompts/   ← Bernini 视频 prompt")
    print(f"    │   ├── 1-01_video.txt")
    print(f"    │   ├── 1-02_video.txt")
    print(f"    │   └── 1-03_video.txt")
    print(f"    └── 轨道清道夫.manga   ← 完整存档（可恢复）")
    print("=" * 60)


if __name__ == "__main__":
    main()
