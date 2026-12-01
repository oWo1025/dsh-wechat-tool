# 公众号排版 · dsh-wechat-typeset

<img src="docs/hero.svg" alt="侧边栏工作台：元素库 / 文稿 / 实时预览" width="100%">

> 侧边栏里的排版工作台：Markdown 进去，**全内联样式的富文本**出来，`Ctrl+V` 贴进公众号编辑器。
> 图文样式、模板、装饰一次排好，不用在后台一点点改。

[![DSH](https://img.shields.io/badge/DeepSeek%20Harness-0.2.x-111?style=flat-square)](https://github.com/deepseek-ai/deepseek-harness)
[![MIT](https://img.shields.io/badge/license-MIT-4d6bfe?style=flat-square)](LICENSE)
[![version](https://img.shields.io/badge/version-0.18.0-111?style=flat-square)](CHANGELOG.md)

---

## 它解决什么问题

公众号后台只给你字号、加粗、颜色几个按钮，但**渲染端接受的样式远不止这些**——限制在编辑器的 UI，不在渲染引擎。

把每个元素的样式写死成**内联 `style`**，粘贴时即使被微信白名单过滤，样式也完整保留：

```
Markdown → 解析 → 套模板生成内联样式 → 富文本剪贴板 → 微信编辑器
```

所以这个工具做的不是「把 Markdown 转成 HTML」，而是**把样式焊进每一个标签里**。

## 安装

在 DSH 的「插件」→「添加插件」里输入 `dsh-wechat-typeset`，装完从侧边栏打开「公众号排版」。

命令行安装：

```bash
# 桌面版
dsh plugin --profile desktop add dsh-wechat-typeset

# 从本仓库源码安装
git clone https://github.com/oWo1025/dsh-wechat-tool.git
cd dsh-wechat-tool
dsh plugin --profile desktop add "$PWD"
```

> 仓库名是 `dsh-wechat-tool`，插件包名是 `dsh-wechat-typeset`——安装时用**包名**。

## 三分钟上手

1. 侧边栏点「**公众号排版**」，打开整页工作台
2. 左边写或粘贴 Markdown；也可以「**导入**」`.md / .markdown / .txt / .html`（HTML 自动转 Markdown）
3. 右边实时预览（677px，与公众号正文同宽），底栏显示字数、体积、兼容性体检、AI 腔
4. 点右上角「**复制到公众号**」，去后台 `Ctrl+V`

**还有一个更省事的入口**：在对话里对着任意一条回答，点底部那排按钮里的「**纸笔图标**」，这条回答会直接送进排版工作台并自动切过去——不用复制、不用切窗口。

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
| 元素库 | 7 组 40+ 个元素，点一下插入；行内元素会包裹选中文字 |
| 模板片段 | 8 个（开头引导 / 文末互动 / 二维码 / 往期 / 作者卡 / 金句 / 目录 / 预告） |
| 装饰元素 | 18 个内置 + **自定义 SVG 上传**（块级 / 行内 / 分割线三种模式） |

### 检查与输出

| 能力 | 说明 |
|---|---|
| 兼容性体检 | 20 条规则，标出不支持的写法 |
| 体积体检 | 底栏常驻 `439 KB / 10 MB · 4%`，60% 变黄、80% 变红；悬停看分项与偏大块；≥80% 复制前确认 |
| 去 AI 味 | 12 条确定性规则，可展开定位到具体句子（标注「仅供参考」） |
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

| 数据 | 位置 |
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
├── index.js             宿主半区：状态落盘 + /dsh-wechat-typeset/* 路由（含公众号文章抓取）
├── client.js            浏览器半区（构建产物，勿手改）
├── src/
│   ├── shell.js         客户端源码：侧边栏行 + main 面板 + 工作台 UI
│   └── style.js         文风分析内核（纯函数，单独可测）
├── vendor/              渲染内核（themes / markdown / decorations / render / checker / templates）
├── locale/              中英文词条
└── dev/
    ├── build.py         src/shell.js + src/style.js + vendor → client.js
    ├── smoke.cjs        55 项断言（渲染管线 + 槽位注册 + 文风内核）
    ├── test_palette.cjs 13 项（颜色解析 + 配色接线）
    └── test_turn_aggregate.cjs  5 项（按轮聚合正文）
```

**为什么要构建**：DSH 的客户端半区是「被当脚本文本取走」的单文件，不能用 `import`，所以内核以文本方式内联；vendor 只往传入的沙箱对象写导出，不污染页面全局。

```bash
python dev/build.py            # 生成 client.js
node dev/smoke.cjs             # 55 项断言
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

群聊「一起 AI，一路成长 2」。**群二维码 7 天过期**，所以仓库里加了一个每周检查的
GitHub Action（[`qr-reminder.yml`](.github/workflows/qr-reminder.yml)）：超过 6 天没换图就自动开 issue 提醒。

过期了怎么办：

| 方式 | 做法 |
|---|---|
| 最快 | 加我微信 `oWo1025`，备注「排版」，我拉你进群 |
| 自助 | 看 [Issue 列表](https://github.com/oWo1025/dsh-wechat-tool/issues?q=label%3Aqr) 里最近一次换码，或直接开 issue 找我要新码 |

<details>
<summary><strong>让二维码不再过期：活码的原理与自建方案</strong></summary>

微信群二维码 7 天失效，这是微信的硬限制。所谓「活码」，**不是让二维码不过期，而是让二维码里放的地址永远有效**：

```
群二维码（7 天就废）        →  活码（永不变）
https://weixin.qq.com/g/xx      https://你的域名/join
                                        ↓ 302 或落地页
                                https://weixin.qq.com/g/yy  ← 这里随便换
```

二维码只记录一次，之后**换的是它指向的内容**，所以海报、名片、文章里印出去的那张码永远能用。

### 方案 A：GitHub Pages 落地页（本仓库已实现，零成本）

```
https://owo1025.github.io/dsh-wechat-tool/join/
```

- 页面在 [`docs/join/index.html`](docs/join/index.html)，读取仓库里的 `docs/wechat-qr.png`（带时间戳绕缓存）
- **换群 = 覆盖这张 PNG + 改 `docs/wechat-qr.json` 里的有效期**，落地页 URL 永远不变
- 静态页没法做 302，但微信群场景**落地页反而更好**：微信里打开就能长按识别
- 启用方式：仓库 Settings → Pages → Source 选 **GitHub Actions**，之后每次推 `docs/` 自动发布

一次性成本：用任意工具（草料二维码、在线生成器）把上面那个 URL 生成一张二维码，存成
`docs/join-qr.png`，README 和其它地方都用这张——以后**再也不用重新生成二维码**。

### 方案 B：Cloudflare Worker 真 302（免费额度够用）

想要「扫码直接跳」，用 Worker + KV 十来行：

```js
export default {
  async fetch(request, env) {
    const target = (await env.KV.get('join')) || 'https://github.com/oWo1025/dsh-wechat-tool'
    return Response.redirect(target, 302)
  },
}
```

换目标：`wrangler kv:key put --binding=KV join "https://weixin.qq.com/g/新群id"`
需要：Cloudflare 账号 + 一个域名（免费 `*.workers.dev` 也行）。

### 方案 C：Netlify / Vercel 的 `_redirects`

一行搞定 302，改一行提交即生效：

```
/join  https://weixin.qq.com/g/xxxxx  302
```

### 选哪个

| 方案 | 成本 | 改目标的方式 | 适合 |
|---|---|---|---|
| **A. Pages 落地页** | 0 | 覆盖 PNG + 改 JSON | ✅ 微信群（本仓库现用） |
| B. Worker 302 | 0（需账号） | API 改 KV | 想扫码直达 |
| C. Netlify 重定向 | 0 | 改一行推一次 | 已有 Netlify 站点 |
| 草料等活码服务 | 0，有配额 | 网页后台 | 不想维护仓库 |

</details>

## 许可

MIT。渲染内核移植自「公众号排版工作台」，同样 MIT。

## 参考

- [dsh-wechat-studio](https://github.com/lqshow/dsh-wechat-studio)：备稿 / 排期 / 复盘 / 图床配置的产品结构参考
- [dsh-markdown-studio](https://github.com/Geekhyt/dsh-markdown-studio)：本地素材库与主题工作台的做法参考
- [guizang-voice](https://github.com/deepseek-ai/deepseek-harness)：文风档案「证据 + 负向清单 + 置信度」的设计来源
