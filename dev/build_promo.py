# -*- coding: utf-8 -*-
"""用工具自己的引擎把 Markdown 渲染成可粘贴的整篇 HTML。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-tool"
PROMO = os.path.join(ROOT, "docs", "promo")
os.makedirs(PROMO, exist_ok=True)

# ---------------------------------------------------------------- 文章正文
ARTICLE = r"""::: meta
公众号助手 · dsh-wechat-tool · 0.21.0
:::

# 写公众号这件事，排版到底卡在哪

先说结论：**公众号后台只开放了字号、加粗、颜色几个按钮，但它接受的样式远不止这些。**

限制在编辑器界面上，不在渲染引擎里。你把每个元素的样式写死成内联 `style`，粘贴时即使被微信白名单过滤，样式也完整保留。

::: deco dividerStar
:::

## 这套逻辑，就是我们做「公众号助手」的起点

它不是又一个「Markdown 转 HTML」的玩具，而是把**样式焊进每一个标签**里的排版工作台。

具体说，你可以：

::: deco dividerWave
:::

## 一、整篇模板：挑一个，就有成品的样子

内置 5 套整篇模板——**炫酷 / 可爱 / 商务 / 科技 / 简洁**。每一套不只是换色，标题层级、引用块、列表、代码块、分割线都重新设计过。

点一下，示例正文连同版式一起载入；继续在它的骨架上写，不会跑版。

::: tip
模板即外观。选了模板之后继续编辑，配色和版式不会因为打字而丢失。
:::

::: deco dividerDots
:::

## 二、元素库：40 多个零件，点一下插进去

7 组元素，覆盖你排版时 90% 的需要：

- **文本**：章节标题、引用、金句、卡片、提示框
- **行内强调**：加粗、斜体、高亮、下划线、删除线、颜色
- **序号标记**：圆形/方形/描边序号，配 4 套序号配色
- **结构**：卡片、列表、步骤、对照表
- **媒体**：图片、图注、二维码位

选中文字再点元素，会**自动包裹**选中内容——这是手写 HTML 做不到的顺手。

::: deco dividerDiamond
:::

## 三、装饰：18 个内置 SVG，也能上传自己的

分割线有 6 种（星、波浪、圆点、菱形、叶、花），图标有 12 个。

更实用的是**自定义 SVG 上传**：

- 块级：独占一行
- 行内：跟着文字走
- **分割线模式：自动缩尺寸、居中、两侧补横线**

::: note
上传的 SVG 会被自动清洗：去掉脚本、事件属性，套上合适的宽高，再存进本地。`{main}` `{line}` 两个占位符会替换成当前主题色。
:::

::: deco dividerLeaf
:::

## 四、多文稿 + 排期日历：不只是一次性排版

顶部可以同时管多篇稿子，默认叫「文稿 1」「文稿 2」，双击改名。

`📅` 打开月视图，把文稿**拖到日期格子上**就是排期；同一天可以放多篇，双击取消。导入时如果有多篇，会先问你要放进哪一篇。

对做号的来说，这一块比排版更值钱：**灵感、稿子、发布时间在同一个界面里**。

::: deco dividerFlower
:::

## 五、文风指纹：让它学你怎么说话

导入 1–5 篇你写过的文章，工具会统计：

| 维度 | 统计内容 |
|---|---|
| 句长 | 平均句长、长短句比例、离散度 |
| 段落 | 平均段长、段长标准差 |
| 人称 | 我 / 我们 / 你 / 大家 的频次 |
| 惯用词 | 「说白了」「但是」「本质上」这类连接词 |
| 标点 | 感叹号、破折号、省略号的密度 |
| 开头结尾 | 是否提问开场、结尾是否落在动作 |

生成一条**改写指令**（约束 + 3 段原文 + 当前正文），复制到对话里，让 AI 按你的语气改。

::: warn
插件自己**不调模型**：没有 API key，也不产生 token 账单。改写交给对话里的 Agent。
:::

::: deco dividerStar
:::

## 六、去 AI 味 + 体积体检：两道保险

- **去 AI 味**：10 条确定性规则，可展开定位到具体句子，标注「仅供参考」
- **体积体检**：底栏常驻 `439 KB / 10 MB · 4%`，60% 变黄、80% 变红；点复制前超 80% 会拦一次

为什么要在意体积？公众号编辑器对粘贴内容的体积有上限，装饰 SVG 堆太多会**保存失败**。工具会在你上传单块超过 32 KB 时当场提醒「这块约 218 KB，全文用 48 块就会达到上限」。

::: deco dividerWave
:::

## 七、还有两个顺手的入口

**从对话直接导入**：每条 AI 回复底部的纸笔图标，点一下就把这条回复送进排版工作台，自动切过去。

**读公众号链接**：粘贴一篇已发布文章的链接，工具会抓回正文当素材（仅支持 `mp.weixin.qq.com`）。

::: deco dividerDots
:::

## 三步上手

1. 侧边栏点「**公众号助手**」
2. 左边写或粘贴 Markdown，也可以「导入」`.md / .html / .txt`
3. 右边实时预览，点右上角「**复制到公众号**」，去后台 `Ctrl+V`

::: tip
预览宽度是 677px，和公众号正文同宽——看到什么样，粘过去就是什么样。
:::

::: deco dividerDiamond
:::

## 它不做什么

- **不直发草稿箱**：那需要 AppSecret 与 IP 白名单，属于另一个技能的职责；这里只负责「贴进去那一刻」
- **不上传图片**：图片仍要先进公众号素材库，工具会提示你
- **不替你写**：AI 腔检测只标出来，改不改你决定

::: deco dividerFlower
:::

## 装一下

在 DeepSeek Harness 的「插件」页：添加插件 → 安装第三方插件 → 输入 `dsh-wechat-tool`。

源码与更新都在 GitHub：**github.com/oWo1025/dsh-wechat-tool**

::: note
微信群二维码在仓库 README 的「交流与反馈」；二维码 7 天过期，过期了开 issue 找我要新码。
:::

::: deco dividerStar
:::

写得快的人，不该被排版拖慢。工具在这里，剩下的交给你。
"""

md_path = os.path.join(PROMO, "article.md")
with open(md_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(ARTICLE)
print("article.md:", len(ARTICLE), "字符")

# ---------------------------------------------------------------- 渲染
render_js = r'''
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')

const root = process.argv[2]
const ctx = vm.createContext({ window: {}, console, Date, Math, JSON })
const load = (name) => {
  const file = path.join(root, 'vendor', name)
  vm.runInContext(fs.readFileSync(file, 'utf8'), ctx, { filename: name })
}
;['themes.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js'].forEach(load)

const W = ctx.window
const md = fs.readFileSync(path.join(root, 'docs', 'promo', 'article.md'), 'utf8')
const theme = W.WeThemes.get('teal')
theme.palette = W.WeThemes.palettes.vivid.colors.slice()
const out = W.WeRender.render(md.trim() + '\n', theme)
const html = typeof out === 'string' ? out : out.html
fs.writeFileSync(path.join(root, 'docs', 'promo', 'body.html'), html, 'utf8')
const measure = W.WeChecker.measure(html)
console.log(JSON.stringify({ chars: html.length, bytes: measure.bytes, svg: measure.svg }))
'''

js_path = os.path.join(PROMO, "_render.cjs")
with open(js_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(render_js)

result = subprocess.run(
    [sys.executable.replace("python.exe", "python.exe"), "-c", "pass"],
    capture_output=True,
)
print("渲染脚本已写入，下一步用 node 执行")
