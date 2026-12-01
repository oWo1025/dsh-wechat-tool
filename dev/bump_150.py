# -*- coding: utf-8 -*-
"""0.15.0：版本、changelog、提交。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.14.0'", "const VERSION = '0.15.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.15.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
lines = [
    "## 0.15.0 — 弹窗全量统一 / 导入合并 / AI 腔加标注",
    "",
    "- **合并导入**：`导入 .md` + `导入 .html` 合成一个「导入」按钮，",
    "  支持 `.md / .markdown / .txt / .html / .htm`，按扩展名自动判断是否需要 HTML→Markdown。",
    "- **原生 `confirm` 全部替换**：新增通用 `ConfirmDialog`（主操作 / 次操作 / 取消 / ×），",
    "  并加 `askConfirm()` 返回 Promise 便于在流程里用。替换点包括：载入整篇模板、删除自定义装饰、",
    "  复制前体积警告、读取公众号链接时的文稿冲突、剪贴板导入冲突、消息无正文的提示。",
    "  顺手删掉 0.5.0 遗留的 `sendDraftToPanel`（已无人调用，里面还留着 3 处原生弹窗）。",
    "  现在全项目**零 `window.confirm` / `window.alert`**。",
    "- **AI 腔明细加标注**：弹层标题下加一行「以下为确定性规则匹配结果，仅供参考，不必全部照改」。",
    "",
    "",
]
t = head + "\n".join(lines) + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.15.0: 弹窗全量统一（ConfirmDialog + askConfirm）、导入合并、AI 腔加仅供参考标注"],
    cwd=ROOT,
    check=True,
)
print("0.15.0 ok")
