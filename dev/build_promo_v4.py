# -*- coding: utf-8 -*-
"""终版推广文：6 个 ::: num 巨型序号 + :grad 渐变高亮 + 配图标记，重新渲染成品页。"""
import io
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-tool"
PROMO = os.path.join(ROOT, "docs", "promo")


def pic(idx, text):
    return "::: note\n**【配图 %d】** %s\n:::\n\n" % (idx, text)


ARTICLE = f"""::: meta
公众号助手 · dsh-wechat-tool
:::

# 排版这件事，本来不该占你半小时

公众号后台只给了字号、加粗、颜色三个按钮，但它接受的样式远不止这些。限制在编辑器界面上，不在渲染引擎里。

把每个元素的样式写死成内联 style，粘过去就完整保留——:grad[这就是这个工具的立足点]:。

::: deco dividerWave
:::

::: num 01 THE PAIN
:::

## 稿子搬进来以后，就不用再搬出去了

左边写、右边看。中间那 677px 就是公众号正文的宽度，看到什么样，粘过去就是什么样。

导入支持 `.md` `.html` `.txt`；也能直接从对话里把某条 AI 回复拉进来——回复底部那个纸笔图标。

{pic(1, '工作台全貌：左元素库 / 中文稿 / 右 677px 预览。建议 1280×800，浅色主题。')}::: num 02 THE LOOK
:::

## 让它有点样子

五套整篇模板：炫酷、可爱、商务、科技、简洁。不是换色——标题层级、引用块、列表、分割线都重新设计过。

选一套，示例正文连同版式一起载入。之后继续写，:grad[版式不会跑]:。

{pic(2, '五套模板缩略图拼图（2 行 3 列），每格截预览区顶部。')}::: card
**模板即外观**

选了模板之后继续编辑，配色和版式不会因为打字而丢失。
:::

::: num 03 THE PARTS
:::

## 细节靠元素库

六组 42 个元素，覆盖排版时 90% 的需要：

- **文本**：章节标题、引用、金句、卡片、提示框
- **行内**：加粗、斜体、高亮、下划线、颜色、字号
- **序号**：圆形、方形、描边，六色可取
- **结构**：巨型序号、卡片、列表、步骤、对照表
- **媒体**：图片、图注、二维码位

选中文字再点元素，会自动包住选中内容——手写 HTML 做不到这么顺手。

::: num 04 THE DECOR
:::

## 装饰与分割线

分割线 6 种：星、波浪、圆点、菱形、叶、花。图标 12 个。

更能打的是自定义 SVG：上传后自动去脚本、套尺寸；选「分割线」模式还会 :grad[居中并两侧补横线]:。

::: note
`{{main}}` `{{line}}` 两个占位符会替换成当前主题色，换主题时装饰跟着变。
:::

::: deco dividerStar
:::

::: num 05 THE FLOW
:::

## 多文稿与排期

顶部能同时管多篇稿子，默认叫「文稿 1」「文稿 2」，双击改名。

日历图标打开月视图，把文稿拖到日期格子上就是排期。同一天可以放多篇，双击取消。

导入时如果有多篇，会先问你要放进哪一篇。

{pic(3, '排期日历月视图，格子里放 3–4 篇文稿，其中一天两篇。')}::: num 06 THE VOICE
:::

## 让它学着像你

导入 1–5 篇你写过的文章，工具会统计句长、段长、人称、惯用词、标点密度、开头结尾习惯，抽 3 段原文当参照。

然后生成一条**改写指令**，复制到对话里，让 AI 按你的语气改。

{pic(4, '文风档案弹层（Markdown 版），或统计表 + 生成按钮组合图。')}::: warn
插件自己不调模型：没有 API key，也不产生 token 账单。改写交给对话里的 Agent。
:::

::: deco dividerDots
:::

## 两道保险

**去 AI 味**：10 条确定性规则，能定位到具体句子，标注「仅供参考」。

**体积体检**：底栏常驻显示 `439 KB / 10 MB · 4%`，60% 变黄、80% 变红；复制前超 80% 会拦一次。

为什么要管体积？装饰 SVG 堆太多，公众号保存会失败。单块超 32 KB 时工具会当场告诉你「这块约 218 KB，全文用 48 块就到上限」。

## 三步上手

1. 侧边栏点「公众号助手」
2. 左边写或粘 Markdown
3. 右上角「复制到公众号」，去后台 `Ctrl+V`

{pic(5, '动图（GIF ≤5MB）：点侧边栏 → 粘贴 → 复制 → 贴进后台。')}::: tip
预览宽度 677px，和公众号正文同宽。看到就是粘到。
:::

## 它不做什么

- 不直发草稿箱：需要 AppSecret 与 IP 白名单，属于另一个技能的职责
- 不上传图片：图片仍要先进公众号素材库，工具会提示
- 不替你写：AI 腔只标出来，改不改你决定

::: card
**装一下**

DeepSeek Harness → 插件 → 添加插件 → 安装第三方插件 → 输入 `dsh-wechat-tool`。

源码：github.com/oWo1025/dsh-wechat-tool
:::

写得快的人，不该被排版拖慢。
"""

open(os.path.join(PROMO, "article.md"), "w", encoding="utf-8", newline="\n").write(ARTICLE)

node = os.environ["DSH_NODE_EXECUTABLE"]
r = subprocess.run([node, os.path.join(PROMO, "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", (r.stdout or r.stderr).strip()[:160])

body = open(os.path.join(PROMO, "body.html"), encoding="utf-8").read()
CHECK = {
    "92px 序号": body.count("font-size:92px"),
    "斜体数字": body.count("font-style:italic"),
    "渐变高亮": body.count("linear-gradient(100deg"),
    "SVG 装饰": body.count("<svg"),
    "配图标记": body.count("【配图"),
}
print("自检:", CHECK)

# 复用已有页面模板（v3 生成的 promo.html 头部）
page_path = os.path.join(PROMO, "promo.html")
old = open(page_path, encoding="utf-8").read()
if "__BODY__" not in old:
    head, _, tail = old.partition('<div class="paper" id="paper">')
    rest = tail.split("</div>", 1)[1] if "</div>" in tail else ""
    page = head + '<div class="paper" id="paper">' + body + "</div>" + rest
    open(page_path, "w", encoding="utf-8", newline="\n").write(page)
    print("promo.html 已重新拼装:", len(page))
