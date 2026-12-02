# -*- coding: utf-8 -*-
"""0.24.0 收尾：版本、changelog、CI 加测试、README、提交。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

s = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.23.1'", "const VERSION = '0.24.0'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.24.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

# CI 加动效测试
ci = ROOT + r"\.github\workflows\ci.yml"
c = open(ci, encoding="utf-8").read()
if "test_motion.cjs" not in c:
    c = c.rstrip() + "\n\n      - name: 动效归一化断言\n        run: node dev/test_motion.cjs\n"
    open(ci, "w", encoding="utf-8", newline="\n").write(c)
    print("ok ci")

lines = [
    "## 0.24.0 — 动态 SVG（第一期）",
    "",
    "参考 `DYNAMIC_SVG_PLAN.md`（作者原有线上工具的实测记录）落地。核心结论来自那份记录：",
    "微信**支持** SMIL 动画，但「复制到公众号」这条富文本通道**必然丢动画**，且会剥掉 defs/滤镜/渐变。",
    "",
    "- **白名单放行 SMIL**：`animate` / `animateTransform` / `animateMotion` / `set` 及其属性；",
    "  同时加安全边界——动画元素若把 `href` / `xlink:href` 当 `attributeName` 直接移除（旧的 XSS 手法）。",
    "- **归一化管线**：去 script/foreignObject/style/defs/filter/mask、内联 class 样式、",
    "  `var(--x, fallback)` 取回退值、`url(#grad)` 按中间色标降级为纯色（否则图形会整块消失）。",
    "- **三档模式**：`static` 剥动画 / `auto` 统一 `begin=\"0s\"` 保留源循环 / `auto+loop` 补 `repeatCount=\"indefinite\"`（默认推荐）。",
    "- **独立动效通道**：顶部「动效」→ 导入 SVG → 选模式 → 「插入正文」（`::: motion <id>`）或",
    "  「复制动效代码」（输出两层 `<section>` 包裹的代码 + F12 粘贴步骤）。**不混进主复制按钮**。",
    "- 预览里能直接看到动画（浏览器原生 SMIL），但复制到公众号时会被微信清洗——所以必须走动效通道。",
    "- 新增 `dev/test_motion.cjs`（15 条断言：渐变降级/类样式内联/去脚本/三档模式/包裹结构），CI 已接入。",
    "",
    "",
]
ch = ROOT + r"\CHANGELOG.md"
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

rp = ROOT + r"\README.md"
r = open(rp, encoding="utf-8").read()
marker = "| 大号排版元素 | **巨型序号** `::: num 01`（92px 斜体）+ **渐变高亮** `:grad[@4:文字]:` |"
if "动态 SVG" not in r:
    r = r.replace(
        marker,
        marker + "\n| 动态 SVG | 导入带 SMIL 的 SVG → 三档模式（静态 / 播放一遍 / 循环）→ 独立动效通道（F12 粘贴） |",
    )
open(rp, "w", encoding="utf-8", newline="\n").write(r)
print("版本/CHANGELOG/README 已更新")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.24.0: 动态 SVG 第一期（SMIL 白名单+安全边界、归一化管线、三档模式、独立动效通道、15 项单测）"],
    cwd=ROOT,
    check=True,
)
print("committed")
