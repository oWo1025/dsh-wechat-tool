# -*- coding: utf-8 -*-
"""0.21.0：A 组修复收尾（版本、changelog、CI 加存储测试、提交）。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.20.1'", "const VERSION = '0.21.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.21.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

# CI：补上存储层测试
ci = ROOT + r"\.github\workflows\ci.yml"
c = open(ci, encoding="utf-8").read()
if "test_storage.cjs" not in c:
    c = c.rstrip() + "\n\n      - name: 存储层断言（分片/迁移/配额）\n        run: node dev/test_storage.cjs\n"
    open(ci, "w", encoding="utf-8", newline="\n").write(c)
    print("ok ci")

ch = ROOT + r"\CHANGELOG.md"
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = "\n".join(
    [
        "## 0.21.0 — A 组数据安全修复",
        "",
        "按对抗性审查的「会丢数据」清单逐条修。全部改动集中在存储层，带新增的存储单测（12 条断言）。",
        "",
        "### 1. 关窗不再丢最后一段输入",
        "",
        "- 落盘从「纯防抖」改成「防抖 + 最长等 2 秒」：连续打字不给空档时，也会每 2 秒落一次盘。",
        "- `beforeunload` / `pagehide` / `visibilitychange(hidden)` 会立刻 flush，并用 `keepalive` 让请求活过卸载。",
        "",
        "### 2. 撤销栈按文稿隔离",
        "",
        "- 切换 / 新建 / 删除文稿、导入备份后清空 `past/future`，不会再出现「在 B 篇按 Ctrl+Z 把 A 篇内容写进来」。",
        "- 修掉 600ms 合并的丢快照 bug：原来每次把最后一条覆盖成当前值，结果一串输入只能回退一个字符；",
        "  现在只保留这一串输入**开始之前**的状态。",
        "- 撤销栈按字符预算裁剪（200 万字/120 步），长文不再无限吃内存。",
        "- 撤销/重做按钮的可用性现在会随历史栈刷新（原来 `disabled` 是滞后的）。",
        "",
        "### 3. 草稿改为按篇分片存储",
        "",
        "- 旧：单键 `drafts.v1` 存全部草稿，改一个字就重写整包（40 篇 × 40 万字 ≈ 31MB，必超配额）。",
        "- 新：`drafts.v2.index`（名称/时间/排期）+ 每篇一个 `draft.v2.<id>` 正文键，**只写改动过的那一篇**。",
        "- 自动迁移 v1 数据，且**保留 v1 原键**当免费备份。",
        "- 单测覆盖：分片写入、增量写（改一篇只写 2 次）、删除清理、v1 迁移、配额失败返回 false。",
        "",
        "### 4. 跨窗口同步",
        "",
        "- 监听 `storage` 事件：另一个窗口改了草稿会合并进来，不再被本窗口整块覆盖。",
        "",
        "### 5. 文风档案上限统一",
        "",
        "- 载入、写入、恢复统一为 12 条（原来存 20 条、恢复只留 12 条，静默丢 8 条）。",
        "",
        "### 仍未修（下一版）",
        "",
        "- `/state` 条件写（rev / If-Match）：跨窗口的宿主状态仍是 last-writer-wins。",
        "- 英文界面残留、键盘可达性、深色 token 名、弹窗宽度自适应等 B/C 组问题。",
        "",
        "",
    ]
)
t = head + entry + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.21.0: A 组数据安全修复（flush、撤销栈隔离、草稿分片、跨窗口同步、档案上限统一）+ 存储单测"],
    cwd=ROOT,
    check=True,
)
print("0.21.0 committed")
