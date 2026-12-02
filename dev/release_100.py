# -*- coding: utf-8 -*-
"""发布 1.0.0：版本、changelog、构建、打包、提交、打 tag。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

# 1) 版本
s = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read()
s = s.replace("const VERSION = '0.29.0'", "const VERSION = '1.0.0'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s)

pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.0.0"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

shots_path = os.path.join(ROOT, "screenshots.json")
shots = json.load(open(shots_path, encoding="utf-8"))
shots["version"] = "1.0.0"
with open(shots_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(shots, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("版本 -> 1.0.0（index.js / package.json / screenshots.json）")

# 2) CHANGELOG
lines = [
    "## 1.0.0 — 首个正式版",
    "",
    "从 0.1.0 起累计 20 多个版本，这一版把版本号规范到 1.x：`^1.0.0` 能覆盖后续所有",
    "Minor 更新，插件页的「更新」按钮从此可以直接升级。",
    "",
    "### 这一版新增",
    "",
    "- **本机图片托管**：编辑器里 Ctrl+V 粘贴截图 → 宿主存到 `%DSH_HOME%\\wechat-typeset\\images\\`，",
    "  正文插入 `/dsh-wechat-tool/img/<hash>.<ext>`，预览直接可见；按内容 sha256 去重、",
    "  限制 3 MB、校验 magic bytes。复制到公众号前仍会提示需要上传素材库。",
    "",
    "### 1.0.0 包含的主要能力",
    "",
    "- 44 个可插入元素、18 个 SVG 装饰、自定义 SVG 上传（块级 / 行内 / 分割线）",
    "- 5 套整篇模板、字号 14–17px、4 套序号配色 + 自定义配色",
    "- 多文稿管理 + 排期日历、文风指纹、去 AI 味 10 条规则（可定位）、10 MB 体积体检",
    "- 巨型序号 `::: num`、章节头 `::: chapter`、渐变高亮 `:grad[]`",
    "- 动态 SVG（SMIL）：白名单 + 归一化管线 + 三档模式 + 独立动效代码通道",
    "- 导入 Markdown / HTML / TXT、读剪贴板、从对话一键取用 AI 回复",
    "",
    "",
]
ch_path = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch_path, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch_path, "w", encoding="utf-8", newline="\n").write(t)
print("CHANGELOG 已加 1.0.0")

# 3) 构建 + 冒烟
node = os.environ["DSH_NODE_EXECUTABLE"]
print("\n--- 构建")
subprocess.run([node, os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 冒烟")
r = subprocess.run([node, os.path.join(ROOT, "dev", "smoke.cjs")], cwd=ROOT, capture_output=True, text=True)
print((r.stdout or "").strip().splitlines()[-1] if r.stdout else r.stderr)
if r.returncode != 0:
    raise SystemExit("冒烟失败")

# 4) 打包
print("\n--- npm pack")
r = subprocess.run(
    ["npm.cmd", "pack", "--cache", r"E:\dsh\_probe\npmcache"],
    cwd=ROOT,
    capture_output=True,
    text=True,
    shell=False,
)
out = (r.stdout or "") + (r.stderr or "")
for line in out.splitlines():
    if any(k in line for k in ("filename", "package size", "total files", "shasum")):
        print("   ", line.strip())
if r.returncode != 0:
    print(out[-600:])
    raise SystemExit("打包失败")

# 5) 提交 + tag
subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.0.0: 首个正式版（含本机图片托管；版本号规范到 1.x 以便更新按钮生效）"],
    cwd=ROOT,
    check=True,
)
subprocess.run(["git", "tag", "-f", "v1.0.0"], cwd=ROOT, check=True)
print("\n已提交并打 tag v1.0.0")
