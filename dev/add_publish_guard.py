# -*- coding: utf-8 -*-
"""加发布守卫：npm publish 前自动构建 + 跑全部测试；并加 publishConfig。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
p = r"E:\dsh\wechat-tool\package.json"
d = json.load(open(p, encoding="utf-8"))

scripts = d.get("scripts") or {}
scripts["prepublishOnly"] = "node dev/build.mjs && npm test"
d["scripts"] = scripts

# 未加作用域也要显式 public，避免以后改成 @scope/ 时踩权限坑
d["publishConfig"] = {"access": "public"}

with open(p, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("prepublishOnly:", scripts["prepublishOnly"])
print("publishConfig:", d["publishConfig"])
