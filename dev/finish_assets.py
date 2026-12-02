# -*- coding: utf-8 -*-
"""截图后的收尾：动效分组挪到「自定义装饰」下方、动效行窄栏换行、截图重命名与清单、README 截图区。"""
import io
import json
import os
import shutil
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
SHOTS = os.path.join(ROOT, "assets", "screenshots")


# ---------------------------------------------------------------- 1. 代码：分组顺序 + 窄栏换行
def patch_pairs(rel, pairs):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, f"{rel}: {old[:50]!r} 命中 {n}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


patch_pairs(
    "src/shell.js",
    [
        # 只给两个分组打标记，用 flex order 调整先后（容器改成 flex 列）
        (
            "                // 动效（动态 SVG）：和装饰一样就地展开，不弹浮层\n                (() => {",
            "                // 动效（动态 SVG）：和装饰一样就地展开，不弹浮层\n                // 用 order 排在「自定义装饰」之后（容器是 flex 列）\n                (() => {",
        ),
        (
            """                    'div',
                    { className: 'wt-group' },
                    h(
                      'button',
                      {
                        type: 'button',
                        className: motionOpen ? 'wt-group-head is-open' : 'wt-group-head',""",
            """                    'div',
                    { className: 'wt-group is-motion' },
                    h(
                      'button',
                      {
                        type: 'button',
                        className: motionOpen ? 'wt-group-head is-open' : 'wt-group-head',""",
        ),
        (
            """                h(
                  'div',
                  { className: 'wt-group' },
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-group-head',
                      onClick: () => setOpenGroups((prev) => ({ ...prev, [t('customDecos')]: !prev[t('customDecos')] })),""",
            """                h(
                  'div',
                  { className: 'wt-group is-custom' },
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-group-head',
                      onClick: () => setOpenGroups((prev) => ({ ...prev, [t('customDecos')]: !prev[t('customDecos')] })),""",
        ),
        # CSS：容器 flex 列 + order + 动效行换行
        (
            ".wt-pane-rail{flex:none;width:212px;border-right:1px solid var(--wt-line);background:var(--wt-surface);overflow-y:auto}",
            ".wt-pane-rail{flex:none;width:212px;border-right:1px solid var(--wt-line);background:var(--wt-surface);"
            "overflow-y:auto;display:flex;flex-direction:column}\n"
            ".wt-pane-rail > *{flex:none}\n"
            ".wt-group.is-custom{order:1}\n"
            ".wt-group.is-motion{order:2}",
        ),
        (
            ".wt-motion-item{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--wt-border);font-size:12.5px}",
            ".wt-motion-item{display:flex;align-items:center;flex-wrap:wrap;gap:6px;padding:6px 0;"
            "border-top:1px solid var(--wt-border);font-size:12.5px}",
        ),
        (
            ".wt-motion-meta{flex:none;font-size:11px;color:var(--wt-caption)}",
            ".wt-motion-meta{flex:none;font-size:11px;color:var(--wt-caption)}\n"
            ".wt-motion-item .wt-style-use,.wt-motion-item .wt-style-del{margin-left:0}",
        ),
    ],
)

# ---------------------------------------------------------------- 2. 截图重命名
renames = {
    "01-workbench.png": "01-workbench.png",
    "03-workbench.png": "02-elements.png",
    "04-motion.png": "03-motion.png",
    "日历排期.png": "04-calendar.png",
    "自定义颜色.png": "05-palette.png",
}
os.makedirs(SHOTS, exist_ok=True)
for old, new in renames.items():
    src = os.path.join(SHOTS, old)
    dst = os.path.join(SHOTS, new)
    if os.path.exists(src) and src != dst:
        if os.path.exists(dst):
            os.remove(dst)
        os.rename(src, dst)
        print("rename:", old, "->", new)

dup = os.path.join(SHOTS, "02-workbench.png")
if os.path.exists(dup):
    os.remove(dup)
    print("删除重复截图: 02-workbench.png")

# ---------------------------------------------------------------- 3. screenshots.json
def size_of(path):
    from PIL import Image

    with Image.open(path) as im:
        return im.size


shots = []
meta = [
    ("01-workbench.png", "工作台全貌", "左元素库 / 中 Markdown / 右 677px 预览，底栏显示体积与体检结果"),
    ("02-elements.png", "元素库分组展开", "分组头为「图标 + 名称 + 胶囊数字」，展开时图标与数字变主题色"),
    ("03-motion.png", "动效（动态 SVG）", "导入带 SMIL 的 SVG，三档模式 + 插入正文 / 复制动效代码"),
    ("04-calendar.png", "排期日历", "把文稿拖到日期格子完成排期，同一天可放多篇"),
    ("05-palette.png", "自定义配色", "四色一组，支持系统取色或直接填 #rrggbb"),
]
for name, title, desc in meta:
    p = os.path.join(SHOTS, name)
    if not os.path.exists(p):
        continue
    w, h = size_of(p)
    shots.append(
        {
            "file": f"assets/screenshots/{name}",
            "title": title,
            "description": desc,
            "width": w,
            "height": h,
        }
    )

manifest = {"name": "公众号助手 · dsh-wechat-tool", "version": "0.27.0", "screenshots": shots}
with open(os.path.join(ROOT, "screenshots.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("screenshots.json:", len(shots), "张")

# ---------------------------------------------------------------- 4. README 截图区
rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()
if "assets/screenshots" not in r:
    block = (
        "\n## 实机截图\n\n"
        "![工作台](assets/screenshots/01-workbench.png)\n\n"
        "| 元素库 | 动效 |\n"
        "|---|---|\n"
        "| ![元素库](assets/screenshots/02-elements.png) | ![动效](assets/screenshots/03-motion.png) |\n\n"
        "| 排期日历 | 自定义配色 |\n"
        "|---|---|\n"
        "| ![排期](assets/screenshots/04-calendar.png) | ![配色](assets/screenshots/05-palette.png) |\n\n"
    )
    anchor = "\n## "
    i = r.find(anchor)
    assert i > 0, "README 里找不到章节锚点"
    r = r[:i] + block + r[i:]
    open(rd, "w", encoding="utf-8", newline="\n").write(r)
    print("README 已插入截图区")
