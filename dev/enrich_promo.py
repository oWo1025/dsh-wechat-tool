# -*- coding: utf-8 -*-
"""0.23.1：导入 HTML 加提示（样式不会保留）+ 按原文节奏充实推广文 + 重渲染。"""
import io
import json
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

# 我排一篇公众号，曾经要开五个窗口

写稿在一个地方，排版在另一个地方，配色靠截图比对，图片先存桌面再传素材库，最后还要盯一眼体积——不然粘贴时提示"超过 10 兆"。

这五件事本身都不难，难的是它们互相不认识。

所以我把它们塞进一个侧边栏：:grad[一个工作台，从 Markdown 到可以粘贴的富文本]:。

::: deco dividerWave
:::

::: chapter 01 | THE PROBLEM | 先说清楚它凭什么能带样式

公众号后台只给了字号、加粗、颜色三个按钮。但**限制在编辑器界面上，不在渲染引擎里**。

微信的正文渲染接受相当完整的 CSS，只是没给你写的入口。所以做法很朴素：把每个元素的样式写死成内联 `style`，再整段粘过去。

::: card
**内联样式的意义**

`class` 会被白名单过滤，`<style>` 标签会被剥离，但 `style="..."` 会跟着标签一起活下来。
这就是"看到的和粘过去的一样"的全部原因。
:::

正因为样式是内联的，它才能同时满足两件事：粘贴后不走样，且不依赖任何外部 CSS 文件。

::: deco dividerStar
:::

::: chapter 02 | WRITE AND SEE | 写和看，在同一个屏里

左边写 Markdown，右边实时预览。中间那块预览区宽度是 **677px**——和公众号正文同宽。

这句话听起来像参数，其实是承诺：**看到什么样，粘过去就是什么样**。

{pic(1, '工作台全貌：左元素库 / 中文稿 / 右 677px 预览。建议 1280×800，浅色主题。')}支持的输入方式：

- 直接写：Markdown 常用语法都认（标题、列表、引用、表格、代码块）
- 导入：`.md` `.markdown` `.txt`，或者 `.html`（会转成 Markdown，**样式不保留**）
- 从对话导入：每条 AI 回复底部有个纸笔图标，点一下就把那条回复送进来
- 读公众号链接：粘贴一篇已发布文章的链接，抓回正文当素材

::: tip
剪贴板里已经复制了内容？工具栏有「读剪贴板」，一步读进来。
:::

::: deco dividerDots
:::

::: chapter 03 | LOOK | 让它看起来像"人做的"

五套整篇模板：炫酷、可爱、商务、科技、简洁。

它们不是五套配色，而是五套版式——标题层级、引用块、列表符号、代码块、分割线都重新设计过。

{pic(2, '五套模板缩略图拼图（2 行 3 列），每格截预览区顶部。')}选一套之后继续写，版式不会跑。这一点很多工具做不到：改着改着，字号和颜色悄悄回到默认值。

字号可在 14–17px 之间调，标题比例自动跟随；序号配色有 4 套内置，也能自定义（系统调色板取色，或直接填 `#rrggbb`、`rgb(r,g,b)`）。

::: deco dividerDiamond
:::

::: chapter 04 | PARTS | 元素库和装饰，是效率的来源

六组 44 个元素，覆盖排版时绝大多数需要：

- **文本**：章节标题、引用、金句、卡片、提示框
- **行内**：加粗、斜体、高亮、渐变高亮、下划线、颜色、字号
- **序号**：圆形、方形、描边，六色可取
- **结构**：章节头、巨型序号、卡片、列表、步骤、对照表
- **媒体**：图片、图注、二维码位

选中文字再点元素，会自动把选中内容包进去——手写 HTML 做不到这么顺手。

{pic(3, '元素库展开态 + 选中文字被包裹的特写。')}装饰方面：18 个内置 SVG（6 种分割线、12 个图标），也可以上传自己的。

自定义 SVG 上传时会自动去脚本、套尺寸；选「分割线」模式，工具会把它缩到合适大小、居中、并在两侧补横线。

::: note
SVG 里的 `{{main}}` `{{line}}` 会替换成当前主题色，所以换模板时装饰跟着变色。
:::

::: deco dividerLeaf
:::

::: chapter 05 | FLOW | 多篇稿子和排期

做号的人很少一次只写一篇。顶部可以同时管多篇稿子，默认叫「文稿 1」「文稿 2」，双击改名。

日历图标打开月视图，把文稿**拖到日期格子**上就是排期。同一天可以放多篇，双击取消。

{pic(4, '排期日历月视图，格子里放 3–4 篇文稿，其中一天两篇。')}导入时如果有多篇文稿，工具会先问你放进哪一篇——而不是粗暴覆盖当前这篇。

::: deco dividerFlower
:::

::: chapter 06 | VOICE | 让它学着像你说话

导入 1–5 篇你写过的文章，工具会统计：句长分布、段长起伏、人称频次、惯用连接词、标点密度、开头结尾习惯，并抽 3 段原文当参照。

然后生成一条**改写指令**：约束 + 样本 + 当前正文，复制到对话里，让 AI 按你的语气改。

