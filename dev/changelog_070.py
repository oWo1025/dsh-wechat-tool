# -*- coding: utf-8 -*-
"""补写 0.6.0 与 0.7.0 的 CHANGELOG。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\CHANGELOG.md"
s = open(P, encoding="utf-8").read()
head = "# Changelog\n\n"
assert s.startswith(head)

entry = """## 0.7.0 — 文风指纹 + 审计修复

### 新增：文风指纹

- 顶部「文风」按钮 → 导入 1–5 篇自己写过的 `.md/.txt` → 学成一份档案（最多 12 份）。
- **只做可解释的统计**：句子/段落切分、平均句长、段长标准差、长短句比例、人称分布、
  惯用连接词（「说白了」「但是」「所以」这类）、标点密度、开头与结尾习惯，并抽 3 段原文当 few-shot。
- 「生成改写指令」把 `约束 + 3 段样本 + 当前文稿` 拼成 prompt **复制到剪贴板**，
  粘进对话让 Agent 按这个语气改写。插件自己**不调模型**。
- 分析内核独立在 `src/style.js`，由构建脚本注入；`dev/smoke.cjs` 里有 7 条针对它的断言。

### 审计修复

- **预览清洗**：渲染后去掉 `<script>` / `<iframe>` / `<foreignObject>` / `on*` 事件属性 /
  `javascript:` 链接，再交给 `dangerouslySetInnerHTML`。
- **备份含文风档案**：导出/导入 JSON 现在包含自定义装饰与文风档案。

## 0.6.0 — 导入三选弹窗 / tooltip 对齐 / AI 腔定位

- 导入弹窗由 `window.confirm` 换成自绘对话框：**替换原文 / 追加文本 / 取消** + `×`；
  「取消」不改内容只切到工作台，`×` 或点空白留在对话。
- **tooltip 对齐宿主**：自建组件，出现在图标下方、12px、200ms 延迟。
  （宿主按钮用 `primitives` 的 `Tooltip`，`dsh-context` 用的是原生 `title`，两套并存。）
- **「N 处 AI 腔」可展开**：列出每条特征、命中原文与改法，点「定位」直接选中并滚动到正文对应位置。

"""
s = head + entry + s[len(head):]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("changelog updated")
