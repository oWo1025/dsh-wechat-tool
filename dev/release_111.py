# -*- coding: utf-8 -*-
"""发 1.1.1：只有文档与 screenshots.json 变更，验证 CI 自动发布链路。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
node = os.environ["DSH_NODE_EXECUTABLE"]

s = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read()
s = s.replace("const VERSION = '1.1.0'", "const VERSION = '1.1.1'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s)

pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.1.1"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 1.1.1 — 市场展示修正（无功能变更）",
    "",
    "- **修复市场详情页不显示截图**：`screenshots.json` 之前写成对象数组，",
    "  而上游探针只接受字符串路径数组（`[\"assets/a.png\"]` 或 `{\"screenshots\": [...]}`），",
    "  对象形式会被判为非法并跳过。现在改成 8 条路径。",
    "- README 徽章换成动态 npm 版本与下载量，新增「插件市场 · 文档与渲染」徽章；",
    "  标题下方补一行 `npm i dsh-wechat-tool` 安装命令。",
    "- 核对 smoke 断言数为 54（此前文档里一处数字写错，已还原）。",
    "",
    "",
]
ch = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

print("--- 构建")
subprocess.run([node, os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 测试")
r = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
print("   exit:", r.returncode)
if r.returncode != 0:
    print((r.stdout or "")[-800:])
    raise SystemExit("测试失败")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.1.1: 修 screenshots.json 结构（市场截图不显示）；README 动态徽章与安装命令"],
    cwd=ROOT,
    check=True,
)
subprocess.run(["git", "tag", "-f", "v1.1.1"], cwd=ROOT, check=True)
print("已提交并打 tag v1.1.1")