{pic(5, '文风档案弹层（Markdown 版），或统计表 + 生成按钮组合图。')}::: warn
插件自己不调模型：没有 API key，也不产生 token 账单。改写交给对话里的 Agent。
:::

::: deco dividerDots
:::

::: chapter 07 | SAFETY | 两道保险

**去 AI 味**：10 条确定性规则，命中后能定位到具体句子，标注「仅供参考」。

**体积体检**：底栏常驻显示 `439 KB / 10 MB · 4%`，60% 变黄、80% 变红；复制前超过 80% 会拦一次。

为什么要管体积？装饰 SVG 堆太多，公众号保存会失败。单块超过 32 KB 时，工具会在你上传的那一刻就提醒："这块约 218 KB，全文用 48 块就到上限"。

::: card
**三步上手**

1. 侧边栏点「公众号助手」
2. 左边写或粘 Markdown
3. 右上角「复制到公众号」，去后台 `Ctrl+V`
:::

::: tip
预览宽度 677px，和公众号正文同宽。看到就是粘到。
:::

::: deco dividerStar
:::

## 它不做什么

- **不直发草稿箱**：那需要 AppSecret 与 IP 白名单，属于另一个技能的职责
- **不上传图片**：图片仍要先进公众号素材库，工具只提示不代传
- **不替你写**：AI 腔只标出来，改不改你决定
- **不保证动效**：SMIL 动画在微信各端表现不一致，工具会剥掉它

::: card
**装一下**

DeepSeek Harness → 插件 → 添加插件 → 安装第三方插件 → 输入 `dsh-wechat-tool`。

源码与更新：github.com/oWo1025/dsh-wechat-tool
:::

写得快的人，不该被排版拖慢。
"""

open(os.path.join(PROMO, "article.md"), "w", encoding="utf-8", newline="\n").write(ARTICLE)
print("article.md:", len(ARTICLE), "字符")

node = os.environ["DSH_NODE_EXECUTABLE"]
r = subprocess.run([node, os.path.join(PROMO, "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", (r.stdout or r.stderr).strip()[:160])
body = open(os.path.join(PROMO, "body.html"), encoding="utf-8").read()
print(
    "自检:",
    {
        "章节": body.count("margin:-20px 0 0 10px"),
        "92px": body.count("font-size:92px"),
        "渐变高亮": body.count("linear-gradient(100deg"),
        "SVG": body.count("<svg"),
        "配图标记": body.count("【配图"),
    },
)

page_path = os.path.join(PROMO, "promo.html")
old = open(page_path, encoding="utf-8").read()
head, _, tail = old.partition('<div class="paper" id="paper">')
rest = tail.split("</div>", 1)[1]
page = head + '<div class="paper" id="paper">' + body + "</div>" + rest
open(page_path, "w", encoding="utf-8", newline="\n").write(page)
print("promo.html:", len(page))

# ---------------------------------------------------------------- 导入 HTML 的提示
P = os.path.join(ROOT, "src", "shell.js")
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    assert s.count(old) == 1, f"{label}: {s.count(old)}"
    s = s.replace(old, new)
    print("ok", label)


sub(
    """          const isHtml = /\\.html?$/i.test(file.name || '')
          if (isHtml) {
            try {
              commit(vendor.markdown.htmlToMarkdown(text))
            } catch {
              commit(text)
            }
          } else {""",
    """          const isHtml = /\\.html?$/i.test(file.name || '')
          if (isHtml) {
            try {
              commit(vendor.markdown.htmlToMarkdown(text))
            } catch {
              commit(text)
            }
            // HTML 里的内联样式表达不进 Markdown，必须说清楚，否则用户以为工具坏了
            flash(t('importHtmlHint'))
          } else {""",
    "import-hint",
)

sub(
    "        importFile: '导入',",
    "        importFile: '导入',\n"
    "        importHtmlHint: 'HTML 只保留了文字结构：内联样式无法写回 Markdown。想保留排版，请用浏览器打开该 HTML，点「复制到公众号」再粘贴。',",
    "dict-zh",
)
sub(
    "        importFile: 'Import',",
    "        importFile: 'Import',\n"
    "        importHtmlHint: 'HTML import keeps text structure only — inline styles cannot be expressed in Markdown. To keep the styling, open the HTML in a browser and use its copy button.',",
    "dict-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)

# 版本
s2 = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.23.0'", "const VERSION = '0.23.1'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s2)
pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.23.1"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

ch = ROOT + r"\CHANGELOG.md"
t = open(ch, encoding="utf-8").read()
lines = [
    "## 0.23.1 — 导入 HTML 的提示 + 推广文扩写",
    "",
    "- 导入 `.html` 后会明确提示：**只保留文字结构，内联样式写不回 Markdown**；要保留排版请用浏览器打开",
    "  该 HTML，点它自己的「复制到公众号」再粘贴。之前不给提示，用户会以为工具把格式吃掉了。",
    "- 推广文按原文的节奏重写：开篇的个人痛点、7 个章节头（`::: chapter`）、场景化描述、",
    "  4 处渐变高亮、5 处配图标记、结尾的能力边界说明。",
    "",
    "",
]
t = "# Changelog\n\n" + "\n".join(lines) + t[len("# Changelog\n\n"):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)
print("版本与 changelog 已更新")
