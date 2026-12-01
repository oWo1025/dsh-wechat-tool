# -*- coding: utf-8 -*-
"""0.9.0：版本号与 changelog。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

# 版本
p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.8.0'", "const VERSION = '0.9.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.9.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

# changelog
c = ROOT + r"\CHANGELOG.md"
s = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = """## 0.9.0 — 文风指纹吸收 guizang-voice 的设计

参考 `dsh-guizang-design/own-skills/guizang-voice/SKILL.md`，补齐了我们原来缺的四块：

- **人可读的 Markdown 档案**：七个固定小节（节奏与结构 / 人称与称呼 / 常用词与不用的词 /
  判断与语气 / 标点与混排 / 原文参照），面板里点「档案」直接看、可复制。
- **负向清单**：样本里从未出现的 AI 高频词（赋能 / 抓手 / 闭环 / 底层逻辑 …）会被列进改写指令，
  明确要求避开。用词是「样本里从未出现」，不写成「你从不用」——那是过度推断。
- **新增四个可机检维度**：确定程度（留余地 vs 直接判断）、中英混排（是否留空格）、
  数字写法（阿拉伯 vs 中文）、称呼读者（你 / 你们 / 大家 / 读者）。
- **置信度标注**：按样本字数分低 / 中 / 高（<1200 / <3000 / ≥3000 字），
  样本少时档案里直接写「置信度：低（样本少）」。
- 原文参照从 220 字收紧到 **150 字**（对方 skill 的建议值）。

"""
assert s.startswith(head)
s = head + entry + s[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(s)
print("version 0.9.0 + changelog ok")
