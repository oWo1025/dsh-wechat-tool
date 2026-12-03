# -*- coding: utf-8 -*-
"""重写推广文：第一人称、具体场景、自嘲与吐槽，对齐原文的语气与结构。"""
import io
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
PROMO = os.path.join(ROOT, "docs", "promo")

ARTICLE = """::: meta
公众号助手 · dsh-wechat-tool
:::

# 我排一篇公众号，要开五个窗口

上周三晚上十点，我把一篇稿子从编辑器搬进公众号后台，来来回回切了五个窗口：写稿的、查排版的、存图的、比对颜色的，还有那个专门告诉我「超过 10 兆」的报错页。

弄完我盯着屏幕发了会儿呆。

这活儿的价值在哪？没有。它只是必要。

所以我自己写了一个。挂在 DeepSeek Harness 的侧边栏，名字很直白，就叫「公众号助手」。

::: deco dividerWave
:::

::: chapter 01 | THE TRICK | 先说个反常识的：公众号没那么封闭
:::

很多人以为公众号只给了字号、加粗、颜色三个按钮，所以排版只能凑合。

那三个按钮是**编辑器的**，不是渲染引擎的。

微信正文其实接受:grad[@4:相当完整的 CSS]:，它只是没把入口给你。于是我的做法很土：把每个元素的样式写死进 `style` 属性，再整段粘过去。

土归土，它有个好处——不依赖任何外部文件。没有 `<style>` 标签，没有 class，没有外链 CSS。微信把 `style` 原样留下，样式就跟着标签一起活下来了。

::: card
**为什么不用 class**

`class` 会被白名单过滤掉，`<style>` 标签会被剥离，但写在标签上的 `style="…"` 会活下来。
这就是「看到的和粘过去的一样」的全部秘密。
:::

::: deco dividerStar
:::

::: chapter 02 | WRITE AND SEE | 左边写，右边就是手机里的样子
:::

中间那块预览，宽度 677px。公众号正文就是这个宽度。

这不是参数，是我给自己定的验收标准：**看到什么样，粘过去就得是什么样**。差 1px 都不行，不然我为什么不直接在后台写。

::: note
**【配图 1】** `img/01-workbench.png` — 工作台三栏（左元素库 / 中 Markdown / 右 677px 预览）
:::

导入支持 `.md` `.html` `.txt`，也能读剪贴板。AI 回复下面那个小纸笔，点一下就把整条回复塞进来——省得你复制粘贴的时候，把 Markdown 符号粘丢一半。

::: tip
那条回复如果是分好几步写的，工具会把同一轮的内容拼起来，不会只抓到最后一段。
:::

::: deco dividerDots
:::

::: chapter 03 | LOOK | 模板不是为了好看，是为了不用选
:::

五套模板：炫酷、可爱、商务、科技、简洁。

它们不是五套配色，是五套版式——标题层级、引用块、列表、分割线、代码块，全都不一样。

选一套，示例正文连版式一起载入。之后接着写，版式不会跑。

这点其实很多工具做不到。你写着写着，字号和颜色就悄悄回了默认值，像有人在背后偷偷改稿。

字号 14–17px 可调，序号配色 4 套内置，也能自己填色号。我不太信「设计感」这个词，我信「调到我能接受为止」。

::: deco dividerDiamond
:::

::: chapter 04 | PARTS | 44 个元素，和 18 个装饰
:::

六组 44 个元素。常用的其实就十几个：章节标题、引用、金句卡、提示框、序号。

选中文字再点元素，它会自动把选中的内容包起来。手写 HTML 做不到这么顺手——你得先删、再写标签、再把文字粘回去，三步，还容易粘错。

::: note
**【配图 2】** `img/02-elements.png` — 元素库展开：分组图标 + 胶囊数字，展开时变主题色
:::

装饰 18 个：6 种分割线、12 个图标。也能上传自己的 SVG。

上传时会自动去脚本、套尺寸。选「分割线」模式，它会把你的图缩到合适大小、居中，两边补上横线——不然一条 20px 的小叶子孤零零挂在段落之间，像贴错位置的邮票。

::: note
**【配图 3】** `img/03-motion.png` — 动效面板：三档模式 + 插入正文 / 复制动效代码
:::

::: warn
带 SMIL 动画的 SVG 也能导进来。但微信的富文本粘贴一定会把动画剥掉，所以动效走单独的「复制动效代码」通道，按提示在后台 F12 粘贴。这个流程不优雅，但目前没有更稳的。
:::

::: deco dividerLeaf
:::

::: chapter 05 | FLOW | 多篇稿子，和一个月历
:::

做号的人不是一次只写一篇。

顶部管多篇，双击改名。日历图标打开月视图，把稿子拖到日期格子上就是排期，同一天能放几篇，双击取消。

::: note
**【配图 4】** `img/04-calendar.png` — 排期日历：拖到日期格子完成排期
:::

导入多篇的时候它会先问一句「放进哪一篇」，而不是很干脆地把你正在写的东西覆盖掉。

（这个细节我是被别的工具坑过才加的。）

::: deco dividerFlower
:::

::: chapter 06 | VOICE | 让它学着像你说话
:::

导入 1–5 篇你自己写过的文章。它统计句长、段长、人称、惯用词、标点密度，还有你开头结尾的习惯，抽 3 段原文当参照。

然后生成一条改写指令，粘到对话里，让 AI 按你的语气改。

::: note
**【配图 5】** `img/05-style.png` — 文风指纹：导入旧稿 → 统计 → 生成改写指令
:::

我把自己写了三年的稿子喂进去，它给我的第一条建议是「你很少用感叹号，保持」。

行吧，至少它没要求我做自己。

::: card
**它不调模型**

插件里没有 API key，也不产生 token 账单。改写是对话里 Agent 的活，它只负责把你的语气描述清楚。
:::

::: deco dividerDots
:::

::: chapter 07 | SAFETY | 两道保险：去 AI 味、体积体检
:::

**去 AI 味**：10 条确定性规则，命中后能定位到具体句子，标一句「仅供参考」。

它不改你的稿，只把可疑的地方指出来。比如「三段式排比」——你写「首先、其次、最后」的时候，它会在旁边轻轻戳你一下。

改不改，你决定。

**体积体检**：底栏常驻显示 `439 KB / 10 MB · 4%`。60% 变黄，80% 变红；复制前超过 80% 会拦一次。

为什么管这个？装饰 SVG 堆多了，公众号:grad[@4:真的会保存失败]:。我遇到过一次，之后再没敢忽略它。

单块超过 32 KB 的时候，工具会当场告诉你：「这块约 218 KB，全文用 48 块就到上限。」

::: tip
预览宽度 677px，和公众号正文同宽。看到就是粘到。
:::

::: deco dividerStar
:::

## 它不做什么

这句得写清楚，免得你失望。

- **不直发草稿箱**：要 AppSecret 和 IP 白名单，那是另一个技能的活
- **不替你上传图片**：粘贴截图我能让它在预览里显示，但发布前你得换成 `mmbiz.qpic.cn` 的链接
- **不保证动效**：SMIL 我能导入，但微信各端表现不一致，成不成得看你后台
- **不替你写**：AI 腔它只标出来，改不改你说了算

::: card
**装一下**

DeepSeek Harness → 插件 → 添加插件 → 安装第三方插件 → 输入 `dsh-wechat-tool`。

源码与更新：github.com/oWo1025/dsh-wechat-tool
:::

---

写得快的人，不该被排版拖慢。

我现在的流程是：写完，全选粘进左边，右边看一眼，点复制，去后台 Ctrl+V。五六个窗口的事，变成两个。

省下的时间也没干什么大事。

就是能早点睡。
"""

open(os.path.join(PROMO, "article.md"), "w", encoding="utf-8", newline="\n").write(ARTICLE)
print("article.md 重写:", len(ARTICLE), "字符")

node = os.environ["DSH_NODE_EXECUTABLE"]
r = subprocess.run([node, os.path.join(PROMO, "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", (r.stdout or r.stderr).strip()[:160])

body = open(os.path.join(PROMO, "body.html"), encoding="utf-8").read()
page_path = os.path.join(PROMO, "promo.html")
old = open(page_path, encoding="utf-8").read()
head, _, tail = old.partition('<div class="paper" id="paper">')
rest = tail.split("</div>", 1)[1]
page = head + '<div class="paper" id="paper">' + body + "</div>" + rest
open(page_path, "w", encoding="utf-8", newline="\n").write(page)
print("promo.html:", len(page), "| 正文字符:", len(body))
