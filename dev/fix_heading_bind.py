# -*- coding: utf-8 -*-
"""1.5.1：修客户端 vendor 沙箱缺 WeHeading 绑定（标题装饰在真实插件里完全没生效）。"""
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
    n = s.count(old)
    assert n == 1, f"{label}: {n}"
    s = s.replace(old, new)
    print("ok", label)


# 1. 绑定变量
sub(
    "      const WeTemplates = window.WeTemplates",
    "      const WeTemplates = window.WeTemplates\n"
    "      const WeHeading = window.WeHeading",
    "bind",
)

# 2. 暴露到 vendor
sub(
    "        templates: WeTemplates,",
    "        templates: WeTemplates,\n        heading: WeHeading,",
    "expose",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))

# 3. 版本
s2 = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.5.0'", "const VERSION = '1.5.1'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s2)

pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.5.1"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

# 4. CHANGELOG
lines = [
    "## 1.5.1 — 修标题装饰在客户端不生效",
    "",
    "- **根因**：客户端把 vendor 模块包进一个沙箱 IIFE，逐个显式绑定 `WeThemes` / `WeMarkdown` /",
    "  `WeRender`… 但 1.4.0 新增的 `WeHeading` **没有绑定**。于是浏览器里 `typeof WeHeading`",
    "  恒为 undefined，`render.js` 的标题分支永远走 fallback——预览、缩略图、面板导出全是经典样式，",
    "  只有 Node 测试（手动加了全局别名）是通的，属于测试掩盖的集成缺陷。",
    "- 现在补上 `const WeHeading = window.WeHeading` 与 `vendor.heading` 暴露。",
    "- 同时修一个相关问题：面板构建配方时依赖 `vendor.heading.recipes`，缺绑定时会静默回落到",
    "  `classic`，所以「右侧装饰」怎么调都没反应。",
    "",
    "",
]
ch = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

# 5. 构建 + 检查绑定
print("--- 构建")
subprocess.run([os.environ["DSH_NODE_EXECUTABLE"], os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
client = open(os.path.join(ROOT, "client.js"), encoding="utf-8").read()
checks = {
    "const WeHeading = window.WeHeading": client.count("const WeHeading = window.WeHeading"),
    "heading: WeHeading": client.count("heading: WeHeading"),
}
print("client 绑定检查:", checks)

# 6. 测试
print("--- 测试")
r = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
print("   exit:", r.returncode)
if r.returncode != 0:
    print((r.stdout or "")[-800:])
    raise SystemExit("测试失败")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.5.1: 修客户端 vendor 缺 WeHeading 绑定（标题装饰在真实插件里完全没生效）"],
    cwd=ROOT,
    check=True,
)
subprocess.run(["git", "tag", "-f", "v1.5.1"], cwd=ROOT, check=True)
print("已提交并打 tag v1.5.1")
