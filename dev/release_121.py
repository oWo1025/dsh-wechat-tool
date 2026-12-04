# -*- coding: utf-8 -*-
"""1.2.1：巨型序号不再被裁切；渐变高亮支持双色（@1>@3）。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, f"{rel}: {old[:60]!r} 命中 {n}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# ---------------------------------------------------------------- 1. 巨型序号：不再裁切
patch(
    "vendor/render.js",
    [
        (
            """        var numStyle = 'display:block;margin:56px 0 30px;';
        var lineStyle = 'margin:0 0 0 -3px;line-height:0.82;height:70px;white-space:nowrap;overflow:hidden;text-align:left;';""",
            """        // 单独使用时不再裁切：之前固定 height:70px + overflow:hidden 是为了和标题重叠，
        // 但那只有 ::: chapter 才需要；裸用 ::: num 会把数字底部切掉、还留一行空白。
        var numStyle = 'display:block;margin:44px 0 6px;';
        var lineStyle = 'margin:0 0 0 -3px;line-height:0.9;white-space:nowrap;overflow:visible;text-align:left;';""",
        ),
    ],
)

# ---------------------------------------------------------------- 2. 渐变高亮：支持双色
patch(
    "vendor/render.js",
    [
        (
            """          if (t.kind === 'grad') {
            // 仿爆款的暖色荧光笔：linear-gradient(100deg, 主色 35%, 主色 18%)
            var gbg = 'linear-gradient(100deg,' + rgbaOf(ihex, 0.45) + ',' + rgbaOf(ihex, 0.18) + ')';""",
            """          if (t.kind === 'grad') {
            // 支持双色：:grad[@1>@3:文字]: 从 @1 渐变到 @3；只有一个颜色时退化为同色深浅
            var gSpec = String(t.color || '')
            var gFrom = ihex
            var gTo = ihex
            if (gSpec.indexOf('>') > -1) {
              var gParts = gSpec.split('>')
              gFrom = colorSpec(gParts[0].trim(), th) || th.colors.main
              gTo = colorSpec(gParts[1].trim(), th) || gFrom
            }
            var gbg = 'linear-gradient(100deg,' + rgbaOf(gFrom, 0.55) + ',' + rgbaOf(gTo, 0.28) + ')';""",
        ),
    ],
)

# ---------------------------------------------------------------- 3. 元素库：补一个双色渐变
p = os.path.join(ROOT, "src", "shell.js")
s = open(p, encoding="utf-8").read()
old = "        { name: '渐变高亮', md: ':grad[@4:{{sel}}]:', inline: true },"
new = (
    "        { name: '渐变高亮', md: ':grad[@4:{{sel}}]:', inline: true },\n"
    "        { name: '双色渐变', md: ':grad[@1>@3:{{sel}}]:', inline: true },"
)
assert s.count(old) == 1
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok shell.js 元素库加「双色渐变」")

# ---------------------------------------------------------------- 4. 文档
rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()
if "双色渐变" not in r:
    anchor = "| 大号排版元素 |"
    if anchor in r:
        r = r.replace(
            anchor,
            "| 渐变高亮 | `:grad[@4:文字]:` 单色；`:grad[@1>@3:文字]:` 双色（从 @1 渐变到 @3） |\n" + anchor,
            1,
        )
        open(rd, "w", encoding="utf-8", newline="\n").write(r)
        print("ok README 渐变说明")

# ---------------------------------------------------------------- 5. 版本 + CHANGELOG
s = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.2.0'", "const VERSION = '1.2.1'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s)

pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.2.1"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 1.2.1 — 巨型序号不再被裁切；渐变高亮支持双色",
    "",
    "- **修复巨型序号底部被切 + 多出一行空白**：`::: num` 之前沿用章节头的 `height:70px` +",
    "  `overflow:hidden`（那是为了和标题重叠），裸用时会把数字下半截裁掉。现在改为不裁切、",
    "  上边距 44px、下边距 6px，行高 0.9。重叠效果仍然由 `::: chapter` 提供。",
    "- **渐变高亮支持双色**：`:grad[@1>@3:文字]:` 从 @1 渐变到 @3（透明度 55% → 28%）；",
    "  `:grad[@4:文字]:` 仍是同色深浅。元素库新增「双色渐变」入口。",
    "",
    "",
]
ch = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

# ---------------------------------------------------------------- 6. 构建 + 测试 + 提交
print("--- 构建")
subprocess.run([os.environ["DSH_NODE_EXECUTABLE"], os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 测试")
r = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
print("   exit:", r.returncode)
if r.returncode != 0:
    print((r.stdout or "")[-800:])
    raise SystemExit("测试失败")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.2.1: 巨型序号不再裁切；渐变高亮支持双色（@1>@3）"],
    cwd=ROOT,
    check=True,
)
subprocess.run(["git", "tag", "-f", "v1.2.1"], cwd=ROOT, check=True)
print("已提交并打 tag v1.2.1")
