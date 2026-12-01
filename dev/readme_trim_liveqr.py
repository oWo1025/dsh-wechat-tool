# -*- coding: utf-8 -*-
"""README：删掉活码原理长文，只留群二维码 + 过期怎么办；同时移除未启用的 Pages 落地页。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"
P = os.path.join(ROOT, "README.md")
s = open(P, encoding="utf-8").read()

start = s.index("## 交流与反馈")
end = s.index("## 许可")

NEW = """## 交流与反馈

用得顺手或不顺手，都欢迎直接提 [Issue](https://github.com/oWo1025/dsh-wechat-tool/issues)。

### 微信交流群

<img src="docs/wechat-qr.png" alt="群聊：一起 AI，一路成长 2" width="240">

群聊「一起 AI，一路成长 2」。微信群二维码 7 天过期，失效了就开个
[issue](https://github.com/oWo1025/dsh-wechat-tool/issues) 找我要新码，
或者加微信 **oWo1025**（备注「排版」）我拉你进群。

"""

s = s[:start] + NEW + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("README 已精简")

# 移除未启用的 Pages 落地页与相关文件（用到时再加回来）
for rel in [".github/workflows/pages.yml", "docs/join/index.html", "docs/wechat-qr.json"]:
    path = os.path.join(ROOT, rel.replace("/", os.sep))
    if os.path.exists(path):
        os.remove(path)
        print("removed", rel)
