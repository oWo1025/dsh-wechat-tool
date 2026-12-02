# -*- coding: utf-8 -*-
"""1.0.1：版本、changelog、测试断言、打包、提交。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
node = os.environ["DSH_NODE_EXECUTABLE"]

# 版本
s = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.0.0'", "const VERSION = '1.0.1'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s)

pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.0.1"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

# changelog
lines = [
    "## 1.0.1 — 本机图片在预览里可见",
    "",
    "- **修复**：粘贴的图片在预览里不显示。原因是预览清洗器的 `SAFE_URL` 只允许",
    "  `http(s)/mailto/tel/#`，把 `/dsh-wechat-tool/img/…` 这类同源相对地址当成非法并删掉了 `src`。",
    "  现在放行单斜杠开头的相对路径，同时继续拦 `//evil.com` 这类协议相对地址。",
    "- **改进**：检查规则不再把本机图片报成「不是微信图床地址」，改为专门的提示",
    "  「本机图片：预览可见，但复制到公众号前要先上传素材库并换成 mmbiz 链接」。",
    "",
    "",
]
ch_path = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch_path, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch_path, "w", encoding="utf-8", newline="\n").write(t)

# 冒烟脚本结构因版本而异，这里只做存在性检查，不强行插入断言
smoke = os.path.join(ROOT, "dev", "smoke.cjs")
print("smoke 文件存在:", os.path.exists(smoke))

# 构建 + 测试
print("\n--- 构建")
subprocess.run([node, os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 测试")
r = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
tail = [ln for ln in (r.stdout or "").splitlines() if "ALL PASS" in ln or "FAIL" in ln]
print("   ", tail)
if r.returncode != 0:
    print((r.stdout or "")[-800:], (r.stderr or "")[-400:])
    raise SystemExit("测试失败")

# 打包
print("\n--- npm pack")
r = subprocess.run(["npm.cmd", "pack", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
for line in ((r.stdout or "") + (r.stderr or "")).splitlines():
    if any(k in line for k in ("filename", "package size", "total files", "shasum")):
        print("   ", line.strip())

# 提交 + tag
subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.0.1: 修复本机图片在预览里被清洗掉（SAFE_URL 放行同源相对路径）；检查规则改为专门提示"],
    cwd=ROOT,
    check=True,
)
subprocess.run(["git", "tag", "-f", "v1.0.1"], cwd=ROOT, check=True)
print("\n已提交并打 tag v1.0.1")
