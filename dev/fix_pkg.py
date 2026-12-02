# -*- coding: utf-8 -*-
"""修 package.json：build 用 Node 构建器、加 prepack 守卫、发布包不带 docs、补 cordis.patch.yml 导出。"""
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
p = r"E:\dsh\wechat-tool\package.json"
d = json.load(open(p, encoding="utf-8"))

d["scripts"] = {
    "build": "node dev/build.mjs",
    "prepack": "node dev/build.mjs",
    "smoke": "node dev/smoke.cjs",
    "test": "node dev/smoke.cjs && node dev/test_palette.cjs && node dev/test_storage.cjs && node dev/test_turn_aggregate.cjs && node dev/test_motion.cjs",
}

files = [f for f in d.get("files", []) if f != "docs"]
d["files"] = files

exports = d.get("exports") or {}
exports.setdefault("./cordis.patch.yml", "./cordis.patch.yml")
d["exports"] = exports

with open(p, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("scripts:", json.dumps(d["scripts"], ensure_ascii=False))
print("files:", files)
print("exports:", list(exports.keys()))
