# -*- coding: utf-8 -*-
"""按解剖出的参数（16px/1.9/0.5px 字距/#3f3f46/justify + 砖红强调 + 暖色卡片）重写推广文并渲染。"""
import io
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-tool"
PROMO = os.path.join(ROOT, "docs", "promo")

ARTICLE = r"""::: meta
公众号助手 · dsh-wechat-tool
:::

# 排版这件事，本来不该占你半小时

公众号后台只给了字号、加粗、颜色三个按钮，但它接受的样式远不止这些。

限制在编辑器界面上，不在渲染引擎里。把每个元素的样式写死成内联 style，粘过去就完整保留。

::: divider wave
:::

## :no[outline@1:01]: 先把稿子搬进来

左边写、右边看。中间这 677px 就是公众号正文的宽度，看到什么样，粘过去就是什么样。

导入支持 `.md` `.html` `.txt`，也能直接从对话里把某条 AI 回复拉进来——每回复底部那个纸笔图标就是干这个的。

::: card
**一行代码的距离**

侧边栏点「公众号助手」→ 写或粘 → 点「复制到公众号」→ 后台 `Ctrl+V`。
:::

## :no[outline@1:02]: 让它有点样子

五套整篇模板：炫酷、可爱、商务、科技、简洁。不是换色，标题层级、引用块、列表、分割线都重新设计过。

选一套，示例正文连同版式一起载入。之后继续写，版式不会跑。

::: tip
模板即外观。打字不会把配色打回原样，这是很多工具做不到的。
:::

## :no[outline@1:03]: 细节靠元素库

六组 42 个元素，覆盖排版时 90% 的需要：

- **文本**：章节标题、引用、金句、卡片、提示框
- **行内**：加粗、斜体、高亮、下划线、颜色、字号
- **序号**：圆形、方形、描边，配 6 色可取
- **结构**：卡片、列表、步骤、对照表
- **媒体**：图片、图注、二维码位

选中文字再点元素，会自动包住选中内容——手写 HTML 做不到这么顺手。

## :no[outline@1:04]: 装饰和分割线

分割线 6 种：星、波浪、圆点、菱形、叶、花。图标 12 个。

更能打的是**自定义 SVG**：上传后自动去脚本、套尺寸；选「分割线」模式还会**居中并两侧补横线**。

::: note
`{main}` `{line}` 两个占位符会替换成当前主题色，所以换主题时装饰跟着变。
:::

## :no[outline@1:05]: 多文稿与排期

顶部能同时管多篇稿子，默认叫「文稿 1」「文稿 2」，双击改名。

日历图标打开月视图，把文稿**拖到日期格子**上就是排期。同一天可以放多篇，双击取消。

导入时如果有多篇，会先问你要放进哪一篇。

## :no[outline@1:06]: 让它学着像你

导入 1–5 篇你写过的文章，工具会统计句长、段长、人称、惯用词、标点密度、开头结尾习惯，抽 3 段原文当参照。

然后生成一条**改写指令**，复制到对话里，让 AI 按你的语气改。

::: warn
插件自己不调模型：没有 API key，也不产生 token 账单。改写交给对话里的 Agent。
:::

::: divider star
:::

## 两道保险

**去 AI 味**：10 条确定性规则，能定位到具体句子，标注「仅供参考」。

**体积体检**：底栏常驻显示 `439 KB / 10 MB · 4%`，60% 变黄、80% 变红；复制前超 80% 会拦一次。

为什么要管体积？装饰 SVG 堆太多，公众号保存会失败。单块超 32 KB 时工具会当场告诉你「这块约 218 KB，全文用 48 块就到上限」。

## 三步上手

1. 侧边栏点「公众号助手」
2. 左边写或粘 Markdown
3. 右上角「复制到公众号」，去后台 `Ctrl+V`

::: tip
预览宽度 677px，和公众号正文同宽。看到就是粘到。
:::

::: divider dots
:::

## 它不做什么

- 不直发草稿箱：那需要 AppSecret 与 IP 白名单，属于另一个技能的职责
- 不上传图片：图片仍要先进公众号素材库，工具会提示
- 不替你写：AI 腔只标出来，改不改你决定

::: card
**装一下**

DeepSeek Harness → 插件 → 添加插件 → 安装第三方插件 → 输入 `dsh-wechat-tool`。

源码：github.com/oWo1025/dsh-wechat-tool
:::

写得快的人，不该被排版拖慢。
"""

md_path = os.path.join(PROMO, "article.md")
open(md_path, "w", encoding="utf-8", newline="\n").write(ARTICLE)
print("article.md 重写:", len(ARTICLE), "字符")

# 渲染脚本：套用原文的参数
render = r'''const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')

const root = process.argv[2]
const ctx = vm.createContext({ window: {}, console, Date, Math, JSON })
for (const name of ['themes.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js']) {
  vm.runInContext(fs.readFileSync(path.join(root, 'vendor', name), 'utf8'), ctx, { filename: name })
}
const W = ctx.window
for (const key of ['WeThemes', 'WeMarkdown', 'WeDecorations', 'WeRender', 'WeChecker']) ctx[key] = W[key]

const md = fs.readFileSync(path.join(root, 'docs', 'promo', 'article.md'), 'utf8')
const theme = W.WeThemes.get('sand')

// 按解剖出来的参数覆盖：16px / 行高 1.9 / 字距 0.5 / #3f3f46 / 两端对齐
const pageExtra = 'font-size:16px;line-height:1.9;letter-spacing:.5px;color:#3f3f46;text-align:justify'
const pExtra = 'font-size:16px;line-height:1.9;letter-spacing:.5px;color:#3f3f46;margin:0 0 18px;text-align:justify'
for (const key of ['page', 'p', 'li']) {
  if (typeof theme[key] === 'string') theme[key] = theme[key].replace(/\s*$/, ';') + pageExtra
}
if (typeof theme.p === 'string') theme.p = theme.p.replace(/\s*$/, ';') + pExtra

// 原文的六色：砖红强调 / 近黑 / 灰 / 沙 / 两个暖色
theme.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']

const out = W.WeRender.render(md.trim() + '\n', theme)
const html = typeof out === 'string' ? out : out.html
fs.writeFileSync(path.join(root, 'docs', 'promo', 'body.html'), html, 'utf8')
const m = W.WeChecker.measure(html)
console.log(JSON.stringify({ chars: html.length, bytes: m.bytes, svg: m.svg }))
'''
open(os.path.join(PROMO, "_render.cjs"), "w", encoding="utf-8", newline="\n").write(render)

node = os.environ["DSH_NODE_EXECUTABLE"]
r = subprocess.run([node, os.path.join(PROMO, "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", (r.stdout or r.stderr).strip()[:200])
