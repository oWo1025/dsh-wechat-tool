# -*- coding: utf-8 -*-
"""1.3.0 准备：接 DOM 测试进 CI、章节头参数与说明写入 README、版本与 CHANGELOG（先不打 tag）。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
node = os.environ["DSH_NODE_EXECUTABLE"]

# ---------------------------------------------------------------- 1. package.json
pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.3.0"
pkg["scripts"]["test"] = (
    "node dev/smoke.cjs && node dev/test_dom.cjs && node dev/test_palette.cjs "
    "&& node dev/test_storage.cjs && node dev/test_turn_aggregate.cjs && node dev/test_motion.cjs"
)
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("package.json: 1.3.0，test 加入 test_dom")

# ---------------------------------------------------------------- 2. CI：装依赖 + 跑 DOM 测试
ci = os.path.join(ROOT, ".github", "workflows", "ci.yml")
c = open(ci, encoding="utf-8").read()
if "npm ci" not in c:
    c = c.replace(
        "      - name: 构建 client.js",
        "      - name: 安装开发依赖（DOM 测试用 jsdom）\n        run: npm ci\n\n      - name: 构建 client.js",
        1,
    )
    if "npm ci" not in c:
        # 锚点不匹配时，插在第一个 run 步骤前
        c = c.replace("      - run: node dev/build.mjs", "      - run: npm ci\n      - run: node dev/build.mjs", 1)
if "test_dom" not in c:
    c = c.replace(
        "      - name: 动效归一化断言\n        run: node dev/test_motion.cjs",
        "      - name: 动效归一化断言\n        run: node dev/test_motion.cjs\n\n      - name: DOM 清洗器断言（jsdom）\n        run: node dev/test_dom.cjs",
        1,
    )
open(ci, "w", encoding="utf-8", newline="\n").write(c)
print("ci.yml 已加入 npm ci 与 test_dom")

# ---------------------------------------------------------------- 3. index.js 版本
s = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.2.2'", "const VERSION = '1.3.0'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s)

# ---------------------------------------------------------------- 4. README：章节头参数 + 说明页
rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()
if "重叠像素" not in r:
    anchor = "| 大号排版元素 |"
    if anchor in r:
        r = r.replace(
            anchor,
            "| 章节头参数 | `::: chapter 02 \\| PART 02 \\| 标题 \\| 34` 第 4 段＝标题压进数字的像素（0–80，默认 20） |\n" + anchor,
            1,
        )
if "功能说明页" not in r:
    r = r.rstrip() + (
        "\n\n## 功能说明页\n\n"
        "面板右上「使用说明」→ 浮层底部「**完整功能说明**」打开整页说明：\n\n"
        "- 按「三步开始 / 基础语法 / 行内美化 / 序号 / 章节头 / 装饰 / 结构块 / 动效 / 图片 / 写作辅助」分组\n"
        "- 每条给出语法片段，点「复制」直接进剪贴板\n"
        "- 顶部搜索框可按名称、语法、说明检索\n\n"
    )
open(rd, "w", encoding="utf-8", newline="\n").write(r)
print("README 已补章节头参数与说明页")

# ---------------------------------------------------------------- 5. CHANGELOG
lines = [
    "## 1.3.0 — 章节头不再裁切、可调重叠；整页功能说明；DOM 测试",
    "",
    "### 修复",
    "",
    "- **章节头数字底部被裁、还多一截空白**：上一版只修了裸用的 `::: num`，`::: chapter` 仍在用",
    "  `height:70px` + `overflow:hidden`。现在两者都不再裁切数字，重叠完全由标题的负上边距实现。",
    "",
    "### 新增",
    "",
    "- **章节头重叠像素可配置**：`::: chapter 02 | PART 02 | 标题 | 34`，第 4 段是标题压进数字的像素数",
    "  （0–80，默认 20）。填 0 就是完全不重叠，数字和标题各自成行。",
    "- **整页功能说明**：「使用说明」浮层底部 →「完整功能说明」，覆盖三步开始、基础语法、行内美化（含",
    "  单色/双色渐变）、序号、章节头参数、装饰与自定义 SVG、结构块、动效、图片、写作辅助共 10 组；",
    "  每条带可复制的语法片段，顶部支持搜索。",
    "",
    "### 测试",
    "",
    "- 新增 `dev/test_dom.cjs`：用 jsdom 在 Node 里跑真 DOMParser，11 条断言覆盖清洗器——",
    "  本机图片相对路径保留、`//evil.com` 被剥、`javascript:` 被剥、`on*` 事件被剥、`<script>` 删除、",
    "  SMIL 的 `animate`/`animateTransform` 保留、`set` 改 href 被移除、`style` 保留、未知标签删除。",
    "  这类问题以前只能人工发现（本机图片不显示就是漏网的那次）。",
    "- CI 增加 `npm ci` 与 `test_dom` 步骤；`npm test` 一条命令跑全部 6 个套件。",
    "",
    "",
]
ch = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

# ---------------------------------------------------------------- 6. 构建 + 全量测试
print("--- 构建")
subprocess.run([node, os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 全量测试")
r2 = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
outs = (r2.stdout or "").splitlines()
print("   exit:", r2.returncode)
for ln in outs:
    if "FAIL" in ln or "ALL PASS" in ln:
        print("   ", ln.strip()[:120])
if r2.returncode != 0:
    raise SystemExit("测试失败")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.3.0: 章节头不裁切 + 重叠像素可配置 + 整页功能说明 + jsdom DOM 测试接入 CI"],
    cwd=ROOT,
    check=True,
)
print("已提交（未打 tag，等确认后再发布）")
