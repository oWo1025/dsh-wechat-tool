# -*- coding: utf-8 -*-
"""修复 EN_TEXT：中文键必须加引号（全角逗号/引号不是合法标识符）。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()

start = s.index("    const EN_TEXT = {")
end = s.index("    /** 取显示文案：中文原样，英文查表，查不到退回中文。 */")

entries = [
    ("文本", "Text"),
    ("行内强调", "Inline"),
    ("行内美化", "Inline style"),
    ("序号标记", "Numbers"),
    ("结构", "Structure"),
    ("媒体", "Media"),
    ("AI 高频词", "AI cliches"),
    ("「不仅…更是」句式", "not only ... but also"),
    ("三段式排比", "Rule of three"),
    ("套话式总结", "Stock conclusion"),
    ("时代背景套话", "Era-setting filler"),
    ("「希望本文…」", "Hope this helps"),
    ("英文 AI 词", "English AI words"),
    ("破折号过多", "Too many dashes"),
    ("感叹号过多", "Too many exclamation marks"),
    ("加粗过多", "Too much bold"),
    ("换成具体动作或数字", "use a concrete action or number"),
    ("拆成两句，或直接说后半句", "split into two sentences"),
    ("改成两点或四点，三连最像模型", "use two or four points"),
    ("结尾换成一句具体判断", "end with one concrete judgement"),
    ("从具体场景开头", "open with a concrete scene"),
    ("删掉，读者自己会判断", "delete it"),
    ("换成日常表达", "use plain wording"),
    ("超过 6 处，换逗号", "over 6, use commas"),
    ("连续感叹号很像营销号", "reads like a spam account"),
    ("重点超过 8 处等于没有重点", "over 8 emphases means none"),
]

body = "\n".join('      "%s": "%s",' % (zh, en) for zh, en in entries)
block = "    const EN_TEXT = {\n" + body + "\n    }\n\n"

s = s[:start] + block + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("EN_TEXT 已重写为带引号键，共", len(entries), "条")
