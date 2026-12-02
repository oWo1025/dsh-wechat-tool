# -*- coding: utf-8 -*-
"""0.24.3：auto 模式强制只播一遍（剥掉源的 repeatCount），loop 强制循环；补测试与文案。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
P = os.path.join(ROOT, "src", "shell.js")
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    assert s.count(old) == 1, f"{label}: {s.count(old)}"
    s = s.replace(old, new)
    print("ok", label)


# 1) auto：剥掉源里的 repeatCount（SMIL 默认就是播一遍）
sub(
    """        if (mode === 'auto+loop') {""",
    """        if (mode === 'auto') {
          // 「播放一遍」必须覆盖源设置：很多设计工具导出的 SVG 自带 indefinite
          svg = svg.replace(/\\s+repeatCount=["'][^"']*["']/gi, '')
          svg = svg.replace(/\\s+repeatDur=["'][^"']*["']/gi, '')
        }
        if (mode === 'auto+loop') {""",
    "auto-once",
)

# loop 分支要先清掉源的 repeatCount 再补 indefinite，避免出现两个属性
sub(
    """        if (mode === 'auto+loop') {
          svg = svg.replace(/(<(?:animate|animateTransform|animateMotion)\\b)(?![^>]*\\brepeatCount=)/gi, '$1 repeatCount="indefinite"')
        }""",
    """        if (mode === 'auto+loop') {
          svg = svg.replace(/\\s+repeatCount=["'][^"']*["']/gi, '')
          svg = svg.replace(/(<(?:animate|animateTransform|animateMotion)\\b)(?![^>]*\\brepeatCount=)/gi, '$1 repeatCount="indefinite"')
        }""",
    "loop-force",
)

# 2) 文案：说清楚两个模式的差别
sub(
    "        motionAuto: '自动播放一遍',",
    "        motionAuto: '自动播放一遍（忽略源文件的循环设置）',",
    "dict-zh-auto",
)
sub(
    "        motionLoop: '自动播放 + 循环（推荐）',",
    "        motionLoop: '自动播放 + 循环（推荐）',",
    "dict-zh-loop",
)
sub(
    "        motionAuto: 'Play once',",
    "        motionAuto: 'Play once (ignores the source loop setting)',",
    "dict-en-auto",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))

# 3) 测试：补两条断言
T = os.path.join(ROOT, "dev", "test_motion.cjs")
t = open(T, encoding="utf-8").read()
if "auto 覆盖源的 repeatCount" not in t:
    old = "// 4) static：剥掉全部动画"
    new = """// 3.5) auto 必须覆盖源的循环设置（源文件常自带 indefinite）
const LOOPY = SAMPLE.replace('values="0 20;0 0" dur="1s"', 'values="0 20;0 0" dur="1s" repeatCount="indefinite"')
const autoOnce = ctx.__norm(LOOPY, 'auto')
ok('auto 覆盖源的 repeatCount', !/repeatCount/.test(autoOnce), autoOnce.match(/repeatCount[^ >]*/)?.[0] || '已清除')
const autoLoop = ctx.__norm(LOOPY, 'auto+loop')
ok('loop 补回 repeatCount', /repeatCount="indefinite"/.test(autoLoop))
ok('loop 不出现重复的属性', (autoLoop.match(/repeatCount=/g) || []).length === (autoLoop.match(/<animate/g) || []).length)

// 4) static：剥掉全部动画"""
    assert t.count(old) == 1
    t = t.replace(old, new)
    open(T, "w", encoding="utf-8", newline="\n").write(t)
    print("ok 测试补充")

# 4) 版本与 changelog
s2 = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.24.2'", "const VERSION = '0.24.3'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s2)
pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.24.3"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 0.24.3 — 动效两个模式真正区分",
    "",
    "- 问题：源 SVG 常自带 `repeatCount=\"indefinite\"`（设计工具导出），而「播放一遍」原来按参考方案",
    "  **保留源设置**，于是两个模式表现完全一样，都在循环。",
    "- 改为**模式强制覆盖**：`auto` 剥掉源里的 `repeatCount` / `repeatDur`（SMIL 缺省即播一遍）；",
    "  `auto+loop` 先清除再统一补 `indefinite`，不会出现重复属性。",
    "- 文案跟随：`自动播放一遍（忽略源文件的循环设置）`。",
    "- `test_motion.cjs` 增加 3 条断言（覆盖源循环 / 补回循环 / 不重复属性）。",
    "",
    "",
]
ch = ROOT + r"\CHANGELOG.md"
txt = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
txt = head + "\n".join(lines) + txt[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(txt)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.24.3: auto 强制播一遍（剥源 repeatCount），loop 强制循环；补 3 条动效断言"],
    cwd=ROOT,
    check=True,
)
print("committed")
