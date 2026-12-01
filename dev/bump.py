# -*- coding: utf-8 -*-
"""版本升到 0.2.0（新增新手引导、整篇模板、去 AI 味检查、图片提示）。"""
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = os.path.join(ROOT, "package.json")
d = json.load(open(p, encoding="utf-8"))
d["version"] = "0.2.0"
json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
open(p, "a", encoding="utf-8").write("\n")
print("package.json ->", d["version"])

i = os.path.join(ROOT, "index.js")
s = open(i, encoding="utf-8").read()
assert s.count("const VERSION = '0.1.0'") == 1
open(i, "w", encoding="utf-8", newline="\n").write(s.replace("const VERSION = '0.1.0'", "const VERSION = '0.2.0'"))
print("index.js -> 0.2.0")
