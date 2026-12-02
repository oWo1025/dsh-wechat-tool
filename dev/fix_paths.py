# -*- coding: utf-8 -*-
"""把脚本里的绝对路径改成相对路径（CI 里仓库不在 E:/dsh）。"""
import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

# 1) dev/test_*.cjs：读 client.js
for name in ["test_motion.cjs", "test_palette.cjs", "test_storage.cjs", "test_turn_aggregate.cjs"]:
    p = os.path.join(ROOT, "dev", name)
    s = open(p, encoding="utf-8").read()
    before = s
    # 顶部确保有 path 引入
    if "require('node:path')" not in s:
        s = s.replace("const fs = require('node:fs')", "const fs = require('node:fs')\nconst path = require('node:path')", 1)
    s = s.replace("'E:/dsh/wechat-tool/client.js'", "path.join(__dirname, '..', 'client.js')")
    s = s.replace('"E:/dsh/wechat-tool/client.js"', "path.join(__dirname, '..', 'client.js')")
    if s != before:
        open(p, "w", encoding="utf-8", newline="\n").write(s)
        print("ok", name)

# 2) docs/promo/_check.cjs：读 vendor 目录
p = os.path.join(ROOT, "docs", "promo", "_check.cjs")
s = open(p, encoding="utf-8").read()
if "E:/dsh/wechat-tool/vendor" in s:
    if "require('node:path')" not in s:
        s = s.replace("const fs = require('node:fs')", "const fs = require('node:fs')\nconst path = require('node:path')", 1)
    s = s.replace("path.join('E:/dsh/wechat-tool/vendor', n)", "path.join(__dirname, '..', '..', 'vendor', n)")
    s = s.replace("'E:/dsh/wechat-tool/vendor'", "path.join(__dirname, '..', '..', 'vendor')")
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok docs/promo/_check.cjs")

# 3) 复查
bad = []
for dirpath, dirs, files in os.walk(ROOT):
    if ".git" in dirpath or "node_modules" in dirpath:
        continue
    for f in files:
        if not f.endswith((".cjs", ".mjs", ".js")):
            continue
        fp = os.path.join(dirpath, f)
        t = open(fp, encoding="utf-8", errors="ignore").read()
        if re.search(r"[\x27\"]E:[\\/]", t):
            bad.append(fp.replace(ROOT + "\\", ""))
print("剩余绝对路径:", bad or "无")
