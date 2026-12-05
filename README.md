# 公众号助手 · dsh-wechat-tool

> **公众号排版工作台**：Markdown → 微信内联样式富文本，一键「复制到公众号」粘贴即成品。
> 44 个元素 · 18 个 SVG 装饰 · 5 套模板 · 多文稿排期 · 文风指纹 · 去 AI 味 · 10 MB 体积体检 · 动态 SVG。
> 纯浏览器端渲染，零运行时依赖。


```bash
npm i dsh-wechat-tool
# 或在 DSH 里：插件 → 添加插件 → 输入 dsh-wechat-tool
```

<img src="docs/hero.svg" alt="侧边栏工作台：元素库 / 文稿 / 实时预览" width="100%">

> 侧边栏里的公众号工作台：Markdown 进去，**全内联样式的富文本**出来，`Ctrl+V` 贴进微信公众号编辑器。
> 整篇模板、元素库、自定义装饰、多文稿与排期、文风指纹一次备齐，不用在后台一点点改。
>
> 如果你在找：**公众号排版工具**、**Markdown 转公众号**、**公众号一键排版**、**去 AI 味**、
> **文风分析 / 模仿自己语气**——这个插件覆盖的就是这几件事。

[![npm](https://img.shields.io/npm/v/dsh-wechat-tool?style=flat-square&color=4d6bfe)](https://www.npmjs.com/package/dsh-wechat-tool)
[![downloads](https://img.shields.io/npm/dm/dsh-wechat-tool?style=flat-square&color=111)](https://www.npmjs.com/package/dsh-wechat-tool)
[![DSH](https://img.shields.io/badge/DeepSeek%20Harness-0.2.x-111?style=flat-square)](https://github.com/deepseek-ai/deepseek-harness)
[![MIT](https://img.shields.io/badge/license-MIT-111?style=flat-square)](LICENSE)
[![market](https://img.shields.io/badge/插件市场-文档与渲染-4d6bfe?style=flat-square)](https://github.com/awesome-dsh-plugin/awesome-dsh-plugin)

---
| 文风指纹 | 去 AI 味与体检 |
|---|---|
| ![文风指纹](assets/screenshots/06-style-fingerprint.png) | ![去 AI 味](assets/screenshots/07-ai-smell.png) |

| 使用说明 |
|---|
| ![使用说明](assets/screenshots/08-guide.png) |


## 实机截图

![工作台](assets/screenshots/01-workbench.png)

| 元素库 | 动效 |
|---|---|
| ![元素库](assets/screenshots/02-elements.png) | ![动效](assets/screenshots/03-motion.png) |

| 排期日历 | 自定义配色 |
|---|---|
| ![排期](assets/screenshots/04-calendar.png) | ![配色](assets/screenshots/05-palette.png) |


## 它解决什么问题

公众号后台只给你字号、加粗、颜色几个按钮，但**渲染端接受的样式远不止这些**——限制在编辑器的 UI，不在渲染引擎。

把每个元素的样式写死成**内联 `style`**，粘贴时即使被微信白名单过滤，样式也完整保留：

```
Markdown → 解析 → 套模板生成内联样式 → 富文本剪贴板 → 微信编辑器
```

所以这个工具做的不是「把 Markdown 转成 HTML」，而是**把样式焊进每一个标签里**。

## 安装

在 DSH 的「插件」→「添加插件」里输入 `dsh-wechat-tool`，装完从侧边栏打开「公众号助手」。

命令行安装：

```bash
# 桌面版（已发布到 npm 时用包名）
dsh plugin --profile desktop add dsh-wechat-tool

# 直接从 GitHub 安装（无需 npm 包，仓库里已带构建好的 client.js）
dsh plugin --profile desktop add github:oWo1025/dsh-wechat-tool

# 从本地源码安装
git clone https://github.com/oWo1025/dsh-wechat-tool.git
cd dsh-wechat-tool
dsh plugin --profile desktop add "$PWD"
```

> 选项 2 不需要 npm 发布：本仓库提交了构建产物 `client.js`，也没有 `prepare` 脚本，所以 `pnpm` 不会触发构建审批。

> 包名与仓库名一致：`dsh-wechat-tool`。

## 图片：预览可见，发布前替换

公众号正文里的图片必须是**它自己图床**的地址（`mmbiz.qpic.cn`），任何本机或外链图片粘过去都会失效。
所以本工具把图片分成两步：**写稿时能看到**，**发布前换链接**。

### 贴图（写稿时）

```
在左侧编辑器里 Ctrl+V 粘贴截图
  → 宿主存到 %DSH_HOME%\wechat-typeset\images\
  → 正文插入 ![](/dsh-wechat-tool/img/<hash>.png)
  → 预览里直接显示
```

- 按内容去重：同一张图反复粘贴只存一份
- 单张上限 3 MB，超出会提示
- 只接受 PNG / JPEG / GIF / WEBP（校验文件头）

### 换链接（发布前）

点工具栏「**图片**」打开图片面板：

| 区域 | 作用 |
|---|---|
| 顶部统计 | 已存几张、占用多少空间 |
| **打开文件夹** | 在资源管理器里定位图片目录，方便拖进公众号素材库 |
| **把本机图片换成 mmbiz 链接** | 列出正文里用到的本机图片，每张填一个素材库地址，点「全部替换」一次性换完 |
| **已存图片** | 缩略图 + 文件名 + 大小；可「插入」到正文、或删除清理磁盘 |

如果正文里还有本机图片就点「复制到公众号」，会先弹窗提醒，并直接把你带到图片面板。

> 插件**不会**自动上传图片到微信——那需要你的 AppSecret，属于敏感凭据。替换器只是把手动流程变快。


## 标题装饰

七套标题配方，写在文稿里一行配置即可全篇生效：

```markdown
::: hdeco
h2: card-bar-tail
h3: underline
:::
```

| 配方 | 结构 |
|---|---|
| `classic` | 经典竖线（默认，零改动） |
| `underline` | 标题 + 下划线 |
| `badge` | 淡底色块 + 圆角 |
| `card-bar-tail` | 白卡 + 左竖线 + 右侧渐变方块 |
| `card-circle` | 白卡 + 左竖线 + 右侧渐变圆点 |
| `card-pill` | 白卡 + 左竖线 + 右侧胶囊色条 |
| `card-flower` | 白卡 + 左竖线 + 右侧小花 |

- 只换某一段：`## 这一节换个样式 :h[badge]:`（标记本身不显示）
- 右侧装饰可选 `rect` / `circle` / `pill` / `css`（菱形、圆环、条纹、点阵、光晕、纯 CSS 小花）/ `deco`（复用内置装饰）
- 右侧装饰也能用**自定义 SVG**：面板里选装饰库已有的，或当场上传（自动去脚本、套尺寸、入库）
- 颜色写令牌 `%MAIN%` `%MAIN_SOFT%` `%MARK_BG%` `%LINE%` `%CARD_BG%`，换主题自动跟着变
- 配置块也接受整段 JSON（`::: hdeco { … } :::`），可自定义配方

**工具栏「标题」打开可视化面板**：配方卡带真实缩略图、级别多选、右侧装饰下拉（含自定义 SVG）、
宽度与偏移滑杆、实时预览；「应用到文稿」一键写入，「只改这一行」插入 `:h[id]:`；
展开「导入 / 导出配方」可复制配置 JSON 分享给别人，或粘进来一键应用。

## 三分钟上手

1. 侧边栏点「**公众号助手**」，打开整页工作台
2. 左边写或粘贴 Markdown；也可以「**导入**」`.md / .markdown / .txt / .html`（HTML 自动转 Markdown）
3. 右边实时预览（677px，与公众号正文同宽），底栏显示字数、体积、兼容性体检、AI 腔
4. 点右上角「**复制到公众号**」，去后台 `Ctrl+V`

**还有一个更省事的入口**：在对话里对着任意一条回答，点底部那排按钮里的「**纸笔图标**」，这条回答会直接送进公众号工作台并自动切过去——不用复制、不用切窗口。

## 功能

### 写作与导入

| 能力 | 说明 |
|---|---|
| Markdown 编辑 | 内置撤回/重做（`Ctrl+Z` / `Ctrl+Shift+Z`，600ms 合并成一步，最多 120 步） |
| 导入 | `.md` / `.markdown` / `.txt` / `.html`，按扩展名自动判断是否走 HTML→Markdown |
| 读剪贴板 | 一键把复制到的对话内容读进来 |
| 从对话导入 | 每条助手回复底部的「导入到公众号排版」按钮（见上） |
| 多文稿 | 顶部下拉切换，`＋` 新建，`⋯` 管理（双击改名、删除），导入时可选择目标文稿 |
| 排期日历 | `📅` 打开月视图，把文稿**拖到日期格子**上排期，双击取消；未排期的文稿列在底部 |
| 落盘 | 草稿与偏好存在 `$DSH_HOME/wechat-typeset/state.json`，多文稿与配色存本地 |

### 排版与美化

| 能力 | 说明 |
|---|---|
| 5 套整篇模板 | 炫酷 / 可爱 / 商务 / 科技 / 简洁，**模板即外观**（自带上色与版式） |
| 默认「可爱风」 | 首次打开自动套用并载入示例正文，一进来就能看到成品 |
| 字号 14–17px | 改主题模板，标题比例自动跟随 |
| 序号配色 | 4 套内置 + **自定义配色**（系统调色板 / `#rrggbb` / `rgb(r,g,b)`，2–6 色，供 `@1`–`@6`、`@auto` 取色） |
| 元素库 | 6 组 44 个元素，点一下插入；行内元素会包裹选中文字 |
| 模板片段 | 8 个（开头引导 / 文末互动 / 二维码 / 往期 / 作者卡 / 金句 / 目录 / 预告） |
| 装饰元素 | 18 个内置 + **自定义 SVG 上传**（块级 / 行内 / 分割线三种模式） |
| 渐变高亮 | `:grad[@4:文字]:` 单色；`:grad[@1>@3:文字]:` 双色（从 @1 渐变到 @3） |
| 章节头参数 | `::: chapter 02 \| PART 02 \| 标题 \| 34` 第 4 段＝标题压进数字的像素（0–80，默认 20） |
| 大号排版元素 | **巨型序号** `::: num 01`（92px 斜体）+ **渐变高亮** `:grad[@4:文字]:` |
| 动态 SVG | 导入带 SMIL 的 SVG → 三档模式（静态 / 播放一遍 / 循环）→ 独立动效通道（F12 粘贴） |

### 检查与输出

| 能力 | 说明 |
|---|---|
| 兼容性体检 | 20 条规则，标出不支持的写法 |
| 体积体检 | 底栏常驻 `439 KB / 10 MB · 4%`，60% 变黄、80% 变红；悬停看分项与偏大块；≥80% 复制前确认 |
| 去 AI 味 | 10 条确定性规则，可展开定位到具体句子（标注「仅供参考」） |
| 文风指纹 | 导入 1–5 篇旧文 → 学成档案（句长 / 段长 / 人称 / 惯用词 / 标点 / 开头结尾），生成改写指令复制到对话 |
| 复制富文本 | Clipboard API，失败回退 `execCommand` |
| 导出 HTML | 交给 `wechat-publisher` 之类的技能发草稿箱 |
| 备份 | 导出/导入 JSON（偏好 + 文稿 + 自定义装饰 + 文风档案 + 配色） |

## 快捷键

| 键 | 作用 |
|---|---|
| `Ctrl+Z` / `Ctrl+Shift+Z` / `Ctrl+Y` | 撤销 / 重做 |
| `Esc` | 先关当前浮层，再按一次回到对话 |
| `Enter`（下拉 / 输入框内） | 确认 |

## 数据存在哪

| 数据 | 位置（目录沿用旧名，升级后草稿不丢） |
|---|---|
| 偏好、当前文稿、模板、字号、配色 | `$DSH_HOME/wechat-typeset/state.json` |
| 多文稿、自定义配色、元素栏分组、文风档案 | 浏览器 `localStorage`（`dsh-wechat-typeset.*`） |

备份导出会把上面两类都打包进一个 JSON。

## 设计取舍

- **不做 `iframe` 嵌入在线版**：插件规范禁止（拿不到宿主主题 token 与 locale），所以把渲染内核搬进来，UI 用宿主 token 重画。
- **不做直发草稿箱**：那需要 AppSecret / IP 白名单，属于 `wechat-publisher` 技能的职责；本插件只管「贴进去那一刻」，导出 HTML 可以交给技能。
- **样式全部内联**：不用 `class`、CSS 变量、`@media`、`position`、伪元素——这些都会被微信剥离。
- **不自己调模型**：文风指纹只产出「约束 + 样本 + 原文」的改写指令，改写交给对话里的 Agent。没有 API key，也不产生账单。

## 已知限制

- **图片**：外部图片链接贴不进公众号，需先在后台素材库上传；插件目前只在正文检测到图片时提示数量，**不做上传**（下一步接入素材库）。
- **代码块**：微信对 `<pre>` 支持一般，长代码建议转成截图或表格。
- **剪贴板**：依赖 Electron 渲染进程的 `clipboard.write`，不可用时回退 `execCommand`。
- **同步滚动**：文稿与预览按进度比例同步，长文会有轻微漂移（不是块级对齐）。

## 架构

```
wechat-typeset/
├── index.js             宿主半区：状态落盘 + /dsh-wechat-tool/* 路由（含公众号文章抓取）
├── client.js            浏览器半区（构建产物，勿手改）
├── src/
│   ├── shell.js         客户端源码：侧边栏行 + main 面板 + 工作台 UI
│   └── style.js         文风分析内核（纯函数，单独可测）
├── vendor/              渲染内核（themes / markdown / decorations / render / checker / templates）
├── locale/              中英文词条
└── dev/
    ├── build.py         src/shell.js + src/style.js + vendor → client.js
    ├── smoke.cjs        54 项断言（渲染管线 + 槽位注册 + 文风内核）
    ├── test_palette.cjs 13 项（颜色解析 + 配色接线）
    └── test_turn_aggregate.cjs  5 项（按轮聚合正文）
```

**为什么要构建**：DSH 的客户端半区是「被当脚本文本取走」的单文件，不能用 `import`，所以内核以文本方式内联；vendor 只往传入的沙箱对象写导出，不污染页面全局。

```bash
python dev/build.py            # 生成 client.js
node dev/smoke.cjs             # 54 项断言
node dev/test_palette.cjs      # 配色解析
node dev/test_turn_aggregate.cjs
```

## 踩过的坑（写给以后的自己）

几个都没报错、只是"功能不见了"，排查成本很高：

1. **`package.json` 缺 `exports["./client"]`** → 宿主按 `<包名>/client` 取浏览器半区，取不到就静默不加载。
2. **客户端用 `ctx.inject([...], cb)`** → 那是宿主半区的写法；客户端要用**静态 `inject`**，否则 `apply` 抛错、整条不激活。
3. **`ctx.layout` 没写进 `inject`** → Cordis 连读都不允许，抛 `cannot get property "layout" without inject`。
4. **`.wt-root{position:absolute;inset:0}`** → 脱离宿主容器、盖住侧边栏与顶栏，且当时没有退出入口。**面板要在宿主分配的区域内铺满，不能逃出布局。**
5. **冷启动丢侧边栏行** → 直接 `slots.register('sidebar.panellist', …)` 时插槽可能还没声明，注册抛错被吞且不再重试。要用 `slots.inject(name, cb)` 等插槽就绪，再加看门狗兜底。
6. **导入内容不全** → `finalNode` 只是该轮**最后一个步骤**，一条回复常由多步拼成。要按 `turn` 聚合所有 assistant 步骤再排序拼接。
7. **主按钮悬停看不清** → `.wt-btn:hover` 的优先级比 `.wt-btn-primary` 高，把背景刷成浅灰而文字仍是白色。用 `.wt-btn.wt-btn-primary:hover` 提权。

## 路线图

- [ ] 图片：本地素材库 + 微信素材库上传（拿到 `mmbiz.qpic.cn` 地址再写进正文）
- [ ] 图片体检：拦 base64 / 本地路径 / 失效外链
- [ ] 发布前体检：标题长度、外链、诱导词、文字墙
- [ ] 同步滚动改成块级对齐
- [ ] 版本历史（现在只有内存内撤销）

## 交流与反馈

用得顺手或不顺手，都欢迎直接提 [Issue](https://github.com/oWo1025/dsh-wechat-tool/issues)。

### 微信交流群

<img src="docs/wechat-qr.png" alt="群聊：一起 AI，一路成长 2" width="240">

群聊「一起 AI，一路成长 2」。微信群二维码 7 天过期，失效了就开个
[issue](https://github.com/oWo1025/dsh-wechat-tool/issues) 找我要新码，
或者加微信 **oWo1025**（备注「排版」）我拉你进群。

## 许可

MIT。渲染内核移植自「公众号排版工作台」，同样 MIT。

## 参考

- [dsh-wechat-studio](https://github.com/lqshow/dsh-wechat-studio)：备稿 / 排期 / 复盘 / 图床配置的产品结构参考
- [dsh-markdown-studio](https://github.com/Geekhyt/dsh-markdown-studio)：本地素材库与主题工作台的做法参考
- [guizang-voice](https://github.com/deepseek-ai/deepseek-harness)：文风档案「证据 + 负向清单 + 置信度」的设计来源

## 功能说明页

面板右上「使用说明」→ 浮层底部「**完整功能说明**」打开整页说明：

- 按「三步开始 / 基础语法 / 行内美化 / 序号 / 章节头 / 装饰 / 结构块 / 动效 / 图片 / 写作辅助」分组
- 每条给出语法片段，点「复制」直接进剪贴板
- 顶部搜索框可按名称、语法、说明检索

