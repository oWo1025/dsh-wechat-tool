# -*- coding: utf-8 -*-
"""验证 chapter 块，并把推广文的 {{num + 标题}} 换成 chapter。"""
import io
import json
import os
import re
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
PROMO = os.path.join(ROOT, "docs", "promo")

# ---------- 1. 用 node 渲染一段 chapter 做断言
check = r'''
const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path')
const ctx = vm.createContext({ window: {}, console })
for (const n of ['themes.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js']) {
  vm.runInContext(fs.readFileSync(path.join('E:/dsh/wechat-tool/vendor', n), 'utf8'), ctx, { filename: n })
}
const W = ctx.window
for (const k of ['WeThemes', 'WeMarkdown', 'WeDecorations', 'WeRender', 'WeChecker']) ctx[k] = W[k]
const th = W.WeThemes.get('sand')
th.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']
const html = W.WeRender.render('::: chapter 02 | PART 02 | 封面：IP 头像换成黄仁勋，会怎样\n:::\n', th)
const checks = {
  big: html.includes('font-size:92px'),
  label: html.includes('PART 02'),
  overlap: html.includes('margin:-20px 0 0 10px'),
  underline: html.includes('0 0 72 6'),
  gradient: html.includes('fill-opacity'),
}
console.log(JSON.stringify(checks))
'''
open(os.path.join(PROMO, "_check.cjs"), "w", encoding="utf-8", newline="\n").write(check)
node = os.environ["DSH_NODE_EXECUTABLE"]
out = subprocess.run([node, os.path.join(PROMO, "_check.cjs")], capture_output=True, text=True)
print("chapter 自检:", (out.stdout or out.stderr).strip()[:200])

# ---------- 2. 推广文：num + 标题 → chapter
md_path = os.path.join(PROMO, "article.md")
md = open(md_path, encoding="utf-8").read()
pattern = re.compile(r"::: num (\d+) ([^\n]*)\n:::\n\n## ([^\n]+)\n", re.M)
count = len(pattern.findall(md))
md = pattern.sub(lambda m: "::: chapter %s | %s | %s\n:::\n" % (m.group(1), m.group(2).strip(), m.group(3).strip()), md)
open(md_path, "w", encoding="utf-8", newline="\n").write(md)
print("替换为 chapter:", count, "处；剩余 num:", md.count("::: num "))

# ---------- 3. 重新渲染正文并拼页面
r = subprocess.run([node, os.path.join(PROMO, "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", (r.stdout or r.stderr).strip()[:160])
body = open(os.path.join(PROMO, "body.html"), encoding="utf-8").read()
print("自检:", {"chapter块": body.count("margin:-20px 0 0 10px"), "下划线": body.count("0 0 72 6"), "92px": body.count("font-size:92px"), "渐变高亮": body.count("linear-gradient(100deg"), "SVG": body.count("<svg"), "配图": body.count("【配图")})

page_path = os.path.join(PROMO, "promo.html")
old = open(page_path, encoding="utf-8").read()
head, _, tail = old.partition('<div class="paper" id="paper">')
rest = tail.split("</div>", 1)[1]
page = head + '<div class="paper" id="paper">' + body + "</div>" + rest
open(page_path, "w", encoding="utf-8", newline="\n").write(page)
print("promo.html:", len(page))

# ---------- 4. 版本 + changelog + 提交
s = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.22.0'", "const VERSION = '0.23.0'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s)
pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.23.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 0.23.0 — 章节头区块 ::: chapter",
    "",
    "对照原文的完整标记后新增：巨号数字 + PART 小标签 + 标题 + 胶囊下划线，一个块搞定。",
    "",
    "- 语法：`::: chapter 02 | PART 02 | 封面：IP 头像换成黄仁勋，会怎样`",
    "- 重叠效果用的是**负上边距**（`margin:-20px 0 0 10px`），不是负行高：",
    "  数字容器固定 `height:70px; overflow:hidden`，标题用负 margin 吸进这块区域。",
    "- 小标签 `PART 02`：11px / 800 / 字距 3px / 强调色 / `margin-left:14px` / `vertical-align:30px`。",
    "- 装饰下划线：**72×6 的 SVG 胶囊**（rx=3），底色沙色，左侧 6px 圆头强调色，",
    "  再接 44 条 1.5px 宽的 rect、`fill-opacity` 递减，做出一段渐变过渡。",
    "- 元素库「结构」分组新增「章节头」。推广文 6 个章节已全部换成 chapter。",
    "",
    "",
]
ch = ROOT + r"\CHANGELOG.md"
t = open(ch, encoding="utf-8").read()
headmark = "# Changelog\n\n"
t = headmark + "\n".join(lines) + t[len(headmark):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.23.0: 新增 ::: chapter 章节头（巨号数字+PART标签+负边距标题+胶囊下划线）"],
    cwd=ROOT,
    check=True,
)
print("committed")
