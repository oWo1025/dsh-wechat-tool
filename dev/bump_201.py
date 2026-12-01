# -*- coding: utf-8 -*-
"""0.20.1 收尾：版本、changelog、提交、推送。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.20.0'", "const VERSION = '0.20.1'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.20.1"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = "\n".join(
    [
        "## 0.20.1 — 首次打开：空白 + 引导",
        "",
        "- **不再自动灌示例正文**：新用户看到的是空白编辑区 + 三步引导 + 五个整篇模板可选，",
        "  而不是一篇冒充自己草稿的营销文。默认外观仍是可爱风，但只有用户主动选模板才会载入正文。",
        "- **修掉「示例文章复活」**：`prefs.template === ''` 现在被正确理解为「用户明确选了默认外观」，",
        "  不再被当成「从没选过」而在下次打开时重新套模板 + 灌示例。",
        "- **引导不再是死代码**：`onboarded` 初始为 false，首载按「是否存过偏好 / 是否已有内容」决定显示。",
        "- **备份导入加护栏**：先弹确认（说明会覆盖全部文稿与设置），导入前自动写一份本地快照",
        "  （`dsh-wechat-typeset.drafts.v1.bak.<时间戳>`），并校验 `app` 字段；",
        "  自定义装饰逐条 `prepare + validate + 256KB 上限`，最多 40 条——不再把备份当可信数据直接写库。",
        "",
        "",
    ]
)
t = head + entry + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.20.1: 首次打开改空白+引导，修示例文章复活，备份导入加确认/快照/校验"],
    cwd=ROOT,
    check=True,
)
print("0.20.1 committed")
