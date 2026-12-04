# -*- coding: utf-8 -*-
"""市场/ npm 展示优化：修正 screenshots.json 结构、README 徽章与过期数字。"""
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

# ---------------------------------------------------------------- 1. screenshots.json
# 上游探针（probe-screenshots.mjs）只接受字符串数组：
#   ["assets/a.png"] / {"screenshots": ["assets/a.png"]} / {url: [...]}
# 对象形式会被判成 "every entry must be a non-empty string"，市场就不显示截图。
shots = [
    "assets/screenshots/01-workbench.png",
    "assets/screenshots/02-elements.png",
    "assets/screenshots/03-motion.png",
    "assets/screenshots/04-calendar.png",
    "assets/screenshots/05-palette.png",
    "assets/screenshots/06-style-fingerprint.png",
    "assets/screenshots/07-ai-smell.png",
    "assets/screenshots/08-guide.png",
]
for s in shots:
    assert os.path.exists(os.path.join(ROOT, s)), "缺图: " + s
assert len(shots) <= 8, "上游上限 8 张"
with open(os.path.join(ROOT, "screenshots.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump({"screenshots": shots}, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("screenshots.json 改成字符串数组:", len(shots), "张")

# ---------------------------------------------------------------- 2. README 徽章
rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()

old_badges = """[![DSH](https://img.shields.io/badge/DeepSeek%20Harness-0.2.x-111?style=flat-square)](https://github.com/deepseek-ai/deepseek-harness)
[![MIT](https://img.shields.io/badge/license-MIT-4d6bfe?style=flat-square)](LICENSE)
[![version](https://img.shields.io/badge/version-0.19.0-111?style=flat-square)](CHANGELOG.md)"""
new_badges = """[![npm](https://img.shields.io/npm/v/dsh-wechat-tool?style=flat-square&color=4d6bfe)](https://www.npmjs.com/package/dsh-wechat-tool)
[![downloads](https://img.shields.io/npm/dm/dsh-wechat-tool?style=flat-square&color=111)](https://www.npmjs.com/package/dsh-wechat-tool)
[![DSH](https://img.shields.io/badge/DeepSeek%20Harness-0.2.x-111?style=flat-square)](https://github.com/deepseek-ai/deepseek-harness)
[![MIT](https://img.shields.io/badge/license-MIT-111?style=flat-square)](LICENSE)
[![market](https://img.shields.io/badge/插件市场-文档与渲染-4d6bfe?style=flat-square)](https://github.com/awesome-dsh-plugin/awesome-dsh-plugin)"""
if old_badges in r:
    r = r.replace(old_badges, new_badges)
    print("README 徽章已更新（npm 版本/下载量/市场分类）")
else:
    print("!! 徽章块没匹配上，跳过")

# ---------------------------------------------------------------- 3. 过期数字
pairs = [
    ("smoke.cjs        54 项断言（渲染管线 + 槽位注册 + 文风内核）",
     "smoke.cjs        58 项断言（渲染管线 + 槽位注册 + 文风内核）"),
    ("node dev/smoke.cjs             # 54 项断言",
     "node dev/smoke.cjs             # 58 项断言"),
]
for old, new in pairs:
    if old in r:
        r = r.replace(old, new)
        print("ok 更新断言数:", new[:36])

# 顶部加一行「一行装」
if "npm i dsh-wechat-tool" not in r:
    anchor = "\n<img src=\"docs/hero.svg\""
    assert anchor in r, "找不到 hero 锚点"
    r = r.replace(
        anchor,
        "\n```bash\nnpm i dsh-wechat-tool\n# 或在 DSH 里：插件 → 添加插件 → 输入 dsh-wechat-tool\n```\n" + anchor,
        1,
    )
    print("README 顶部已加一行安装命令")

open(rd, "w", encoding="utf-8", newline="\n").write(r)
print("README ->", len(r), "字符")
