# -*- coding: utf-8 -*-
"""修正 chapter 缺收尾 :::（解析器会吞正文），补两处渐变高亮，重渲染并提交。"""
import io
import json
import os
import re
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
PROMO = os.path.join(ROOT, "docs", "promo")
md_path = os.path.join(PROMO, "article.md")
md = open(md_path, encoding="utf-8").read()

# 1) 给缺收尾的 chapter 补上 :::
lines = md.split("\n")
fixed = []
added = 0
for i, line in enumerate(lines):
    fixed.append(line)
    if line.startswith("::: chapter"):
        # 向后找下一个非空行；若它不是 ':::'，就补一行
        j = i + 1
        while j < len(lines) and lines[j].strip() == "":
            j += 1
        if j < len(lines) and lines[j].strip() != ":::":
            fixed.extend([":::", ""])
            added += 1
md = "\n".join(fixed)
print("补上 chapter 收尾:", added, "处")

# 2) 补两处渐变高亮
pairs = [
    ("选中文字再点元素，会自动把选中内容包进去——手写 HTML 做不到这么顺手。",
     "选中文字再点元素，会:grad[@4:自动把选中内容包进去]:——手写 HTML 做不到这么顺手。"),
    ("60% 变黄、80% 变红；复制前超过 80% 会拦一次。",
     "60% 变黄、80% 变红；:grad[@4:复制前超过 80% 会拦一次]:。"),
]
for old, new in pairs:
    if md.count(old) == 1:
        md = md.replace(old, new)
        print("ok 渐变:", old[:16])

open(md_path, "w", encoding="utf-8", newline="\n").write(md)

# 3) 重新渲染
node = os.environ["DSH_NODE_EXECUTABLE"]
r = subprocess.run([node, os.path.join(PROMO, "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", (r.stdout or r.stderr).strip()[:150])
body = open(os.path.join(PROMO, "body.html"), encoding="utf-8").read()
print(
    "自检:",
    {
        "章节": body.count("margin:-20px 0 0 10px"),
        "92px": body.count("font-size:92px"),
        "渐变高亮": body.count("linear-gradient(100deg"),
        "SVG": body.count("<svg"),
        "配图": body.count("【配图"),
        "总字节": len(body.encode("utf-8")),
    },
)

page_path = os.path.join(PROMO, "promo.html")
old = open(page_path, encoding="utf-8").read()
head, _, tail = old.partition('<div class="paper" id="paper">')
rest = tail.split("</div>", 1)[1]
page = head + '<div class="paper" id="paper">' + body + "</div>" + rest
open(page_path, "w", encoding="utf-8", newline="\n").write(page)
print("promo.html:", len(page))

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "docs(promo): 修 chapter 缺收尾导致吞正文；补两处渐变高亮；重渲染"],
    cwd=ROOT,
    check=True,
)
print("committed")
