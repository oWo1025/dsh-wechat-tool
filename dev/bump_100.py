# -*- coding: utf-8 -*-
"""0.10.0：版本号与 changelog。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.9.0'", "const VERSION = '0.10.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.10.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
s = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = """## 0.10.0 — 审计整改

按上一轮列出的风险与优化点逐条处理。

### 安全

- **路由鉴权**：`isTrusted()` 拒绝跨站 `Origin/Referer`（对不上 `Host` 一律 403），
  写操作（POST）必须带 `x-wt-client: wechat-typeset` 自定义头——跨站表单发不出自定义头。
  5 个客户端 POST（含 `/hello`、`/state`、`/fetch`）全部补上了这个头。
- 新增 5 条守卫断言：无 Origin 的 GET 放行、跨站 GET 拦截、同源 GET 放行、
  带头的 POST 放行、无头的 POST 拦截。

### 数据一致性

- **写盘不再互相覆盖**：面板收到「来自对话」的稿子后 2 秒内不回写，避免把按钮刚写入的内容覆盖掉。

### 体验

- **读剪贴板先问**：文稿已有内容时，弹「确定替换 / 取消追加」。
- **删除自定义装饰要确认**，不再一点就没。
- **元素栏分组状态跨会话记忆**（localStorage），关掉再开还是你上次展开的那几组。
- **三个滚动区样式统一**（编辑器 / 预览 / 档案弹层），窄滚动条 + 同色滑块。

### 性能

- **消息按钮改为切片订阅**：selector 只返回节点数指纹，快照存进 `ref`，点击时才取正文——
  流式输出期间不再跟着每一帧重渲染。
- **查找加快路径**：先扫 `nodes.valuesCache[*].data.finalNode.messageId`，命中即返回，
  不再每次都深度遍历整棵状态树。

"""
assert s.startswith(head)
s = head + entry + s[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(s)
print("0.10.0 ok")
