# -*- coding: utf-8 -*-
"""上架前修正：README 数字与路由、package.json 字段、LICENSE 补充 vendor 声明、CLIENT_BUILD。"""
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"


def patch(rel, pairs, must=True):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old)
        if n == 0 and not must:
            continue
        assert n >= 1, f"{rel}: 未找到 {old[:40]!r}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# ---------------------------------------------------------------- README：数字与路由
patch(
    "README.md",
    [
        ("| 元素库 | 7 组 40+ 个元素，点一下插入；行内元素会包裹选中文字 |",
         "| 元素库 | 6 组 42 个元素，点一下插入；行内元素会包裹选中文字 |"),
        ("**元素库 7 组 40+ 个**", "**元素库 6 组 42 个**"),
        ("去 AI 味 | 12 条确定性规则", "去 AI 味 | 10 条确定性规则"),
        ("55 项断言", "54 项断言"),
        ("`/dsh-wechat-typeset/*`", "`/dsh-wechat-tool/*`"),
        ("node dev/smoke.cjs             # 55 项", "node dev/smoke.cjs             # 54 项"),
        ("├── dev/\n    ├── build.py", "├── dev/\n    ├── build.mjs"),
    ],
)

# ---------------------------------------------------------------- package.json
p = os.path.join(ROOT, "package.json")
d = json.load(open(p, encoding="utf-8"))

# engines：照 dsh-wechat-studio 的写法，加下界与上界
d["engines"] = {"node": ">=20", "dsh": ">=0.2.1-rc.5 <0.3.0-0"}

# exports：补 cordis.patch.yml
d["exports"]["./cordis.patch.yml"] = "./cordis.patch.yml"

# files：群二维码不随包发布（7 天就过期，还会留在 npm 历史里）
files = [f for f in d["files"] if f != "docs"]
for extra in ("dev/build.mjs",):
    if extra not in files:
        files.append(extra)
d["files"] = files

# scripts：prepack 用 Node 构建，去掉 Python 依赖
d["scripts"] = {
    "build": "node dev/build.mjs",
    "smoke": "node dev/smoke.cjs",
    "prepack": "node dev/build.mjs",
}

with open(p, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("ok package.json（engines/exports/files/scripts）")

# ---------------------------------------------------------------- CLIENT_BUILD
patch(
    "src/shell.js",
    [("const CLIENT_BUILD = '0.3.0+build1'", "const CLIENT_BUILD = '0.19.0'")],
)

# ---------------------------------------------------------------- LICENSE
p = os.path.join(ROOT, "LICENSE")
s = open(p, encoding="utf-8").read()
old = "本项目的排版渲染内核（vendor/themes.js、markdown.js、render.js、checker.js）移植自"
if old in s:
    s = s.replace(old, "本项目的排版渲染内核（vendor/themes.js、markdown.js、decorations.js、render.js、checker.js、templates.js）移植自")
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok LICENSE")
else:
    print("LICENSE 里没找到 vendor 声明段，需人工确认")
    print(s[-600:])
