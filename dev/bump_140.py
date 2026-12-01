# -*- coding: utf-8 -*-
"""0.14.0：版本与 changelog。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.13.0'", "const VERSION = '0.14.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.14.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
lines = [
    "## 0.14.0 — 弹窗互斥 / 自定义下拉 / 主按钮配色",
    "",
    "- **顶部浮层互斥**：文风、更多、问号、AI 腔明细共用一个 `pop` 状态，开新的自动收起旧的；",
    "  Esc 先关当前浮层，再按一次才退出面板。",
    "- **三个下拉改自绘**：模板 / 字号 / 序号配色不再用原生 `<select>`（系统控件观感），",
    "  换成 `Select` 组件：27px 高、10px 圆角、悬停浅底、展开带柔和阴影、选中项高亮描边，",
    "  点击外部或再次点击自动收起。",
    "- **修复「复制到公众号」按钮看不清**：`0.13.0` 把主按钮背景换成了 `button-primary-fill`，",
    "  而通用的 `.wt-btn:hover` 优先级更高，悬停时把背景刷成了浅灰、文字仍是白色。",
    "  现在主按钮改用品牌蓝 `brand-primary-new-color`，并用 `.wt-btn.wt-btn-primary:hover`",
    "  强制保持白字；禁用态单独给灰底灰字。",
    "",
    "",
]
t = head + "\n".join(lines) + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)
print("0.14.0 ok")
