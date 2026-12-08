/**
 * 公众号助手 —— 浏览器半区。
 *
 * 这段代码不是被 import 的，而是被 DSH 的客户端模块加载器当成脚本文本取走、在页面里执行。约定：
 *   1. 调用 window.__ModuleLoader__.load({ id, factory })
 *   2. id 必须等于 package.json 里的包名
 *   3. factory(require) 里用 require('react') 拿 React（宿主模块表提供，不要自己装）
 *
 * 它做三件事：
 *   - 在左侧栏注册一行「公众号助手」（槽位 sidebar.panellist）
 *   - 在 main 插槽注册整页工作台（点那一行由宿主切换过去）
 *   - 把 Markdown 渲染成「全内联样式」的 HTML，再用富文本剪贴板交给微信编辑器
 *
 * 渲染内核（markdown / render / themes / checker / decorations / templates）移植自项目本体的
 * 零依赖模块，在下面的 vendor 闭包里以「沙箱 window」运行，不污染全局。
 */

window.__ModuleLoader__.load({
  id: 'dsh-wechat-tool',
  factory(require) {
    const React = require('react')
    const h = React.createElement
    const { useEffect, useMemo, useRef, useState } = React

    // ---------------------------------------------------------------- 渲染内核
    /**
     * vendor 只往传入的对象上「写」导出（`global.WeXxx = …`），从不读它，
     * 所以传一个空对象就够；`document` / `setTimeout` 这些裸名字仍然解析到真实全局。
     */
    const vendor = (function () {
      const window = {}
      /* @@VENDOR@@ */
      // vendor 的模块之间用「全局变量名」互相调用（render.js 里直接写 WeMarkdown / WeDecorations），
      // 而沙箱 window 上的导出不会自动变成全局变量。所以在同一个作用域里补一层绑定。
      const WeThemes = window.WeThemes
      const WeMarkdown = window.WeMarkdown
      const WeDecorations = window.WeDecorations
      const WeRender = window.WeRender
      const WeChecker = window.WeChecker
      const WeTemplates = window.WeTemplates
      const WeHeading = window.WeHeading
      return {
        markdown: WeMarkdown,
        render: WeRender,
        themes: WeThemes,
        checker: WeChecker,
        decorations: WeDecorations,
        templates: WeTemplates,
        heading: WeHeading,
      }
    })()

    /* @@STYLE@@ */

    const NS = 'dsh-wechat-tool'
    /** 交流与反馈：和 dsh-cost-meter 一样，链到仓库 README 的锚点，二维码放仓库里。 */
    const COMMUNITY_URL = 'https://github.com/oWo1025/dsh-wechat-tool#交流与反馈'
    const ROUTE = '/dsh-wechat-tool'
    const PANEL_ID = 'dsh-wechat-tool'
    const CLIENT_BUILD = '0.3.0+build1'

    const THEMES = [
      { id: 'morandi', zh: '莫兰迪·雅', en: 'Morandi' },
      { id: 'ink', zh: '极简·墨', en: 'Ink' },
      { id: 'sand', zh: '暖砂·笺', en: 'Sand' },
      { id: 'teal', zh: '松石·清', en: 'Teal' },
    ]

    const SIZES = [14, 15, 16, 17]

    const SAMPLE = `# 标题：写给自己的第一行

公众号后台只开放了字号、加粗、颜色这几个按钮，但**渲染端接受的样式远不止这些**。

## 为什么值得折腾

排版的目的不是好看，是让读者**读得下去**：

- 段与段之间留出呼吸
- 重点用颜色和留白强调，而不是满屏加粗
- 长文用小标题切成能一口气读完的块

行内还能再细一点：:color[@1:彩色文字]: 点出关键词，:bg[@2:淡底高亮]: 托住结论，:tag[@4:小标签]: 挂个分类。

> 一句引用，用来把重要的话拎出来。

::: tip
提示框适合放补充说明。
:::

写完之后点「复制到公众号」，去后台 Ctrl+V 就行。
`

    /** 元素库：结构与文案取自项目本体的 ELEMENTS 表。{{sel}} 是选区占位符。 */
    const ELEMENTS = [
      {
        group: '文本',
        items: [
          { name: '二级标题', md: '\n## 章节标题\n' },
          { name: '三级标题', md: '\n### 小节标题\n' },
          { name: '四级标题', md: '\n#### 段落小标题\n' },
          { name: '正文段落', md: '\n正文段落内容\n' },
          { name: '引用', md: '\n> 引用一句话，适合放金句或他人观点。\n' },
          { name: '无序列表', md: '\n- 列表项一\n- 列表项二\n- 列表项三\n' },
          { name: '有序列表', md: '\n1. 第一步\n2. 第二步\n3. 第三步\n' },
        ],
      },
      {
        group: '行内强调',
        items: [
          { name: '加粗', md: '**{{sel}}**', inline: true },
          { name: '斜体', md: '*{{sel}}*', inline: true },
          { name: '高亮', md: '=={{sel}}==', inline: true },
          { name: '删除线', md: '~~{{sel}}~~', inline: true },
          { name: '行内代码', md: '`{{sel}}`', inline: true },
          { name: '链接', md: '[{{sel}}](https://mp.weixin.qq.com)', inline: true },
        ],
      },
      {
        group: '行内美化',
        items: [
          { name: '彩色文字', md: ':color[@1:{{sel}}]:', inline: true },
          { name: '淡底高亮', md: ':bg[@2:{{sel}}]:', inline: true },
          { name: '彩色下划线', md: ':ul[@3:{{sel}}]:', inline: true },
          { name: '胶囊标签', md: ':tag[@4:{{sel}}]:', inline: true },
        { name: '渐变高亮', md: ':grad[@4:{{sel}}]:', inline: true },
        { name: '双色渐变', md: ':grad[@1>@3:{{sel}}]:', inline: true },
          { name: '标签值对', ph: '标签', md: ':kv[@1:{{sel}}|值]:', inline: true },
          { name: '放大一号', md: ':big[{{sel}}]:', inline: true },
          { name: '缩小一号', md: ':small[{{sel}}]:', inline: true },
          { name: '放大＋下划线', md: ':ul[@3::big[{{sel}}]:]:', inline: true },
          { name: '上标', ph: '2', md: ':sup[{{sel}}]:', inline: true },
          { name: '下标', ph: '2', md: ':sub[{{sel}}]:', inline: true },
        ],
      },
      {
        group: '标题装饰',
        items: [
        { name: '经典竖线', md: '\n::: hdeco\nh2: classic\n:::\n\n## 章节标题\n' },
        { name: '简洁下划线', md: '\n::: hdeco\nh2: underline\n:::\n\n## 章节标题\n' },
        { name: '淡底色块', md: '\n::: hdeco\nh2: badge\n:::\n\n## 章节标题\n' },
        { name: '白卡 + 渐变方块', md: '\n::: hdeco\nh2: card-bar-tail\n:::\n\n## 章节标题\n' },
        { name: '白卡 + 渐变圆点', md: '\n::: hdeco\nh2: card-circle\n:::\n\n## 章节标题\n' },
        { name: '白卡 + 胶囊色条', md: '\n::: hdeco\nh2: card-pill\n:::\n\n## 章节标题\n' },
        { name: '白卡 + 小花', md: '\n::: hdeco\nh2: card-flower\n:::\n\n## 章节标题\n' },
        ],
      },
      {
        group: '序号标记',
        items: [
          { name: '带序号的标题', ph: '01', md: '\n## :no[circle:{{sel}}]: 章节标题\n' },
          {
            name: '多色序号组',
            md:
              '\n:no[circle@auto:01]: 第一条，序号自动换成方案第 1 色\n' +
              ':no[circle@auto:02]: 第二条，自动换成第 2 色\n' +
              ':no[circle@auto:03]: 第三条\n' +
              ':no[circle@auto:04]: 第四条\n',
          },
          { name: '实心圆', ph: '01', md: ':no[circle:{{sel}}]:', inline: true },
          { name: '淡色圆', ph: '02', md: ':no[soft:{{sel}}]:', inline: true },
          { name: '空心圆', ph: '03', md: ':no[outline:{{sel}}]:', inline: true },
          { name: '方块', ph: '04', md: ':no[square:{{sel}}]:', inline: true },
          { name: '圆角色块', ph: '05', md: ':no[tag:{{sel}}]:', inline: true },
          { name: '纯色数字', ph: '06', md: ':no[plain:{{sel}}]:', inline: true },
        ],
      },
      {
        group: '结构',
        items: [
          { name: '巨型序号', md: '\n::: num 01\n:::\n' },
        { name: '章节头', md: '\n::: chapter 01 | PART 01 | 章节标题\n:::\n' },
        { name: '细线分割', md: '\n---\n' },
          { name: '粗线分割', md: '\n::: divider bold\n:::\n' },
          { name: '短横分割', md: '\n::: divider short\n:::\n' },
          { name: '提示框', md: '\n::: tip\n这里放补充说明或 Tips。\n:::\n' },
          { name: '警告框', md: '\n::: warn\n这里放需要注意的事项。\n:::\n' },
          { name: '风险框', md: '\n::: danger\n这里放风险提示或易错点。\n:::\n' },
          { name: '卡片容器', md: '\n::: card\n卡片内的内容。\n:::\n' },
          { name: '表格', md: '\n| 项目 | 说明 | 备注 |\n| --- | --- | --- |\n| A | 内容 A | 正常 |\n| B | 内容 B | 注意 |\n' },
        ],
      },
      {
        group: '媒体',
        items: [
          { name: '图片', md: '\n![图片说明](https://mmbiz.qpic.cn/xxx/640?wx_fmt=jpeg)\n' },
          { name: 'JS 代码块', md: '\n```js\nfunction hello() {\n  return "world";\n}\n```\n' },
          { name: 'Python 代码块', md: '\n```python\ndef hello():\n    return "world"\n```\n' },
        ],
      },
    ]

    /** 模板片段：取自项目本体的 BUILTIN_SNIPPETS。 */
    const SNIPPETS = [
      { name: '开头引导语', md: '\n::: card\n**点击上方「蓝字」关注我们**\n\n设为星标，第一时间收到最新推送。\n:::\n' },
      { name: '文末互动引导', md: '\n::: deco dividerDiamond\n:::\n\n::: tip\n如果这篇文章对你有帮助，欢迎 **点赞**、**在看**、**转发** 三连。\n:::\n' },
      { name: '二维码卡片', md: '\n::: card\n**扫码关注，不迷路**\n\n长按识别下方二维码。\n\n![二维码](https://mmbiz.qpic.cn/你的二维码地址/640?wx_fmt=jpeg)\n:::\n' },
      { name: '往期推荐', md: '\n## 往期推荐\n\n- [往期文章标题一](https://mp.weixin.qq.com)\n- [往期文章标题二](https://mp.weixin.qq.com)\n' },
      { name: '作者卡片', md: '\n::: tip\n**关于作者**：在这里写一句话介绍自己。\n:::\n' },
      { name: '金句卡片', md: '\n> 这里放一句全文最值得记住的话。\n' },
      { name: '目录导读', md: '\n**本文目录**\n\n1. 第一部分：背景与现状\n2. 第二部分：核心问题\n3. 第三部分：方法与建议\n' },
      { name: '下期预告', md: '\n::: warn\n**下期预告**：在这里预告下一篇的内容。\n:::\n' },
    ]

    /** 可机检的「AI 腔」特征：命中就给一条建议，不做改写。 */
    const AI_RULES = [
      { id: 'buzz', re: /(赋能|助力|深度融合|闭环|抓手|底层逻辑|护城河|颗粒度|方法论沉淀)/g, label: 'AI 高频词', hint: '换成具体动作或数字' },
      { id: 'notonly', re: /不仅[^。！？\n]{0,40}(而且|更是|还|同时)/g, label: '「不仅…更是」句式', hint: '拆成两句，或直接说后半句' },
      { id: 'triad', re: /(首先|第一)[，,：:]?[\s\S]{0,80}(其次|第二)[\s\S]{0,80}(最后|第三)/g, label: '三段式排比', hint: '改成两点或四点，三连最像模型' },
      { id: 'conclusion', re: /(总而言之|综上所述|总的来说|in conclusion|to sum up)/gi, label: '套话式总结', hint: '结尾换成一句具体判断' },
      { id: 'era', re: /(在当今|在这个[^，。\n]{0,10}(时代|环境)|随着[^，。\n]{0,12}的(快速|高速)发展)/g, label: '时代背景套话', hint: '从具体场景开头' },
      { id: 'hope', re: /(希望(本文|这篇|以上)[^。\n]{0,12}(帮助|启发|价值))/g, label: '「希望本文…」', hint: '删掉，读者自己会判断' },
      { id: 'delve', re: /\b(delve|ever-evolving|it'?s worth noting|moreover|furthermore|landscape of)\b/gi, label: '英文 AI 词', hint: '换成日常表达' },
      { id: 'dash', re: /——/g, label: '破折号过多', hint: '超过 6 处，换逗号', threshold: 6 },
      { id: 'exclaim', re: /[！!]/g, label: '感叹号过多', hint: '连续感叹号很像营销号', threshold: 5 },
      { id: 'bold', re: /\*\*[^*\n]+\*\*/g, label: '加粗过多', hint: '重点超过 8 处等于没有重点', threshold: 8 },
    ]

    // ---------------------------------------------------------------- 字典
    const DICT = {
      zh: {
        nav: '公众号助手',
        title: '公众号助手',
        subtitle: 'Markdown → 全内联样式富文本，粘贴即用',
        theme: '主题',
        template: '整篇模板',
        templateNone: '选择…',
        size: '字号',
        palette: '序号配色',
        more: '更多',
        export: '导出备份',
        import: '导入备份',
        reset: '清空文稿',
        rail: '元素',
        railHide: '收起元素',
        editor: '文稿',
        preview: '预览（677px）',
        placeholder: '把 Markdown 粘在这里，或点上面的「导入 .md / 导入 .html」。',
        importMd: '导入 .md',
        importHtml: '导入 .html',
        sample: '示例文稿',
        clear: '清空',
        copy: '复制到公众号',
        copied: '已复制 · 去后台 Ctrl+V',
        copyFailed: '复制失败，试试手动全选预览',
        copyTip: '去公众号后台 Ctrl+V。图片需要先在「素材库」上传，外链图片贴不进去。',
        chars: '字',
        bytes: '体积',
        issues: '体检',
        noIssues: '没有发现兼容性问题',
        issueCount: (n) => `${n} 项需要看一眼`,
        saving: '保存中…',
        saved: '已保存',
        close: '关闭',
        closeHint: '回到对话（Esc）',
        decoDivider: '分割线（自动补两侧线）',
        communityTip: '插件交流群请',
        communityLink: '查看二维码 ↗',
        emptyTitle: '左边写，右边看',
        empty: '粘贴或写 Markdown，右侧会实时预览成品效果',
        weekLabels: '一,二,三,四,五,六,日',
        elementsLib: '元素库',
        locate: '定位',
        quotaFull: '存储已满，改动未保存',
        imageStored: '图片已存入本机（预览可见）；复制到公众号前仍需上传素材库',
        imageTooLarge: '图片超过 3 MB，未存入',
        imageFailed: '图片存入失败',
        imgPanel: '图片',
        hdButton: '标题',
        hdCustomPick: '选择自定义 SVG',
        hdCustomEmpty: '（还没有上传过）',
        hdCustomUpload: '上传新的 SVG',
        hdCustomUploadBtn: '选择文件',
        hdSvgAdded: '已加入装饰库并选中',
        hdSvgBad: '这个 SVG 读不出来',
        hdJsonTitle: '导入 / 导出配方（JSON）',
        hdExport: '复制当前配置',
        hdExported: '配置 JSON 已复制',
        hdImportHint: '把别人给的 hdeco JSON 粘到这里 → 导入并应用到文稿',
        hdImportBtn: '导入并应用',
        hdImported: '已导入配置并写入文稿',
        hdImportEmpty: '先粘贴一段 JSON',
        hdImportBad: 'JSON 格式不对（需要有 levels 字段）',
        hdTitle: '标题装饰',
        hdLevels: '作用级别',
        hdPreset: '样式配方',
        hdShape: '右侧装饰',
        hdWidth: '装饰宽度',
        hdFront: '浮在标题上层',
        hdOffsetX: '左右微调',
        hdOffsetY: '上下微调',
        hdPreview: '实时预览',
        hdApply: '应用到文稿',
        hdInline: '只改这一行',
        hdApplied: '已写入标题装饰配置',
        hdNoHeading: (lv) => `已写入配置；但文稿里没有 ${lv} 标题，所以看不到变化`,
        hdSingleTitle: '或者：只改一个标题',
        hdSinglePick: '把标题插到文稿里再选…',
        hdOneApply: '只应用到这个标题',
        hdOneApplied: (txt) => `只改了「${txt}」这一行`,
        hdPickHeading: '先在下拉里选一个标题',
        hdInlineApplied: '已在光标处插入单段覆盖标记',
        imgPanelTitle: '本机图片',
        imgPanelHint: (n, size) => `已存 ${n} 张，占用 ${size}。这些图只在预览里可见，发布前要上传公众号素材库。`,
        imgOpenDir: '打开文件夹',
        imgNoneInDoc: '正文里还没有本机图片',
        imgStoredTitle: '已存图片',
        imgEmpty: '还没有存过图片。在编辑器里粘贴截图即可。',
        imgInsert: '插入',
        imgReplaceTitle: '把本机图片换成本地素材库链接（mmbiz.qpic.cn）',
        imgReplaceApply: '全部替换',
        imgReplaceEmpty: '还没有填写任何链接',
        imgReplaced: (n) => `已替换 ${n} 处图片链接`,
        imgWarnTitle: '正文里有本机图片',
        imgWarnBody: (n) => `有 ${n} 张图片存在本机，复制到公众号后会失效。\n建议先在素材库上传，再用「图片」面板替换链接。`,
        imgWarnGo: '去处理图片',
        copyAnyway: '仍然复制',
        imgDeleteConfirm: (name) => `删除本机图片「${name}」？正文里引用它会变成裂图。`,
        imgDeleteFailed: '删除失败',
        imgOpenFailed: '打开文件夹失败',
        quotaHint: '浏览器本地存储写满，最近的改动没存进去。请导出备份，再删掉几篇文稿。',
        saveFailed: '保存失败',
        importBackupTitle: '导入备份会覆盖当前数据',
        importBackupBody: '当前全部文稿、配色、文风档案和自定义装饰都会被备份内容替换。导入前会自动存一份本地快照。',
        importBackupOk: '确认导入',
        importBackupHint: '快照键名：dsh-wechat-typeset.drafts.v1.bak.<时间戳>',
        importBackupWrongApp: '这个文件不是本插件的备份',
        clearDraft: '清空文稿',
        clearDraftConfirm: '清空当前文稿？内容会一起删掉，且无法撤销。',
        tooLong: '正文超过 20 万字，预览已暂停（复制与导出仍然可用）。建议拆成多篇文稿。',
        draft: '文稿',
        schedule: '排期',
        scheduleHint: '把文稿拖到日期格子里排期；双击格子里的文稿可取消排期。',
        scheduleChipHint: '拖到别的日期可改期，双击取消排期',
        unscheduled: '未排期',
        allScheduled: '全部已排期',
        prevMonth: '上个月',
        nextMonth: '下个月',
        today: '回到本月',
        draftWord: '文稿',
        draftNew: '新建文稿',
        draftManage: '管理文稿',
        draftManageHint: '双击名称改名；点名称切过去编辑；× 删除（删除后不可恢复）。',
        draftRenameHint: '双击改名',
        draftRename: '改名',
        draftDeleteConfirm: (name) => `删除「${name}」？文稿内容会一起删掉，不可恢复。`,
        removeConfirm: '删除这个自定义装饰？已插入的正文不受影响。',
        style: '文风',
        motion: '动效',
        motionTitle: '动态 SVG',
        motionMode: '处理模式',
        motionStatic: '静态（剥掉动画）',
        motionAuto: '自动播放一遍（忽略源文件的循环设置）',
        motionLoop: '自动播放 + 循环（推荐）',
        motionUpload: '导入 SVG',
        motionInsert: '插入正文',
        motionCopy: '复制动效代码',
        motionEmpty: '还没有动效。导入一个带 SMIL 动画的 SVG 试试。',
        motionHint: '微信支持 SVG 动画，但“复制到公众号”这条富文本通道一定会丢动画。动效请用“复制动效代码”，按下面的步骤贴到后台。',
        motionF12: '投递步骤：公众号后台按 F12 → 右键正文占位处选 Edit as HTML → 整段选中替换成复制的代码 → 失焦保存 → F5 刷新后复查 animateTransform 还在 → 手机预览确认动画在动。',
        motionCopied: '动效代码已复制，按 F12 步骤粘贴',
        motionAdded: '已导入动效',
        motionBadFile: '这不是有效的 SVG 文件',
        motionDeleteConfirm: (name) => `删除动效「${name}」？`,
        styleTitle: '文风指纹',
        styleLearn: '学一篇样本',
        styleHint: '导入 1–5 篇你写过的文章（.md / .txt），只统计可解释的指标：句长、段长、人称、惯用词、标点密度、开头结尾习惯。生成改写指令后复制，粘到对话里让 Agent 按这个语气改。',
        styleEmpty: '还没有档案。先导入一两篇你自己写的文章。',
        styleUse: '生成改写指令',
        styleProfile: '档案',
        styleProfileTitle: '文风档案（Markdown）',
        styleCopied: '档案已复制',
        styleRenameHint: '双击改名',
        clipTitle: '从剪贴板导入',
        clipHint: '「取消」不改内容；点 × 或空白处则不导入。',
        clipDone: '已从剪贴板导入',
        styleFromDraft: '用当前文稿',
        styleLearnHint: '点击上传样本文章附件',
        styleLinkHint: '粘贴公众号文章链接（mp.weixin.qq.com）',
        styleLinkRead: '读取',
        styleSentences: '句',
        styleAvg: '平均',
        styleChars: '字/句',
        syncOn: '同步滚动：开',
        syncOff: '同步滚动：关',
        templateDefault: '默认外观',
        undo: '撤销',
        undoHint: '撤销（Ctrl+Z）',
        redoHint: '重做（Ctrl+Shift+Z）',
        customDecos: '自定义装饰',
        customPalette: '自定义配色',
        customPaletteHint: '点色块用系统调色板取色，或直接输入 #rrggbb / rgb(r,g,b)。这些颜色供 @1–@6 与 @auto 取色。',
        reset: '恢复默认',
        uploadSvg: '上传 SVG',
        uploadSvgHint: '支持从网上下载的 SVG；会自动去掉 <script>、套好尺寸，{main} / {line} 会替换成主题色。',
        decoBlock: '块级（独占一行）',
        decoInline: '行内（跟随文字）',
        remove: '删除',
        pasteClipboard: '读剪贴板',
        pasteHint: '把复制到的对话内容直接读进来',
        exportHtml: '导出 HTML',
        help: '帮助',
        helpLabel: '使用说明',
        helpTitle: '三分钟上手',
        aiTitle: '去 AI 味',
        aiNote: '以下为确定性规则匹配结果，仅供参考，不必全部照改。',
        importFile: '导入',
        importHtmlHint: 'HTML 只保留了文字结构：内联样式无法写回 Markdown。想保留排版，请用浏览器打开该 HTML，点「复制到公众号」再粘贴。',
        docxFailed: 'Word 解析失败：请确认是 .docx（不是 .doc）',
        docxImported: (h, p) => `已导入 Word：${h} 个标题、${p} 个段落`,
        importHint: '支持 .md / .html / .txt，按扩展名自动识别',
        replaceDraft: '替换原文',
        appendText: '追加文本',
        templateConfirmTitle: '替换当前文稿？',
        templateConfirmBody: '载入整篇模板会用模板自带的示例正文替换你现在的文稿。',
        templateConfirmHint: '想保留现在的文稿，先导出备份再换模板。',
        copyRiskTitle: '体积可能超限',
        styleLinkConflictTitle: '文稿已有内容',
        styleLinkConflictBody: '读取到的文章字数与现有文稿对比：',
        aiClean: '没检出明显的 AI 腔',
        aiCount: (n) => `${n} 处 AI 腔`,
        imgHint: (n) => `${n} 张图片：需先在素材库上传`,
        snippets: '模板片段',
        decos: '装饰元素',
        onboardTitle: '三步把它用起来',
        onboardStep1: '左边粘贴或写 Markdown（也可以导入 .md / .html）',
        onboardStep2: '右上角选主题、字号、序号配色；想直接看效果就选一个整篇模板',
        onboardStep3: '点「复制到公众号」，去后台 Ctrl+V',
        onboardTip: '不需要账号、不需要 AppSecret——它只管把样式带进编辑器。',
        onboardStart: '先载入示例',
        onboardBlank: '从空白开始',
        onboardPick: '或者挑一个整篇模板：',
        onboardDismiss: '不再显示',
        helpTips: [
          '为什么复制能带样式：微信编辑器只开放几个按钮，但渲染端接受完整内联样式。',
          '图片：外链图片贴不进去，需要先在公众号「素材库」上传，再在正文里插入。',
          '代码块：微信对 pre 支持一般，长代码建议转成图片或表格。',
          '结构体检：底部会提示段落过长、加粗过多这类问题。',
          '去 AI 味：只标出特征，不改写；改写交给对话里的 Agent。',
          '草稿会自动保存，重启 DSH 后还在；「更多」里可以导出/导入备份。',
          '按 Esc 或右上角「关闭」回到对话。',
        ],
      },
      en: {
        nav: 'WeChat typeset',
        title: 'WeChat typesetting',
        subtitle: 'Markdown → fully inline-styled rich text, ready to paste',
        theme: 'Theme',
        template: 'Template',
        templateNone: 'Pick…',
        size: 'Size',
        palette: 'Number colors',
        more: 'More',
        export: 'Export backup',
        import: 'Import backup',
        reset: 'Clear draft',
        rail: 'Elements',
        railHide: 'Hide elements',
        editor: 'Draft',
        preview: 'Preview (677px)',
        placeholder: 'Paste Markdown here, or use “Import .md / .html”.',
        importMd: 'Import .md',
        importHtml: 'Import .html',
        sample: 'Sample',
        clear: 'Clear',
        copy: 'Copy to WeChat',
        copied: 'Copied · paste into the editor',
        copyFailed: 'Copy failed — select the preview manually',
        copyTip: 'Paste into the WeChat editor. Images must be uploaded to the account’s material library first.',
        chars: 'chars',
        bytes: 'size',
        issues: 'Checks',
        noIssues: 'No compatibility issues found',
        issueCount: (n) => `${n} thing(s) to look at`,
        saving: 'Saving…',
        saved: 'Saved',
        close: 'Close',
        closeHint: 'Back to the conversation (Esc)',
        decoDivider: 'Divider (auto side lines)',
        communityTip: 'Plugin WeChat group —',
        communityLink: 'view QR code ↗',
        emptyTitle: 'Write left, preview right',
        empty: 'Paste or write Markdown — the right side previews the result live',
        weekLabels: 'M,T,W,T,F,S,S',
        elementsLib: 'Elements',
        locate: 'Locate',
        quotaFull: 'Storage full — changes not saved',
        imageStored: 'Image saved locally (preview only); upload it to the WeChat media library before publishing',
        imageTooLarge: 'Image is larger than 3 MB',
        imageFailed: 'Failed to store the image',
        imgPanel: 'Images',
        hdButton: 'Headings',
        hdCustomPick: 'Custom SVG',
        hdCustomEmpty: '(none uploaded yet)',
        hdCustomUpload: 'Upload a new SVG',
        hdCustomUploadBtn: 'Choose file',
        hdSvgAdded: 'Added to the library and selected',
        hdSvgBad: 'Could not read that SVG',
        hdJsonTitle: 'Import / export recipe (JSON)',
        hdExport: 'Copy current config',
        hdExported: 'Config JSON copied',
        hdImportHint: 'Paste an hdeco JSON here → import into the draft',
        hdImportBtn: 'Import and apply',
        hdImported: 'Config imported into the draft',
        hdImportEmpty: 'Paste some JSON first',
        hdImportBad: 'Invalid JSON (needs a levels field)',
        hdTitle: 'Heading decoration',
        hdLevels: 'Applied to',
        hdPreset: 'Recipe',
        hdShape: 'Right ornament',
        hdWidth: 'Ornament width',
        hdFront: 'Float above the title',
        hdOffsetX: 'Offset X',
        hdOffsetY: 'Offset Y',
        hdPreview: 'Live preview',
        hdApply: 'Apply to draft',
        hdInline: 'Only this heading',
        hdApplied: 'Heading decoration written',
        hdNoHeading: (lv) => `Saved, but the draft has no ${lv} heading yet — that's why nothing changed`,
        hdSingleTitle: 'Or: restyle just one heading',
        hdSinglePick: 'Add headings first…',
        hdOneApply: 'Apply to this heading only',
        hdOneApplied: (txt) => `Only "${txt}" changed`,
        hdPickHeading: 'Pick a heading first',
        hdInlineApplied: 'Per-heading marker inserted',
        imgPanelTitle: 'Local images',
        imgPanelHint: (n, size) => `${n} image(s) stored, ${size}. They only render in the preview — upload them to the WeChat media library before publishing.`,
        imgOpenDir: 'Open folder',
        imgNoneInDoc: 'No local images in the draft yet',
        imgStoredTitle: 'Stored images',
        imgEmpty: 'Nothing stored yet — paste a screenshot into the editor.',
        imgInsert: 'Insert',
        imgReplaceTitle: 'Replace local images with media-library URLs (mmbiz.qpic.cn)',
        imgReplaceApply: 'Replace all',
        imgReplaceEmpty: 'No URL filled in',
        imgReplaced: (n) => `Replaced ${n} image link(s)`,
        imgWarnTitle: 'The draft uses local images',
        imgWarnBody: (n) => `${n} image(s) live on this machine and will break once pasted into WeChat.\nUpload them to the media library, then use the Images panel to replace the links.`,
        imgWarnGo: 'Fix images',
        copyAnyway: 'Copy anyway',
        imgDeleteConfirm: (name) => `Delete local image “${name}”? References to it will break.`,
        imgDeleteFailed: 'Delete failed',
        imgOpenFailed: 'Could not open the folder',
        quotaHint: 'Local storage is full. Export a backup and delete some drafts.',
        saveFailed: 'Save failed',
        importBackupTitle: 'Importing a backup overwrites everything',
        importBackupBody: 'All drafts, palettes, voice profiles and custom decorations will be replaced. A local snapshot is saved first.',
        importBackupOk: 'Import',
        importBackupHint: 'Snapshot key: dsh-wechat-typeset.drafts.v1.bak.<timestamp>',
        importBackupWrongApp: 'That file is not a backup of this plugin',
        clearDraft: 'Clear draft',
        clearDraftConfirm: 'Clear the current draft? Its content is deleted and cannot be undone.',
        tooLong: 'Over 200k characters — preview paused (copy and export still work).',
        draft: 'Draft',
        schedule: 'Schedule',
        scheduleHint: 'Drag a draft into a day cell to schedule it; double-click a chip to clear.',
        scheduleChipHint: 'Drag to reschedule, double-click to clear',
        unscheduled: 'Unscheduled',
        allScheduled: 'All scheduled',
        prevMonth: 'Previous month',
        nextMonth: 'Next month',
        today: 'This month',
        draftWord: 'Draft',
        draftNew: 'New draft',
        draftManage: 'Manage drafts',
        draftManageHint: 'Double-click a name to rename; click to switch; × deletes it for good.',
        draftRenameHint: 'Double-click to rename',
        draftRename: 'Rename',
        draftDeleteConfirm: (name) => `Delete “${name}”? Its content goes with it.`,
        removeConfirm: 'Remove this decoration? Text already inserted is unaffected.',
        style: 'Voice',
        motion: 'Motion',
        motionTitle: 'Dynamic SVG',
        motionMode: 'Mode',
        motionStatic: 'Static (strip animation)',
        motionAuto: 'Play once (ignores the source loop setting)',
        motionLoop: 'Play + loop (recommended)',
        motionUpload: 'Import SVG',
        motionInsert: 'Insert',
        motionCopy: 'Copy code',
        motionEmpty: 'No motion yet. Import an SVG with SMIL animation.',
        motionHint: 'WeChat supports SVG animation, but the rich-text copy path always drops it. Use “Copy code” and paste via the steps below.',
        motionF12: 'Delivery: open the WeChat editor, press F12, pick Edit as HTML on the placeholder, replace it with the copied code, blur, save, then reload and verify animateTransform survives.',
        motionCopied: 'Motion code copied',
        motionAdded: 'Motion imported',
        motionBadFile: 'That is not a valid SVG file',
        motionDeleteConfirm: (name) => `Delete motion “${name}”?`,
        styleTitle: 'Voice fingerprint',
        styleLearn: 'Learn a sample',
        styleHint: 'Import 1–5 articles you wrote (.md / .txt). Only explainable metrics are measured: sentence and paragraph length, pronouns, habitual words, punctuation density, opening and closing habits.',
        styleEmpty: 'No profile yet. Import one or two of your own articles.',
        styleUse: 'Build rewrite prompt',
        styleProfile: 'Profile',
        styleProfileTitle: 'Voice profile (Markdown)',
        styleCopied: 'Profile copied',
        styleRenameHint: 'Double-click to rename',
        clipTitle: 'Import from clipboard',
        clipHint: 'Cancel keeps the draft; × or the backdrop cancels the import.',
        clipDone: 'Imported from clipboard',
        styleFromDraft: 'Use current draft',
        styleLearnHint: 'Upload sample articles',
        styleLinkHint: 'Paste a WeChat article link (mp.weixin.qq.com)',
        styleLinkRead: 'Fetch',
        styleSentences: 'sentences',
        styleAvg: 'avg',
        styleChars: 'chars/sentence',
        syncOn: 'Sync scroll: on',
        syncOff: 'Sync scroll: off',
        templateDefault: 'Default look',
        undo: 'Undo',
        undoHint: 'Undo (Ctrl+Z)',
        redoHint: 'Redo (Ctrl+Shift+Z)',
        customDecos: 'Custom decorations',
        customPalette: 'Custom palette',
        customPaletteHint: 'Pick with the system color picker or type #rrggbb / rgb(r,g,b). Used by @1–@6 and @auto.',
        reset: 'Reset',
        uploadSvg: 'Upload SVG',
        uploadSvgHint: 'Any SVG downloaded from the web; <script> is stripped, size is fitted, {main} / {line} become theme colors.',
        decoBlock: 'Block (own line)',
        decoInline: 'Inline (follows text)',
        remove: 'Remove',
        pasteClipboard: 'Read clipboard',
        pasteHint: 'Bring copied conversation text straight in',
        exportHtml: 'Export HTML',
        help: 'Help',
        helpLabel: 'Guide',
        helpTitle: 'Three-minute start',
        aiTitle: 'Remove AI tone',
        aiNote: 'Deterministic rule matches — for reference only, no need to fix every one.',
        importFile: 'Import',
        importHtmlHint: 'HTML import keeps text structure only — inline styles cannot be expressed in Markdown. To keep the styling, open the HTML in a browser and use its copy button.',
        docxFailed: 'Could not read that Word file — make sure it is .docx (not .doc)',
        docxImported: (h, p) => `Word imported: ${h} heading(s), ${p} paragraph(s)`,
        importHint: 'Supports .md / .html / .txt; format is detected by extension',
        replaceDraft: 'Replace',
        appendText: 'Append',
        templateConfirmTitle: 'Replace the draft?',
        templateConfirmBody: 'Loading a whole-article template replaces your draft with its sample text.',
        templateConfirmHint: 'Export a backup first if you want to keep the current draft.',
        copyRiskTitle: 'Size may exceed the limit',
        styleLinkConflictTitle: 'The draft is not empty',
        styleLinkConflictBody: 'Characters in the fetched article vs. the draft: ',
        aiClean: 'No obvious AI tells',
        aiCount: (n) => `${n} AI tell(s)`,
        imgHint: (n) => `${n} image(s): upload to the material library first`,
        snippets: 'Snippets',
        decos: 'Decorations',
        onboardTitle: 'Three steps',
        onboardStep1: 'Paste or write Markdown on the left (or import .md / .html)',
        onboardStep2: 'Pick a theme, size and number palette; or load a full template',
        onboardStep3: 'Hit “Copy to WeChat”, then paste into the editor',
        onboardTip: 'No account, no AppSecret — it only carries styles into the editor.',
        onboardStart: 'Load the sample',
        onboardBlank: 'Start blank',
        onboardPick: 'Or pick a full template:',
        onboardDismiss: 'Don’t show again',
        helpTips: [
          'Why copying keeps styles: the editor exposes few buttons, but rendering accepts full inline CSS.',
          'Images: external links cannot be pasted; upload them to the material library first.',
          'Code blocks: WeChat handles <pre> poorly; consider an image or a table.',
          'Checks: the footer flags long paragraphs and too much bold.',
          'AI smell: only flags traits; rewriting is left to the agent.',
          'Drafts are saved locally; “More” exports and imports a backup.',
          'Press Esc or “Close” to return to the conversation.',
        ],
      },
    }

    function currentLang() {
      return typeof navigator !== 'undefined' && /^zh/i.test(navigator.language || '') ? 'zh' : 'en'
    }

    // 文案值可以是函数（带插值）。必须支持多参数：
    // 只接一个 params 时，t('imgPanelHint', n, size) 的第二个值会被丢掉，界面就显示 undefined。
    function fallbackT(key, ...args) {
      const dict = DICT[currentLang()]
      const value = dict[key] ?? DICT.en[key] ?? key
      return typeof value === 'function' ? value(...args) : value
    }

    function translator(props) {
      const fromHost = props && typeof props.t === 'function' ? props.t : null
      return (key, ...args) => {
        if (fromHost) {
          try {
            const v = fromHost(key, ...args)
            if (v && v !== key) return v
          } catch {
            /* 退回本地字典 */
          }
        }
        return fallbackT(key, ...args)
      }
    }

    // ---------------------------------------------------------------- 主题 / 渲染 / 体检
    function paletteList(custom) {
      try {
        const palettes = vendor.themes.palettes || {}
        const order = vendor.themes.paletteOrder || Object.keys(palettes)
        const list = order
          .map((id) => {
            const item = palettes[id]
            return item ? { id, name: item.name || id, colors: item.colors || [] } : null
          })
          .filter(Boolean)
        // 自定义配色排在最后，id 固定为 custom
        if (Array.isArray(custom) && custom.length) {
          list.push({ id: 'custom', name: currentLang() === 'zh' ? '自定义' : 'Custom', colors: custom.slice() })
        }
        return list
      } catch {
        return []
      }
    }

    /**
     * 照抄项目本体的 currentTheme()：深拷贝主题 → 改字号 → 挂序号配色。
     * 直接改主题模板里的 font-size，比事后替换渲染结果干净。
     */
    function buildTheme(options) {
      const { themeId, size, paletteId, template, customPalette } = options
      let th
      if (template) {
        try {
          th = vendor.themes.resolve(template.base, template.override)
        } catch {
          th = null
        }
      }
      if (!th) {
        try {
          th = vendor.themes.get(themeId)
        } catch {
          th = vendor.themes.get('morandi')
        }
      }
      th = JSON.parse(JSON.stringify(th))
      if (size && size !== 15) {
        const s = `${size}px`
        for (const key of ['page', 'p', 'li']) {
          if (typeof th[key] === 'string') th[key] = th[key].replace(/font-size:\s*\d+px/, `font-size:${s}`)
        }
      }
      const palettes = paletteList(customPalette)
      const palette =
        (paletteId === 'custom' && Array.isArray(customPalette) && customPalette.length
          ? { colors: customPalette }
          : null) ||
        palettes.find((item) => item.id === paletteId) ||
        palettes[0]
      th.palette = palette ? palette.colors.slice() : []
      return th
    }

    /**
     * 预览 / 剪贴板前的清洗。
     *
     * 用 DOM 解析 + 标签/属性白名单，而不是正则——正则版本可被 `<svg/onload=>`、
     * 未闭合 `<iframe srcdoc>`、实体编码的 `javascript:` 绕过，且会误删正文里的
     * 文本节点（把代码示例改坏）。白名单之外的元素整体丢弃，属性逐个校验。
     */
    // 注意：HTML 解析器会把 SVG 标签名小写化（animateTransform → animatetransform），
    // 所以这份白名单必须按小写比较，否则动画元素会被当成未知标签整段删除。
    const ALLOWED_TAGS = new Set([
      'p', 'br', 'hr', 'div', 'section', 'span', 'strong', 'b', 'em', 'i', 'u', 's', 'del', 'ins',
      'sub', 'sup', 'small', 'code', 'pre', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
      'ul', 'ol', 'li', 'a', 'img', 'figure', 'figcaption', 'table', 'thead', 'tbody', 'tfoot',
      'tr', 'th', 'td', 'caption', 'colgroup', 'col', 'mark', 'dl', 'dt', 'dd',
      'svg', 'g', 'defs', 'path', 'circle', 'ellipse', 'rect', 'line', 'polyline', 'polygon', 'use',
      'animate', 'animatetransform', 'animatemotion', 'set',
      'lineargradient', 'radialgradient', 'clippath', 'textpath', 'marker', 'pattern', 'symbol',
      'text', 'tspan', 'linearGradient', 'radialGradient', 'stop', 'clipPath', 'mask', 'title', 'desc',
    ])
    const ALLOWED_ATTRS = new Set([
      'style', 'href', 'src', 'alt', 'title', 'width', 'height', 'viewBox', 'preserveAspectRatio',
      'd', 'fill', 'fill-rule', 'clip-rule', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin',
      'stroke-dasharray', 'stroke-opacity', 'fill-opacity', 'opacity', 'transform',
      'x', 'y', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'ry', 'points', 'dx', 'dy',
      'offset', 'stop-color', 'stop-opacity', 'gradientUnits', 'gradientTransform',
      'colspan', 'rowspan', 'align', 'valign', 'role', 'aria-label', 'aria-hidden',
      'id', 'data-b', 'xmlns', 'xmlns:xlink', 'xlink:href', 'clip-path', 'mask', 'letter-spacing',
      // SMIL：微信支持这套动画，必须放行这些属性，否则动画会变成死的静态标签
      'attributeName', 'attributeType', 'from', 'to', 'values', 'dur', 'begin', 'end',
      'repeatCount', 'repeatDur', 'calcMode', 'keyTimes', 'keySplines', 'keyPoints',
      'additive', 'accumulate', 'restart', 'by', 'rotate', 'path', 'type', 'mode',
      'attributename', 'attributetype', 'keytimes', 'keysplines', 'keypoints',
      'repeatcount', 'repeatdur', 'calcmode',
    ])
    // 允许 http(s)/mailto/tel/锚点，以及同源相对路径（本机图片路由）；
    // 必须挡住 //evil.com 这种协议相对地址。
    const SAFE_URL = /^(https?:|mailto:|tel:|#|\/(?!\/))/i
    const ALLOWED_TAG_SET = new Set(Array.from(ALLOWED_TAGS, (t) => String(t).toLowerCase()))
    const ALLOWED_ATTR_SET = new Set(Array.from(ALLOWED_ATTRS, (a) => String(a).toLowerCase()))

    function sanitizeHtml(html) {
      const raw = String(html || '')
      // Node 侧（构建 / 冒烟）没有 DOM：原样返回，不阻断测试
      if (typeof DOMParser === 'undefined') return raw
      try {
        const doc = new DOMParser().parseFromString(`<!doctype html><body>${raw}</body>`, 'text/html')
        const walk = (node) => {
          for (const child of Array.from(node.children || [])) {
            const tag = String(child.tagName || '').toLowerCase()
            if (!ALLOWED_TAG_SET.has(tag)) {
              child.remove()
              continue
            }
            // SMIL 可以改任意属性：禁止把 href / xlink:href 当动画目标
            if (tag === 'set' || tag === 'animate' || tag === 'animatetransform' || tag === 'animatemotion') {
              const target = String(child.getAttribute('attributeName') || '').toLowerCase()
              if (target === 'href' || target === 'xlink:href') {
                child.remove()
                continue
              }
            }
            for (const attr of Array.from(child.attributes || [])) {
              const name = String(attr.name || '').toLowerCase()
              const value = String(attr.value || '')
              // 事件属性、srcdoc、style 里的外链一律清掉
              if (name.startsWith('on') || name === 'srcdoc') {
                child.removeAttribute(attr.name)
                continue
              }
              if (!ALLOWED_ATTR_SET.has(name)) {
                child.removeAttribute(attr.name)
                continue
              }
              if ((name === 'href' || name === 'src' || name === 'xlink:href') && !SAFE_URL.test(value.trim())) {
                child.removeAttribute(attr.name)
                continue
              }
              if (name === 'style' && /(url\s*\(|expression\s*\(|@import|behavior\s*:)/i.test(value)) {
                child.removeAttribute(attr.name)
              }
            }
            walk(child)
          }
        }
        walk(doc.body)
        return doc.body.innerHTML
      } catch (error) {
        console.error('[dsh-wechat-tool] 清洗失败，回退为原文：', error)
        return raw
      }
    }

    function renderArticle(markdown, theme) {
      try {
        const html = vendor.render.render(markdown || '', theme, {})
        let issues = []
        try {
          const result = vendor.checker.check(html)
          issues = Array.isArray(result?.issues) ? result.issues : []
        } catch {
          issues = []
        }
        return { html: sanitizeHtml(html), issues, error: '' }
      } catch (error) {
        return { html: '', issues: [], error: error instanceof Error ? error.message : String(error) }
      }
    }

    function measureOf(html) {
      try {
        return vendor.checker.measure(html)
      } catch {
        return { bytes: 0, limit: 10 * 1024 * 1024, ratio: 0, risk: 'ok', svg: {}, img: {}, text: {}, style: {}, top: [] }
      }
    }

    /** 悬停时看得到的体积明细：总量、四类分项、偏大块及其在正文中的位置。 */
    function volumeDetail(volume, t) {
      try {
        const fmt = vendor.checker.formatBytes
        const zh = currentLang() === 'zh'
        const svg = volume.svg || {}
        const img = volume.img || {}
        const lines = [
          `${zh ? '总量' : 'total'} ${fmt(volume.bytes)} / ${fmt(volume.limit)} · ${Math.round(volume.ratio * 100)}%`,
          `${zh ? '装饰 SVG' : 'decor SVG'} ${fmt(svg.bytes || 0)}（${svg.count || 0} ${zh ? '块，最大' : 'blocks, max'} ${fmt(svg.max || 0)}）`,
          `${zh ? '图片' : 'images'} ${img.count || 0} ${zh ? '张' : ''} ${fmt(img.bytes || 0)}`,
          `${zh ? '正文' : 'text'} ${fmt(volume.text?.bytes || 0)}`,
          `${zh ? '标签样式' : 'styles'} ${fmt(volume.style?.bytes || 0)}`,
        ]
        const top = (volume.top || []).filter((block) => block.bytes > 32 * 1024).slice(0, 4)
        if (top.length) {
          lines.push('')
          lines.push(zh ? `偏大 ${top.length} 块（单块 32 KB 标黄 / 128 KB 标红）：` : `${top.length} oversized block(s):`)
          for (const block of top) {
            lines.push(`  第 ${block.no} 块 ${fmt(block.bytes)} · ${zh ? '正文' : 'at'} ${Math.round((block.at || 0) * 100)}% ${zh ? '处' : ''}`)
          }
        }
        return lines.join('\n')
      } catch {
        return ''
      }
    }

    function aiSmell(markdown) {
      const text = markdown || ''
      if (!text.trim()) return []
      const found = []
      for (const rule of AI_RULES) {
        rule.re.lastIndex = 0
        const hits = []
        let match = rule.re.exec(text)
        while (match && hits.length < 200) {
          hits.push({ index: match.index, text: match[0] })
          match = rule.re.exec(text)
        }
        if (!hits.length) continue
        if (rule.threshold && hits.length <= rule.threshold) continue
        const first = hits[0]
        found.push({
          id: rule.id,
          label: pick(rule.label),
          hint: pick(rule.hint),
          count: hits.length,
          index: first.index,
          length: first.text.length,
          sample: first.text.slice(0, 40),
        })
      }
      const paragraphs = text
        .split(/\n{2,}/)
        .map((p) => p.trim())
        .filter((p) => p.length > 30 && !/^[#>\-|]/.test(p))
      if (paragraphs.length >= 4) {
        const lens = paragraphs.map((p) => p.length)
        const mean = lens.reduce((a, b) => a + b, 0) / lens.length
        const sd = Math.sqrt(lens.reduce((a, b) => a + (b - mean) ** 2, 0) / lens.length)
        if (mean > 0 && sd / mean < 0.25) {
          found.push({ id: 'even', label: '每段长度太整齐', hint: '把一段拆短、把一段写长', count: paragraphs.length })
        }
      }
      return found
    }

    function countImages(markdown) {
      return ((markdown || '').match(/!\[[^\]]*\]\([^)]+\)/g) || []).length
    }

    function templateList() {
      try {
        return Array.isArray(vendor.templates?.list) ? vendor.templates.list : []
      } catch {
        return []
      }
    }

    function templateMarkdown(tpl) {
      if (!tpl) return ''
      if (Array.isArray(tpl.md)) return tpl.md.join('\n')
      return typeof tpl.md === 'string' ? tpl.md : ''
    }

    function decorationList() {
      try {
        const map = vendor.decorations?.map || {}
        const order = vendor.decorations?.order || Object.keys(map)
        return order
          .map((id) => ({ id, name: (map[id] && (map[id].name || map[id].label)) || id }))
          .filter(Boolean)
      } catch {
        return []
      }
    }

    // ---------------------------------------------------------------- 剪贴板
    async function copyRichText(html, plain) {
      const richBlob = new Blob([html], { type: 'text/html' })
      const plainBlob = new Blob([plain], { type: 'text/plain' })
      if (typeof ClipboardItem !== 'undefined' && navigator.clipboard?.write) {
        try {
          await navigator.clipboard.write([
            new ClipboardItem({ 'text/html': richBlob, 'text/plain': plainBlob }),
          ])
          return true
        } catch {
          /* 落到下面的兜底 */
        }
      }
      const holder = document.createElement('div')
      holder.setAttribute('contenteditable', 'true')
      holder.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0;pointer-events:none;white-space:pre-wrap;'
      holder.innerHTML = html
      document.body.appendChild(holder)
      try {
        const range = document.createRange()
        range.selectNodeContents(holder)
        const selection = window.getSelection()
        selection.removeAllRanges()
        selection.addRange(range)
        return document.execCommand('copy')
      } finally {
        holder.remove()
        window.getSelection()?.removeAllRanges()
      }
    }

    /** 宿主 layout 服务：用来把面板关掉、回到对话。 */
    let layoutApi = null

    /** 颜色解析：支持 #rgb / #rrggbb / rgb(r,g,b)，返回标准的 #rrggbb。 */
    function parseColor(input) {
      const value = String(input || '').trim()
      const hex = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(value)
      if (hex) {
        let body = hex[1]
        if (body.length === 3) body = body.split('').map((ch) => ch + ch).join('')
        return `#${body.toLowerCase()}`
      }
      const rgb = /^rgba?\s*\(?\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})/i.exec(value)
      if (rgb) {
        const parts = [rgb[1], rgb[2], rgb[3]].map((n) => Math.max(0, Math.min(255, Number(n))))
        return `#${parts.map((n) => n.toString(16).padStart(2, '0')).join('')}`
      }
      return null
    }

    /** 本地日期键：YYYY-MM-DD（按本机时区，避免 toISOString 的 UTC 偏一天）。 */
    function dateKey(date) {
      const d = date instanceof Date ? date : new Date(date)
      const pad = (n) => String(n).padStart(2, '0')
      return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
    }

    /** 多文稿：存 localStorage，结构 { activeId, items: [{id,name,markdown,updatedAt}] }。 */
    // v1：单键存全部草稿（旧版，保留作迁移来源与备份）
    const DRAFTS_KEY = 'dsh-wechat-typeset.drafts.v1'
    // v2：索引 + 每篇一个键。避免"改一个字重写 30MB 单体键"，也避免超配额一次性写失败
    const DRAFTS_INDEX_KEY = 'dsh-wechat-typeset.drafts.v2.index'
    const DRAFT_KEY_PREFIX = 'dsh-wechat-typeset.draft.v2.'
    /** 已写入 localStorage 的正文，用于增量写（只写改动的那几篇） */
    const savedContent = new Map()

    function normalizeDraft(item) {
      return {
        id: String(item.id),
        name: String(item.name || '文稿').slice(0, 40),
        markdown: typeof item.markdown === 'string' ? item.markdown : '',
        updatedAt: typeof item.updatedAt === 'number' ? item.updatedAt : Date.now(),
        date: typeof item.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(item.date) ? item.date : '',
      }
    }

    function readShards() {
      const raw = window.localStorage ? window.localStorage.getItem(DRAFTS_INDEX_KEY) : null
      if (!raw) return null
      const index = JSON.parse(raw)
      if (!index || !Array.isArray(index.items)) return null
      const items = index.items
        .filter((meta) => meta && typeof meta.id === 'string')
        .slice(0, 40)
        .map((meta) => {
          const body = window.localStorage.getItem(DRAFT_KEY_PREFIX + meta.id)
          const markdown = typeof body === 'string' ? body : ''
          savedContent.set(meta.id, markdown)
          return normalizeDraft({ ...meta, markdown })
        })
      const activeId = items.some((item) => item.id === index.activeId) ? index.activeId : items[0] ? items[0].id : ''
      return { activeId, items }
    }

    function loadDrafts() {
      try {
        const sharded = readShards()
        if (sharded) return sharded
      } catch (error) {
        console.error('[dsh-wechat-tool] 分片草稿读取失败：', error)
      }
      // 迁移 v1 单键数据（保留原键不删，作为一次免费备份）
      try {
        const raw = window.localStorage ? window.localStorage.getItem(DRAFTS_KEY) : null
        const data = raw ? JSON.parse(raw) : null
        if (data && Array.isArray(data.items)) {
          const items = data.items.filter((item) => item && typeof item.id === 'string').slice(0, 40).map(normalizeDraft)
          const activeId = items.some((item) => item.id === data.activeId) ? data.activeId : items[0] ? items[0].id : ''
          const migrated = { activeId, items }
          saveDrafts(migrated)
          return migrated
        }
      } catch (error) {
        console.error('[dsh-wechat-tool] v1 草稿迁移失败：', error)
      }
      return { activeId: '', items: [] }
    }

    /** 只写改动过的那几篇正文 + 一份索引；返回是否全部写成功。 */
    function saveDrafts(data) {
      try {
        if (!window.localStorage) return true
        const items = (data.items || []).slice(0, 40)
        for (const item of items) {
          if (savedContent.get(item.id) === item.markdown) continue
          window.localStorage.setItem(DRAFT_KEY_PREFIX + item.id, item.markdown)
          savedContent.set(item.id, item.markdown)
        }
        for (const id of Array.from(savedContent.keys())) {
          if (items.some((item) => item.id === id)) continue
          window.localStorage.removeItem(DRAFT_KEY_PREFIX + id)
          savedContent.delete(id)
        }
        window.localStorage.setItem(
          DRAFTS_INDEX_KEY,
          JSON.stringify({
            activeId: data.activeId || '',
            items: items.map((item) => ({ id: item.id, name: item.name, updatedAt: item.updatedAt, date: item.date || '' })),
          }),
        )
        return true
      } catch (error) {
        console.error('[dsh-wechat-tool] 草稿写入失败：', error)
        return false
      }
    }

    function newDraftId() {
      return `d${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`
    }

    /** 自定义配色：存 localStorage，最多 6 个颜色。 */
    const PALETTE_KEY = 'dsh-wechat-typeset.palette.v1'
    const PALETTE_DEFAULT = ['#f4917f', '#e8c86a', '#86c48f', '#7fb2dd']

    function loadCustomPalette() {
      try {
        const raw = window.localStorage ? window.localStorage.getItem(PALETTE_KEY) : null
        const list = raw ? JSON.parse(raw) : null
        if (Array.isArray(list) && list.length) {
          const clean = list.map((c) => parseColor(c)).filter(Boolean).slice(0, 6)
          if (clean.length) return clean
        }
      } catch {
        /* 落回默认 */
      }
      return PALETTE_DEFAULT.slice()
    }

    function saveCustomPalette(list) {
      try {
        if (window.localStorage) window.localStorage.setItem(PALETTE_KEY, JSON.stringify(list.slice(0, 6)))
      } catch {
        /* 存不下不影响使用 */
      }
    }

    /* ------------------------------------------------------------------
     * 动态 SVG：存储、归一化、三档模式
     * 依据实测结论（微信支持 SMIL，但粘贴必然丢动画、且剥离 defs/滤镜/渐变）：
     *   static    剥掉全部动画，只留图形
     *   auto      保留源时间轴，begin 统一改成 0s
     *   auto+loop 在 auto 基础上给缺 repeatCount 的动画补 indefinite
     * ------------------------------------------------------------------ */
    const MOTION_KEY = 'dsh-wechat-typeset.motion.v1'
    const MOTION_LIMIT = 12

    function loadMotions() {
      try {
        const raw = window.localStorage ? window.localStorage.getItem(MOTION_KEY) : null
        const list = raw ? JSON.parse(raw) : []
        return Array.isArray(list) ? list.slice(0, MOTION_LIMIT) : []
      } catch {
        return []
      }
    }

    function saveMotions(list) {
      try {
        if (window.localStorage) window.localStorage.setItem(MOTION_KEY, JSON.stringify(list.slice(0, MOTION_LIMIT)))
        return true
      } catch (error) {
        console.error('[dsh-wechat-tool] 动效写入失败：', error)
        return false
      }
    }

    /** 把渐变换成中间色标：微信会剥掉 url(#…)，写 none 会让整块图形消失 */
    function flattenGradients(svg) {
      const stops = {}
      const gradRe = /<(linearGradient|radialGradient)[^>]*id=["']([^"']+)["'][^>]*>([\s\S]*?)<\/\1>/gi
      let m
      while ((m = gradRe.exec(svg)) !== null) {
        const colors = []
        const stopRe = /stop-color=["']([^"']+)["']/gi
        let st
        while ((st = stopRe.exec(m[3])) !== null) colors.push(st[1])
        if (colors.length) stops[m[2]] = colors[Math.floor(colors.length / 2)]
      }
      let out = svg.replace(/url\(\s*#([^)\s]+)\s*\)/gi, (all, id) => stops[id] || '#9aa3ad')
      return out
    }

    /** 把 <style> 里的 .cls{fill:…} 内联到元素上，再删掉 style/class（设计工具导出物常见） */
    function inlineClassStyles(svg) {
      const rules = {}
      let out = svg
      out = out.replace(/<style[^>]*>([\s\S]*?)<\/style>/gi, (all, css) => {
        const ruleRe = /\.([\w-]+)\s*\{([^}]*)\}/g
        let r
        while ((r = ruleRe.exec(css)) !== null) {
          const decls = {}
          r[2].split(';').forEach((d) => {
            const i = d.indexOf(':')
            if (i > 0) decls[d.slice(0, i).trim()] = d.slice(i + 1).trim()
          })
          rules[r[1]] = decls
        }
        return ''
      })
      if (Object.keys(rules).length) {
        out = out.replace(/<([a-zA-Z]+)([^>]*\bclass=["']([^"']+)["'][^>]*)>/g, (all, tag, attrs, cls) => {
          const decls = rules[String(cls).trim()]
          if (!decls) return all
          let extra = ''
          Object.keys(decls).forEach((k) => {
            if (new RegExp('\\b' + k + '=', 'i').test(attrs)) return
            if (k === 'fill' || k === 'stroke' || k === 'fill-opacity' || k === 'stroke-width') extra += ' ' + k + '="' + decls[k] + '"'
          })
          return '<' + tag + attrs + extra + '>'
        })
      }
      return out
    }

    /** 归一化：去脚本/foreignObject/defs/id/class，渐变降级，按模式处理动画 */
    function normalizeMotion(raw, mode) {
      let svg = String(raw || '')
      const i = svg.indexOf('<svg')
      if (i > 0) svg = svg.slice(i)
      const j = svg.lastIndexOf('</svg>')
      if (j > 0) svg = svg.slice(0, j + 6)
      svg = svg.replace(/<script[\s\S]*?<\/script>/gi, '')
      svg = svg.replace(/<foreignObject[\s\S]*?<\/foreignObject>/gi, '')
      svg = svg.replace(/<filter[\s\S]*?<\/filter>/gi, '').replace(/<mask[\s\S]*?<\/mask>/gi, '')
      svg = inlineClassStyles(svg)
      svg = flattenGradients(svg)
      svg = svg.replace(/var\(\s*--[\w-]+\s*,\s*([^)]+)\)/g, '$1')
      svg = svg.replace(/<defs[\s\S]*?<\/defs>/gi, '')
      svg = svg.replace(/\s(?:id|class)=["'][^"']*["']/gi, '')

      if (mode === 'static') {
        svg = svg.replace(/<(animate|animateTransform|animateMotion|set)\b[^>]*\/>/gi, '')
        svg = svg.replace(/<(animate|animateTransform|animateMotion|set)\b[^>]*>[\s\S]*?<\/\1>/gi, '')
      } else {
        svg = svg.replace(/(<(?:animate|animateTransform|animateMotion|set)\b[^>]*?)\bbegin=["'][^"']*["']/gi, '$1begin="0s"')
        svg = svg.replace(/(<(?:animate|animateTransform|animateMotion|set)\b)(?![^>]*\bbegin=)/gi, '$1 begin="0s"')
        if (mode === 'auto') {
          // 「播放一遍」必须覆盖源设置：很多设计工具导出的 SVG 自带 indefinite
          svg = svg.replace(/\s+repeatCount=["'][^"']*["']/gi, '')
          svg = svg.replace(/\s+repeatDur=["'][^"']*["']/gi, '')
        }
        if (mode === 'auto+loop') {
          svg = svg.replace(/\s+repeatCount=["'][^"']*["']/gi, '')
          svg = svg.replace(/(<(?:animate|animateTransform|animateMotion)\b)(?![^>]*\brepeatCount=)/gi, '$1 repeatCount="indefinite"')
        }
      }

      // 根标签补尺寸与自适应
      svg = svg.replace(/<svg\b([^>]*)>/i, (all, attrs) => {
        let a = attrs
        if (!/\swidth=/.test(a)) a += ' width="600"'
        if (!/\sheight=/.test(a)) a += ' height="400"'
        if (!/viewBox=/i.test(a) && !/\swidth=|\sheight=/.test(attrs)) a += ' viewBox="0 0 600 400"'
        a = a.replace(/\sstyle=["'][^"']*["']/gi, '')
        a += ' style="display:block;width:100%;max-width:100%;height:auto;"'
        return '<svg' + a + '>'
      })
      return svg.trim()
    }

    /** 动效在正文里的包裹：必须套一层 section，直接放 span/leaf 里会被编辑器清洗 */
    function motionMarkup(item) {
      if (!item || !item.svg) return ''
      return (
        '<section style="margin:20px 0;text-align:center;">' +
        '<section style="display:inline-block;max-width:100%;line-height:0;">' +
        item.svg +
        '</section></section>'
      )
    }

    /** 文风档案：存在 localStorage（和 vendor 的自定义装饰同一处），可随备份导出。 */
    const STYLE_KEY = 'dsh-wechat-typeset.styles.v1'

    function loadStyles() {
      try {
        const raw = window.localStorage ? window.localStorage.getItem(STYLE_KEY) : null
        const list = raw ? JSON.parse(raw) : []
        return Array.isArray(list) ? list.slice(0, 12) : []
      } catch {
        return []
      }
    }

    function saveStyles(list) {
      try {
        if (window.localStorage) window.localStorage.setItem(STYLE_KEY, JSON.stringify(list.slice(0, 12)))
      } catch {
        /* 存不下就算了，不阻断 */
      }
    }

    /** 消息按钮与工作台之间的内存事件总线（同页模块，不依赖宿主）。 */
    const bus = {
      listeners: new Set(),
      on(fn) {
        this.listeners.add(fn)
        return () => this.listeners.delete(fn)
      },
      emit(payload) {
        for (const fn of this.listeners) {
          try {
            fn(payload)
          } catch (error) {
            console.error('[dsh-wechat-tool] 总线回调失败：', error)
          }
        }
      },
    }
    function closePanel() {
      try {
        if (layoutApi && typeof layoutApi.selectPanel === 'function') {
          layoutApi.selectPanel(null)
          return true
        }
      } catch (error) {
        console.error('[dsh-wechat-tool] 关闭面板失败：', error)
      }
      return false
    }

    // ---------------------------------------------------------------- 样式
    const CSS = `
/* 颜色全部走 DSH 语义 token，明暗主题由宿主负责；圆角与阴影沿用宿主规范。 */
.wt-root{--wt-border:var(--dsw-alias-border-l1,#0000000a);--wt-line:var(--dsw-alias-border-l2,#0000001a);
--wt-line-strong:var(--dsw-alias-border-l4,#0000001f);
--wt-ink:var(--dsw-alias-label-primary,#1f2328);--wt-muted:var(--dsw-alias-label-secondary,#667085);
--wt-faint:var(--dsw-alias-label-tertiary,#98a2b3);--wt-caption:var(--dsw-alias-label-caption,#98a2b3);
--wt-surface:var(--dsw-alias-bg-layer-2,#fff);--wt-canvas:var(--dsw-alias-bg-module-platform,#f7f8fa);
--wt-accent:var(--dsw-alias-brand-primary-new-colorprimary-new-color,var(--dsw-alias-brand-primary,#4d6bfe));
--wt-primary:var(--dsw-alias-brand-primary-new-color,#4d6bfe);
--wt-primary-hover:color-mix(in srgb,var(--wt-primary) 88%,#000);
--wt-on-primary:var(--dsw-alias-label-primary-inverted,#fff);
--wt-hover:var(--dsw-alias-interactive-bg-hover,rgba(0,0,0,.04));
--wt-active:var(--dsw-alias-interactive-bg-active,rgba(0,0,0,.07));
--wt-elev-soft:var(--dsw-elevation-soft,0 8px 24px -12px rgba(0,0,0,.22));
--wt-elev-prominent:var(--dsw-elevation-prominent,0 18px 48px -20px rgba(0,0,0,.35));
font-family:var(--dsw-font-family,-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif);
color-scheme:light dark;
position:relative;display:flex;flex-direction:column;width:100%;height:100%;min-height:320px;
background:var(--wt-canvas);color:var(--wt-ink);overflow:hidden}
.wt-head{flex:none;display:flex;align-items:center;gap:8px;padding:9px 14px;border-bottom:1px solid var(--wt-line);background:var(--wt-surface);flex-wrap:wrap}
.wt-name{font-size:14px;font-weight:650;letter-spacing:-.01em}
.wt-sub{font-size:11.5px;color:var(--wt-muted)}
.wt-spacer{flex:1;min-width:8px}
.wt-field{display:flex;align-items:center;gap:5px;font-size:12px;color:var(--wt-muted)}
.wt-dd{position:relative;display:inline-flex}
.wt-dd-btn{display:inline-flex;align-items:center;gap:6px;height:27px;max-width:170px;padding:0 8px;cursor:pointer;
border-radius:8px;border:1px solid var(--wt-line);background:var(--wt-surface);color:var(--wt-ink);font-size:12.5px;font:inherit;font-size:12.5px}
.wt-dd-btn:hover{background:var(--wt-hover);border-color:var(--wt-line-strong)}
.wt-dd-btn.is-open{border-color:var(--wt-accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--wt-accent) 14%,transparent)}
.wt-dd-label{max-width:132px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wt-dd-caret{flex:none;color:var(--wt-muted);transition:transform .16s ease}
.wt-dd-btn.is-open .wt-dd-caret{transform:rotate(180deg)}
.wt-dd-list{position:absolute;left:0;top:calc(100% + 5px);z-index:30;min-width:100%;max-height:240px;overflow:auto;
padding:4px;border-radius:10px;border:1px solid var(--wt-line);background:var(--wt-surface);
box-shadow:var(--wt-elev-soft),inset 0 0 0 .5px var(--wt-border)}
.wt-dd-item{display:block;width:100%;text-align:left;padding:6px 8px;border:0;border-radius:7px;background:transparent;
color:var(--wt-ink);font:inherit;font-size:12.5px;cursor:pointer;white-space:nowrap}
.wt-dd-item:hover{background:var(--wt-hover)}
.wt-dd-item.is-on{background:color-mix(in srgb,var(--wt-accent) 12%,transparent);color:var(--wt-accent);font-weight:600}
.wt-select{height:27px;max-width:160px;border-radius:8px;border:1px solid var(--wt-line);background:var(--wt-surface);
color:var(--wt-ink);font-size:12.5px;padding:0 6px;outline:none}
.wt-select:focus-visible{border-color:var(--wt-accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--wt-accent) 14%,transparent)}
.wt-btn{box-sizing:border-box;height:27px;padding:0 10px;border-radius:8px;border:1px solid var(--wt-line);
background:var(--wt-surface);color:var(--wt-ink);font-size:12.5px;cursor:pointer;white-space:nowrap}
.wt-btn:hover{background:var(--dsw-alias-interactive-bg-hover,rgba(0,0,0,.04))}
.wt-btn:active{background:var(--wt-active)}
.wt-btn:active{transform:translateY(1px)}
.wt-btn-icon{display:inline-flex;align-items:center;justify-content:center;width:27px;padding:0;color:var(--wt-muted)}
.wt-btn-icon:hover{color:var(--wt-ink)}
.wt-btn-icon:disabled{opacity:.4;cursor:not-allowed}
.wt-btn.wt-btn-primary{background:var(--wt-primary);border-color:transparent;color:#fff;font-weight:600}
.wt-btn.wt-btn-primary:hover,.wt-btn.wt-btn-primary:active{background:var(--wt-primary-hover);color:#fff;filter:none}
.wt-btn.wt-btn-primary:disabled{background:var(--wt-line);color:var(--wt-muted);cursor:not-allowed}
.wt-body{flex:1;min-height:0;display:flex}
.wt-pane{display:flex;flex-direction:column;min-width:0}
.wt-pane-rail{flex:none;width:212px;border-right:1px solid var(--wt-line);background:var(--wt-surface);overflow-y:auto;display:flex;flex-direction:column}
.wt-pane-rail > *{flex:none}
.wt-group.is-custom{order:1}
.wt-group.is-motion{order:2}
.wt-pane-editor{flex:1;border-right:1px solid var(--wt-line);background:var(--wt-surface);position:relative}
.wt-pane-preview{flex:none;width:717px;max-width:46%;background:var(--wt-canvas)}
.wt-pane-head{flex:none;display:flex;align-items:center;gap:7px;padding:7px 12px;border-bottom:1px solid var(--wt-border);
font-size:12px;color:var(--wt-muted)}
.wt-editor{flex:1;min-height:0;resize:none;border:0;outline:none;padding:16px 18px;background:transparent;color:var(--wt-ink);
font:13.5px/1.85 ui-monospace,SFMono-Regular,Menlo,Consolas,"PingFang SC",monospace;tab-size:2}
.wt-preview-scroll{flex:1;min-height:0;overflow:auto;padding:16px}
.wt-paper{background:#fff!important;width:677px;max-width:100%;margin:0 auto;background:var(--wt-surface);border:1px solid var(--wt-border);
border-radius:10px;padding:22px 26px;min-height:120px}
.wt-empty{color:var(--wt-muted);font-size:13px;text-align:center;padding:60px 0}
.wt-foot{flex:none;display:flex;align-items:center;gap:11px;flex-wrap:wrap;row-gap:4px;padding:6px 14px;border-top:1px solid var(--wt-line);
background:var(--wt-surface);font-size:12px;color:var(--wt-muted);overflow:hidden}
.wt-badge{display:inline-flex;align-items:center;gap:5px;white-space:nowrap;border-radius:999px}
.wt-dot{width:6px;height:6px;border-radius:50%;background:var(--dsw-alias-state-success,#12b76a)}
.wt-dot-warn{background:var(--dsw-alias-state-warn-primary,#f79009)}
.wt-dot-bad{background:var(--dsw-alias-state-error-primary,#f04438)}
.wt-issues{display:flex;gap:10px;flex-wrap:nowrap;overflow:hidden}
.wt-issue{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:280px}
.wt-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
/* 左侧元素库 */
.wt-group{border-bottom:1px solid var(--wt-border)}
.wt-group-head{width:100%;display:flex;align-items:center;gap:6px;padding:8px 12px;border:0;background:transparent;
color:var(--wt-ink);font-size:12.5px;font-weight:600;cursor:pointer;text-align:left}
.wt-group-head:hover{background:var(--dsw-alias-interactive-bg-hover,rgba(0,0,0,.04))}
.wt-caret{width:10px;color:var(--wt-muted);font-size:10px;flex:none}
.wt-group-name{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wt-group-icon{flex:none;display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;
border-radius:6px;background:var(--wt-hover);color:var(--wt-muted);transition:background .15s ease,color .15s ease}
.wt-group-icon.is-open{background:var(--wt-accent);color:#fff}
.wt-group-count{flex:none;min-width:20px;height:18px;padding:0 6px;border-radius:999px;
background:var(--wt-hover);color:var(--wt-muted);font-size:11px;font-weight:600;line-height:18px;text-align:center}
.wt-group-count.is-open{background:var(--wt-accent);color:#fff}
.wt-group-head.is-open .wt-group-name{color:var(--wt-ink)}
.wt-group-body{display:flex;flex-wrap:wrap;gap:5px;padding:0 10px 10px}
.wt-chip{border:1px solid var(--wt-line);background:var(--wt-surface);border-radius:7px;padding:4px 8px;
font-size:12px;color:var(--wt-ink);cursor:pointer;white-space:nowrap}
.wt-chip:hover{border-color:var(--wt-accent);color:var(--wt-accent)}
.wt-deco{display:inline-flex;align-items:center;justify-content:center;min-width:30px;height:26px;padding:0 6px;
border:1px solid var(--wt-line);border-radius:7px;background:var(--wt-surface);font-size:11px;cursor:pointer}
.wt-deco:hover{border-color:var(--wt-accent)}
/* 新手引导 */
.wt-onboard{padding:26px 28px;max-width:620px}
.wt-onboard h3{margin:0 0 6px;font-size:16px;font-weight:650}
.wt-onboard p{margin:0 0 14px;font-size:12.5px;color:var(--wt-muted);line-height:1.7}
.wt-steps{display:flex;flex-direction:column;gap:9px;margin:0 0 16px}
.wt-step{display:flex;gap:9px;align-items:flex-start;font-size:13px;line-height:1.6}
.wt-step-n{flex:none;width:20px;height:20px;border-radius:6px;background:color-mix(in srgb,var(--wt-accent) 12%,transparent);
color:var(--wt-accent);font-size:11.5px;font-weight:700;display:grid;place-items:center}
.wt-onboard-actions{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:16px}
.wt-tpl-list{display:flex;flex-wrap:wrap;gap:7px}
.wt-tpl{text-align:left;border:1px solid var(--wt-line);background:var(--wt-surface);border-radius:10px;
padding:7px 10px;cursor:pointer;max-width:190px}
.wt-tpl:hover{border-color:var(--wt-accent)}
.wt-tpl b{display:block;font-size:12.5px;font-weight:600}
.wt-tpl span{display:block;color:var(--wt-muted);font-size:11px;margin-top:2px;line-height:1.45}
.wt-help-foot{margin-top:10px;padding-top:8px;border-top:1px solid var(--wt-border)}
.wt-help-tip{font-size:12px;color:var(--wt-muted);margin-right:4px}
.wt-help-ver{margin-top:6px;font-size:11px;color:var(--wt-caption);letter-spacing:.3px}
.wt-help-link{font-size:12px;color:#4d6bfe;text-decoration:underline;text-underline-offset:2px;font-weight:600}
.wt-help-link:hover{text-decoration:underline}
.wt-help{position:absolute;right:12px;top:48px;z-index:5;width:min(340px, calc(100% - 24px));background:var(--wt-surface);
border:1px solid var(--wt-line);border-radius:12px;box-shadow:var(--wt-elev-soft);padding:13px 15px}
.wt-help h4{margin:0 0 7px;font-size:13px;font-weight:650}
.wt-help ol{margin:0;padding-left:17px;font-size:12.5px;line-height:1.7}
.wt-help li{margin-bottom:5px}
.wt-menu{position:absolute;right:12px;top:48px;z-index:40;background:var(--wt-surface,#fff);border:1px solid var(--wt-line-strong,rgba(16,24,40,.14));
border-radius:10px;box-shadow:var(--wt-elev-strong,0 10px 24px rgba(16,24,40,.14));padding:6px;min-width:160px}
.wt-menu button{display:block;width:100%;text-align:left;border:0;background:transparent;border-radius:7px;
padding:7px 10px;font-size:12.5px;color:var(--wt-ink);cursor:pointer}
.wt-menu button:hover{background:var(--dsw-alias-interactive-bg-hover,rgba(0,0,0,.04))}
.wt-btn-on{background:color-mix(in srgb,var(--wt-accent) 12%,transparent);border-color:color-mix(in srgb,var(--wt-accent) 40%,transparent);color:var(--wt-accent)}
.wt-rail-head{position:sticky;top:0;z-index:2;display:flex;align-items:center;gap:6px;padding:9px 12px;
background:var(--wt-surface);border-bottom:1px solid var(--wt-line);color:var(--wt-ink)}
.wt-rail-head svg{color:var(--wt-accent)}
.wt-rail-title{font-size:12.5px;font-weight:650;letter-spacing:-.01em}
.wt-pane-title{font-size:12px;font-weight:600;color:var(--wt-ink)}
.wt-pane-head svg{color:var(--wt-muted);flex:none}
.wt-empty{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;
min-height:220px;color:var(--wt-faint);font-size:12.5px;text-align:center;padding:24px}
.wt-empty svg{color:var(--wt-faint);opacity:.75}
.wt-empty-title{font-size:13px;font-weight:600;color:var(--wt-muted)}
.wt-empty-hint{max-width:260px;line-height:1.7;color:var(--wt-caption)}
.wt-menu,.wt-help,.wt-ai-pop,.wt-style-pop,.wt-modal{box-shadow:var(--wt-elev-soft),inset 0 0 0 .5px var(--wt-border)}
.wt-badge-bad{color:var(--dsw-alias-state-error-primary,#f04438)}
.wt-badge-btn{border:0;background:transparent;padding:0;font:inherit;color:inherit;cursor:pointer;display:inline-flex;align-items:center;gap:5px}
.wt-badge-btn:hover{color:var(--wt-ink)}
.wt-ai-pop{position:absolute;left:14px;bottom:34px;z-index:6;width:min(560px,calc(100% - 28px));background:var(--wt-surface);
border:1px solid var(--wt-line);border-radius:12px;box-shadow:var(--wt-elev-prominent);padding:10px 12px}
.wt-ai-pop-title{font-size:12px;font-weight:650;color:var(--wt-ink);margin-bottom:2px}
.wt-ai-note{font-size:11px;color:var(--wt-caption);margin-bottom:6px}
.wt-ai-row{display:flex;align-items:center;gap:8px;padding:4px 0;font-size:12px;line-height:1.5;border-top:1px solid var(--wt-border)}
.wt-ai-row:first-of-type{border-top:0}
.wt-ai-label{flex:none;color:var(--dsw-alias-state-warn-primary,#f79009);font-weight:600}
.wt-ai-sample{flex:none;color:var(--wt-ink);max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wt-ai-hint{flex:1;min-width:0;color:var(--wt-muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wt-ai-locate{flex:none;height:22px;padding:0 8px;border-radius:6px;border:1px solid var(--wt-line);background:transparent;
color:var(--wt-ink);font-size:11.5px;cursor:pointer}
.wt-ai-locate:hover{border-color:var(--wt-accent);color:var(--wt-accent)}
.wt-crash{padding:24px;max-width:760px;margin:0 auto;color:var(--wt-ink);font-size:13px}
.wt-crash-title{font-size:15px;font-weight:650;margin-bottom:10px}
.wt-crash-detail{white-space:pre-wrap;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;line-height:1.7;
background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:10px;padding:12px;max-height:46vh;overflow:auto}
.wt-crash-actions{display:flex;gap:8px;margin-top:12px}
.wt-crash-hint{margin-top:10px;font-size:11.5px;color:var(--wt-muted)}
.wt-cal-pop{position:absolute;right:12px;top:48px;z-index:9;width:min(560px,calc(100% - 24px));
background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;
box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}
.wt-cal-head{display:flex;align-items:center;gap:6px;margin-bottom:4px}
.wt-cal-title{font-size:13px;font-weight:650;min-width:96px}
.wt-cal-hint{font-size:11.5px;color:var(--wt-muted);margin-bottom:8px}
.wt-cal-week{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-bottom:4px}
.wt-cal-week span{font-size:11px;color:var(--wt-caption);text-align:center}
.wt-cal-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}
.wt-cal-cell{min-height:64px;border:1px solid var(--wt-border);border-radius:8px;padding:3px 4px;
display:flex;flex-direction:column;gap:2px;background:var(--wt-surface)}
.wt-cal-cell.is-out{opacity:.42}
.wt-cal-cell.is-today{border-color:var(--wt-accent);box-shadow:0 0 0 1px color-mix(in srgb,var(--wt-accent) 30%,transparent)}
.wt-cal-day{font-size:10.5px;color:var(--wt-caption);font-variant-numeric:tabular-nums}
.wt-cal-draft{display:block;width:100%;text-align:left;padding:1px 4px;border:0;border-radius:5px;
background:color-mix(in srgb,var(--wt-accent) 10%,transparent);color:var(--wt-accent);
font:inherit;font-size:10.5px;line-height:1.5;cursor:pointer;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wt-cal-draft.is-on{background:var(--wt-accent);color:#fff}
.wt-cal-foot{display:flex;align-items:center;flex-wrap:wrap;gap:6px;margin-top:10px;
border-top:1px solid var(--wt-border);padding-top:8px}
.wt-cal-foot-label{font-size:11px;color:var(--wt-muted);font-weight:600}
.wt-cal-foot .wt-cal-draft{width:auto;max-width:130px;background:var(--wt-hover);color:var(--wt-ink)}
.wt-cal-empty{font-size:11.5px;color:var(--wt-caption)}
.wt-draft-date{flex:none;width:118px;height:26px;font-size:11.5px;padding:0 4px}
.wt-hd-pop{position:absolute;right:12px;top:48px;z-index:40;width:min(520px,calc(100% - 24px));
max-height:74vh;overflow:auto;background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;
box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}
.wt-hd-row{margin:8px 0 4px;font-size:12px;font-weight:600;color:var(--wt-muted)}
.wt-hd-chips{display:flex;gap:6px;margin-bottom:4px}
.wt-chip{height:24px;padding:0 12px;border-radius:999px;border:1px solid var(--wt-border);
background:var(--wt-surface);color:var(--wt-ink);font-size:11.5px;cursor:pointer}
.wt-chip.is-on{background:var(--wt-accent);border-color:var(--wt-accent);color:#fff}
.wt-hd-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.wt-hd-card{height:76px;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;
padding:6px 8px;gap:3px;border-radius:8px;border:1px solid var(--wt-border);background:var(--wt-hover);
color:var(--wt-ink);font-size:11.5px;cursor:pointer;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wt-hd-thumb{display:flex;align-items:center;height:44px;pointer-events:none;overflow:hidden}
.wt-ht{display:flex;align-items:center;gap:6px;width:100%;height:34px;padding:0 2px;box-sizing:border-box}
.wt-ht-bar{flex:0 0 3px;align-self:stretch;background:var(--wt-accent);border-radius:2px}
.wt-ht-body{display:flex;flex-direction:column;gap:4px;flex:1;min-width:0;justify-content:center}
.wt-ht-line{display:block;height:6px;border-radius:3px;background:var(--wt-line-strong, #cfd4dc)}
.wt-ht-line.is-title{width:64%;background:var(--wt-ink);opacity:.72;height:7px}
.wt-ht-line.is-sub{width:88%;opacity:.45}
.wt-ht-rule{display:block;height:2px;width:72%;background:var(--wt-accent);border-radius:2px;margin-top:1px}
.wt-ht.is-card{background:var(--wt-surface);border:1px solid var(--wt-border);border-radius:6px;padding:5px 7px;
box-shadow:0 1px 3px rgba(16,24,40,.08)}
.wt-ht.is-badge{background:var(--wt-accent-soft, rgba(0,0,0,.05));border-radius:5px;padding:5px 8px}
.wt-ht.is-badge .wt-ht-bar{display:none}
.wt-ht.is-badge .wt-ht-line.is-title{opacity:.85;height:6px}
.wt-ht-tail{flex:0 0 auto;align-self:center;border-radius:3px}
.wt-ht-tail.is-rect{width:14px;height:20px;background:linear-gradient(135deg,var(--wt-accent),transparent)}
.wt-ht-tail.is-circle{width:16px;height:16px;border-radius:50%;background:radial-gradient(circle at 35% 35%,var(--wt-accent),transparent 75%)}
.wt-ht-tail.is-pill{width:22px;height:7px;border-radius:999px;background:linear-gradient(90deg,var(--wt-accent),transparent)}
.wt-ht-tail.is-flower{width:16px;height:16px;border-radius:50%;background:
radial-gradient(circle at 50% 18%,var(--wt-accent) 0 26%,transparent 27%),
radial-gradient(circle at 82% 50%,var(--wt-accent) 0 26%,transparent 27%),
radial-gradient(circle at 50% 82%,var(--wt-accent) 0 26%,transparent 27%),
radial-gradient(circle at 18% 50%,var(--wt-accent) 0 26%,transparent 27%)}
.wt-hd-name{display:block;font-size:10.5px;color:var(--wt-caption);text-align:center;line-height:1.2}
.wt-hd-single{margin-top:10px;padding-top:8px;border-top:1px dashed var(--wt-border)}
.wt-hd-single-row{display:flex;gap:8px;align-items:center}
.wt-hd-single-row .wt-input{flex:1;height:28px;font-size:11.5px}
.wt-hd-json{margin-top:8px;font-size:11.5px;color:var(--wt-muted)}
.wt-hd-json summary{cursor:pointer;user-select:none}
.wt-hd-json-body{display:flex;flex-direction:column;gap:6px;margin-top:6px}
.wt-hd-import{min-height:64px;font-size:11px;font-family:ui-monospace,Menlo,monospace}
.wt-hd-card.is-on{border-color:var(--wt-accent);box-shadow:inset 0 0 0 1px var(--wt-accent);font-weight:600}
.wt-hd-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px 12px;margin:8px 0}
.wt-hd-field{display:flex;flex-direction:column;gap:4px;font-size:11.5px;color:var(--wt-muted)}
.wt-hd-field .wt-input{height:26px;font-size:11.5px}
.wt-hd-field input[type=range]{width:100%}
.wt-hd-check{display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--wt-muted);margin:4px 0 8px}
.wt-hd-preview{border:1px dashed var(--wt-border);border-radius:8px;padding:10px 12px;background:#fff;
max-height:150px;overflow:hidden}
.wt-hd-actions{display:flex;gap:8px;justify-content:flex-end;margin-top:10px}
.wt-guide{position:absolute;inset:0;z-index:20;display:flex;flex-direction:column;background:var(--wt-surface)}
.wt-guide-head{display:flex;align-items:center;gap:8px;padding:10px 14px;border-bottom:1px solid var(--wt-line)}
.wt-guide-head b{font-size:13px}
.wt-guide-sub{font-size:11.5px;color:var(--wt-muted)}
.wt-guide-search{width:180px;height:26px;font-size:12px}
.wt-guide-body{flex:1;overflow:auto;padding:14px 18px 40px;max-width:820px;margin:0 auto;width:100%}
.wt-guide-sec{margin-bottom:18px}
.wt-guide-sec h3{margin:0 0 8px;font-size:13px;color:var(--wt-accent);letter-spacing:.3px}
.wt-guide-item{padding:8px 0;border-top:1px solid var(--wt-border)}
.wt-guide-name{font-size:12.5px;font-weight:600;margin-bottom:4px}
.wt-guide-syntax{display:flex;align-items:center;gap:8px;background:var(--wt-hover);border-radius:6px;padding:5px 8px;margin-bottom:4px}
.wt-guide-syntax code{flex:1;font-size:11.5px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-wrap;word-break:break-all;color:var(--wt-ink)}
.wt-btn-mini{height:20px;padding:0 8px;font-size:11px}
.wt-guide-desc{margin:0;font-size:12px;line-height:1.7;color:var(--wt-muted)}
.wt-img-pop{position:absolute;right:12px;top:48px;z-index:40;width:min(560px,calc(100% - 24px));
max-height:70vh;overflow:auto;background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;
box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}
.wt-img-sec{margin:10px 0 6px;font-size:12px;font-weight:600;color:var(--wt-muted)}
.wt-img-row{display:flex;align-items:center;gap:8px;padding:5px 0;border-top:1px solid var(--wt-border);font-size:12px}
.wt-img-thumb{flex:none;width:34px;height:34px;border-radius:6px;background:#f2f4f7 center/cover no-repeat;
border:1px solid var(--wt-border)}
.wt-img-name{flex:none;max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--wt-caption)}
.wt-img-meta{flex:none;color:var(--wt-muted);font-size:11px}
.wt-img-input{flex:1;min-width:120px;height:26px;font-size:11.5px}
.wt-motion-body{display:flex;flex-direction:column;gap:6px;padding:0 10px 10px}
.wt-motion-hint{font-size:11px;color:var(--wt-muted);line-height:1.65}
.wt-motion-row{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.wt-motion-label{font-size:12px;color:var(--wt-muted)}
.wt-motion-item{display:flex;align-items:center;flex-wrap:wrap;gap:6px;padding:6px 0;border-top:1px solid var(--wt-border);font-size:12.5px}
.wt-motion-meta{flex:none;font-size:11px;color:var(--wt-caption)}
.wt-motion-item .wt-style-use,.wt-motion-item .wt-style-del{margin-left:0}
.wt-motion-item b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wt-motion-foot{margin-top:10px;padding-top:8px;border-top:1px solid var(--wt-border);font-size:11.5px;color:var(--wt-muted);line-height:1.7}
.wt-drafts-pop{position:absolute;right:12px;top:48px;z-index:8;width:min(380px,calc(100% - 24px));
background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;
box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}
.wt-draft-row{display:flex;align-items:center;gap:8px;padding:2px 0}
.wt-draft-row .wt-input{flex:1;min-width:0;height:26px}
.wt-draft-name{flex:1;min-width:0;display:flex;align-items:center;gap:8px;height:28px;padding:0 8px;border-radius:7px;
border:1px solid transparent;background:transparent;color:var(--wt-ink);font:inherit;font-size:12.5px;cursor:pointer;text-align:left}
.wt-draft-name:hover{background:var(--wt-hover)}
.wt-draft-name.is-on{background:color-mix(in srgb,var(--wt-accent) 12%,transparent);color:var(--wt-accent);font-weight:600}
.wt-draft-meta{flex:none;font-size:11px;color:var(--wt-caption);font-weight:400}
.wt-palette-pop{position:absolute;right:12px;top:48px;z-index:8;width:min(360px,calc(100% - 24px));
background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;
box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}
.wt-palette-head{display:flex;align-items:center;gap:8px;margin-bottom:4px}
.wt-palette-title{font-size:13px;font-weight:650}
.wt-palette-hint{font-size:11.5px;color:var(--wt-muted);line-height:1.65;margin-bottom:10px}
.wt-palette-list{display:flex;flex-direction:column;gap:6px}
.wt-palette-slot{display:flex;align-items:center;gap:8px}
.wt-palette-idx{flex:none;width:22px;font-size:11px;font-weight:600;color:var(--wt-muted);font-variant-numeric:tabular-nums}
.wt-color{width:30px;height:26px;padding:0;border:1px solid var(--wt-line);border-radius:7px;background:transparent;cursor:pointer}
.wt-color::-webkit-color-swatch-wrapper{padding:2px}
.wt-color::-webkit-color-swatch{border:0;border-radius:5px}
.wt-hex{flex:1;min-width:0;height:26px;font-size:12px}
.wt-color-del{border:0;background:transparent;color:var(--wt-muted);cursor:pointer;font-size:13px;padding:2px 4px;border-radius:4px}
.wt-color-del:hover{color:var(--dsw-alias-state-error-primary,#f04438)}
.wt-color-add{height:26px;border-radius:7px;border:1px dashed var(--wt-line);background:transparent;color:var(--wt-muted);
cursor:pointer;font-size:14px;line-height:1}
.wt-color-add:hover{border-color:var(--wt-accent);color:var(--wt-accent)}
.wt-palette-preview{display:flex;gap:4px;margin-top:10px}
.wt-palette-preview span{flex:1;height:8px;border-radius:999px}
.wt-style-pop{position:absolute;right:12px;top:48px;z-index:7;width:min(560px,calc(100% - 24px));background:var(--wt-surface);
border:1px solid var(--wt-line);border-radius:12px;box-shadow:var(--wt-elev-prominent);padding:12px 14px}
.wt-style-head{display:flex;align-items:center;gap:8px;margin-bottom:4px}
.wt-style-title{font-size:13px;font-weight:650}
.wt-style-hint{font-size:11.5px;color:var(--wt-muted);line-height:1.65;margin-bottom:10px}
.wt-style-row{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--wt-border);font-size:12.5px}
.wt-style-row:first-of-type{border-top:0}
.wt-style-meta{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
.wt-style-meta span{font-size:11px;color:var(--wt-muted)}
.wt-style-use{flex:none;height:24px;padding:0 9px;border-radius:6px;border:1px solid var(--wt-line);background:transparent;
color:var(--wt-ink);font-size:11.5px;cursor:pointer}
.wt-style-use:hover{border-color:var(--wt-accent);color:var(--wt-accent)}
.wt-style-del{flex:none;border:0;background:transparent;color:var(--wt-muted);cursor:pointer;font-size:13px;line-height:1;padding:2px 4px;border-radius:4px}
.wt-style-del:hover{color:var(--dsw-alias-state-error-primary,#f04438)}
.wt-style-empty{font-size:12px;color:var(--wt-muted);padding:8px 0}
.wt-style-actions{display:flex;flex-direction:column;align-items:stretch;gap:2px;margin-bottom:8px}
.wt-style-row{display:flex;align-items:center;gap:8px;width:100%;min-height:28px}
.wt-style-row .wt-btn{flex:none;height:28px}
.wt-style-row .wt-input{flex:1;min-width:0}
.wt-style-tip{font-size:11.5px;color:var(--wt-muted);line-height:1.5}
.wt-style-rename{height:24px;font-size:12.5px;padding:0 6px;max-width:180px}
.wt-modal-backdrop{position:fixed;inset:0;z-index:9997;background:var(--dsw-alias-bg-mask-1,var(--dsw-alias-bg-mask-1,rgba(15,17,20,.32)));display:grid;place-items:center}
.wt-modal{width:min(680px,86vw);max-height:78vh;display:flex;flex-direction:column;background:var(--wt-surface);
border:1px solid var(--wt-line);border-radius:14px;box-shadow:var(--wt-elev-prominent)}
.wt-modal-head{display:flex;align-items:center;gap:8px;padding:12px 14px;border-bottom:1px solid var(--wt-border)}
.wt-modal-title{font-size:13px;font-weight:650}
.wt-editor,.wt-preview-scroll,.wt-modal-body{scrollbar-width:thin;scrollbar-color:var(--wt-line) transparent}
.wt-editor::-webkit-scrollbar,.wt-preview-scroll::-webkit-scrollbar{width:8px;height:8px}
.wt-editor::-webkit-scrollbar-thumb,.wt-preview-scroll::-webkit-scrollbar-thumb{background:var(--wt-line);border-radius:8px}
.wt-editor::-webkit-scrollbar-thumb:hover,.wt-preview-scroll::-webkit-scrollbar-thumb:hover{background:var(--wt-muted)}
.wt-modal-body{flex:1;overflow:auto;margin:0;padding:14px 16px;font-size:12.5px;line-height:1.75;white-space:pre-wrap;
font-family:ui-monospace,"SF Mono","Cascadia Code",Menlo,Consolas,monospace;color:var(--wt-ink)}
.wt-style-link{display:flex;gap:8px;margin-bottom:8px}
.wt-input{flex:1;min-width:0;height:28px;border-radius:8px;border:1px solid var(--wt-line);
background:var(--wt-surface);color:var(--wt-ink);font-size:12.5px;padding:0 10px;outline:none;font-family:inherit}
.wt-input:focus-visible{border-color:var(--wt-accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--wt-accent) 14%,transparent)}
.wt-custom-deco{display:inline-flex;align-items:center;gap:2px}
.wt-deco-del{border:0;background:transparent;color:var(--wt-muted);cursor:pointer;font-size:12px;line-height:1;padding:2px 3px;border-radius:4px}
.wt-deco-del:hover{color:var(--dsw-alias-state-error-primary,#f04438)}
.wt-copy-tip{font-size:12px;color:var(--wt-muted);border-left:2px solid var(--wt-accent);padding-left:8px;
white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:460px}
@media (max-width:1240px){
  .wt-pane-preview{flex:1 1 auto;min-height:320px}
  .wt-preview-scroll{height:100%;min-height:0}.wt-pane-preview{width:100%;max-width:none}.wt-body{flex-direction:column}.wt-pane-rail{width:100%;max-height:180px}}
`

    // ---------------------------------------------------------------- 图标
    function PanelIcon(props) {
      const size = (props && props.size) || 16
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('rect', { x: 3.6, y: 2.6, width: 12.4, height: 18.8, rx: 2.6, strokeWidth: 1.7 }),
        h('path', { d: 'M6.6 7.2h6.4M6.6 10.4h6.4M6.6 13.6h3.4', strokeWidth: 1.5, strokeLinecap: 'round' }),
        h('path', { d: 'M17.6 8.6l2.6 2.6-5.4 5.4-2.8.4.4-2.8z', strokeWidth: 1.6, strokeLinejoin: 'round' }),
      )
    }

    /** 撤销：向左的回环箭头。 */
    function IconUndo(props) {
      const size = (props && props.size) || 15
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('path', { d: 'M9.5 5.5 5 10l4.5 4.5', strokeWidth: 1.7, strokeLinecap: 'round', strokeLinejoin: 'round' }),
        h('path', { d: 'M5 10h8.5a5 5 0 0 1 0 10H11', strokeWidth: 1.7, strokeLinecap: 'round' }),
      )
    }

    /** 重做：向右的回环箭头。 */
    function IconRedo(props) {
      const size = (props && props.size) || 15
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('path', { d: 'M14.5 5.5 19 10l-4.5 4.5', strokeWidth: 1.7, strokeLinecap: 'round', strokeLinejoin: 'round' }),
        h('path', { d: 'M19 10h-8.5a5 5 0 0 0 0 10H13', strokeWidth: 1.7, strokeLinecap: 'round' }),
      )
    }

    /** 英文文案映射：只覆盖界面上反复出现的名词，没收录的退回中文。 */
    const EN_TEXT = {
      "文本": "Text",
      "行内强调": "Inline",
      "行内美化": "Inline style",
      "序号标记": "Numbers",
      "结构": "Structure",
      "媒体": "Media",
      "AI 高频词": "AI cliches",
      "「不仅…更是」句式": "not only ... but also",
      "三段式排比": "Rule of three",
      "套话式总结": "Stock conclusion",
      "时代背景套话": "Era-setting filler",
      "「希望本文…」": "Hope this helps",
      "英文 AI 词": "English AI words",
      "破折号过多": "Too many dashes",
      "感叹号过多": "Too many exclamation marks",
      "加粗过多": "Too much bold",
      "换成具体动作或数字": "use a concrete action or number",
      "拆成两句，或直接说后半句": "split into two sentences",
      "改成两点或四点，三连最像模型": "use two or four points",
      "结尾换成一句具体判断": "end with one concrete judgement",
      "从具体场景开头": "open with a concrete scene",
      "删掉，读者自己会判断": "delete it",
      "换成日常表达": "use plain wording",
      "超过 6 处，换逗号": "over 6, use commas",
      "连续感叹号很像营销号": "reads like a spam account",
      "重点超过 8 处等于没有重点": "over 8 emphases means none",
    }

    /** 取显示文案：中文原样，英文查表，查不到退回中文。 */
    function pick(text) {
      const raw = String(text == null ? '' : text)
      if (currentLang() === 'zh') return raw
      return EN_TEXT[raw] || raw
    }

    /** 日历标题：中文「2026 年 12 月」，英文 2026-12。 */
    function monthLabel(month) {
      const m = month.month + 1
      return currentLang() === 'zh' ? `${month.year} 年 ${m} 月` : `${month.year}-${String(m).padStart(2, '0')}`
    }

    /** 字数：中文「2418 字」，英文「2418 chars」。 */
    function charCount(n) {
      return currentLang() === 'zh' ? `${n} 字` : `${n} chars`
    }


    /* ------------------------------------------------------------------
     * 功能说明页（面板内整页）
     * 复杂语法（渐变、重叠像素、动效、图片替换）不看说明基本发现不了，
     * 所以给一份能检索、能复制语法的完整清单。
     * ------------------------------------------------------------------ */
    const GUIDE = [
      {
        title: '三步开始',
        items: [
          { n: '打开工作台', d: '侧边栏点「公众号助手」。左栏元素库、中间写稿、右边 677px 预览。' },
          { n: '把稿子弄进来', s: '导入 / 读剪贴板 / 从对话取用', d: '「导入」支持 .md .markdown .txt .html .docx；AI 回复下面那个小纸笔按钮能把整条回复送进来。' },
          { n: '复制到公众号', s: '工具栏「复制到公众号」', d: '复制后去公众号后台正文区 Ctrl+V。样式是内联的，粘过去不走样。' },
        ],
      },
      {
        title: '基础语法',
        items: [
          { n: '标题', s: '## 二级标题    ### 三级标题', d: '公众号正文的 h1 会降级成 h2，避免和文章标题打架。' },
          { n: '列表 / 引用 / 表格', s: '- 项    1. 项    > 引用    | 表 | 格 |', d: '表格在手机上会被挤，列数建议不超过 3。' },
          { n: '加粗 / 斜体 / 删除线', s: '**粗**    *斜*    ~~删除~~', d: '加粗超过 8 处，体检会提醒「重点太多等于没有重点」。' },
          { n: '行内代码 / 链接', s: '`code`    [文字](https://…)', d: '链接在公众号里可以点，但外链会被拦截提示。' },
        ],
      },
      {
        title: '行内美化（重点）',
        items: [
          { n: '彩色文字', s: ':color[@1:文字]:', d: '@1–@6 对应序号配色里的六种颜色；也可以写 #ff6600。' },
          { n: '淡底高亮', s: ':bg[@2:文字]:', d: '纯色底纹，最稳，所有客户端都支持。' },
          { n: '彩色下划线', s: ':ul[@3:文字]:', d: '下划线用 border-bottom 实现，粗细跟字号走。' },
          { n: '胶囊标签', s: ':tag[@4:文字]:', d: '圆角小标签，适合放在句尾做分类标记。' },
          { n: '渐变高亮（单色）', s: ':grad[@4:文字]:', d: '同一个颜色从 55% 透明度渐变到 28%，像荧光笔。' },
          { n: '渐变高亮（双色）', s: ':grad[@1>@3:文字]:', d: '用 > 隔开起止颜色：左起 @1 砖红，过渡到 @3 灰蓝。也可写 :grad[#ff6600>#ffd700:文字]:。' },
          { n: '字号 / 上下标', s: ':big[文字]:    :small[文字]:    :sup[2]:    :sub[2]:', d: ':big: 约 1.15 倍，连续嵌套可以叠（:big[:big[更大]:]:）。' },
          { n: '标签·值对', s: ':kv[@1:标签|值]:', d: '左边淡、右边实，用来做「参数 / 说明」这种配对。' },
          { n: '嵌套', s: ':bg[@1::ul[@2:文字]:]:', d: '任何行内标记都能互相套，层数不限。' },
        ],
      },
      {
        title: '序号标记',
        items: [
          { n: '六种样式', s: ':no[circle:01]:  :no[soft:02]:  :no[outline:03]:  :no[square:04]:  :no[tag:05]:  :no[plain:06]:', d: '实心圆 / 淡色圆 / 空心圆 / 方块 / 圆角色块 / 纯色数字。' },
          { n: '指定颜色', s: ':no[circle@2:01]:', d: '@ 后可以是 1–6（方案色）、#hex，或 auto（块内自动轮转）。' },
          { n: '带序号的标题', s: '## :no[circle:01]: 章节标题', d: '元素库里「带序号的标题」就是这个。' },
        ],
      },
      {
        title: '标题装饰',
        items: [
          { n: '七个配方', s: '::: hdeco\nh2: card-bar-tail\n:::', d: 'classic 经典竖线 / underline 下划线 / badge 淡底色块 / card-bar-tail 白卡+渐变方块 / card-circle 白卡+圆点 / card-pill 白卡+胶囊 / card-flower 白卡+小花。写在文稿任意位置，整篇生效。' },
          { n: '按级别应用', s: '作用级别里点 h2 / h3 / h4', d: '可多选。预览按选中的级别渲染——只选 h3 就画 h3，所见即所得；应用后若文稿里没有该级别标题，会提示原因。' },
          { n: '只改一个标题', s: '面板底部 → 选标题 → 只应用到这个标题', d: '为该标题单独生成配方并追加 :h[id]: 覆盖，其余标题不动。5 个小标题可以各用一套样式。' },
          { n: '和「只改这一行」的区别', s: '只改这一行 / 只应用到这个标题', d: '「只改这一行」插在光标处，只用基础配方、不带宽度等调整；「只应用到这个标题」会带上你调好的全部参数。' },
          { n: '只换某一级', s: 'h2: badge\nh3: underline', d: '配置块里可以分别给 h2 / h3 / h4 设不同配方；没写的级别保持经典样式。' },
          { n: '单段覆盖', s: '## 这一节换个样式 :h[badge]:', d: ':h[配方id]: 只作用于当前这行标题，标记本身不显示。' },
          { n: '自定义 SVG 装饰', s: '面板 → 右侧装饰 → 自定义 SVG', d: '可选装饰库里已有的，或当场上传（自动去脚本、套尺寸、入库）。尺寸跟「装饰宽度」联动，颜色走 %MAIN% / %MAIN_SOFT%。' },
          { n: '缩略图', s: '面板 → 样式配方', d: '每个配方卡里是结构示意图（竖线 + 标题线 + 右侧装饰），换主题色会跟着变。' },
          { n: '分享样式', s: '面板 → 导入 / 导出配方', d: '「复制当前配置」得到 JSON，别人粘进去点「导入并应用」就写进文稿；导入会校验 levels 字段。' },
          { n: '右侧装饰', s: 'tail: rect / circle / pill / css / deco', d: 'rect·circle·pill 是 CSS 渐变块，可调宽高、起止颜色、前后层级与偏移；css 有菱形/圆环/条纹/点阵/光晕/小花 6 个预设；deco 复用内置装饰。' },
          { n: '颜色令牌', s: '%MAIN%  %MAIN_SOFT%  %MARK_BG%  %LINE%  %CARD_BG%', d: '配方里写令牌，渲染时换成当前主题的写死色值——换主题时标题跟着变，不用改配方。' },
          { n: '自定义配方', s: '::: hdeco\n{ "h2": "my", "recipes": { "my": { … } } }\n:::', d: '配置块支持整段 JSON。字段与内置配方一致：layout / lead / surface / bar / tail / text。' },
        ],
      },
      {
        title: '章节头与巨型序号',
        items: [
          { n: '巨型序号', s: '::: num 01\n:::', d: '92px 斜体数字，单独使用。完整显示、不裁切。' },
          { n: '章节头（三段）', s: '::: chapter 02 | PART 02 | 标题文字', d: '巨号数字 + 右上角小标签 + 标题，三者是一个整体。' },
          { n: '重叠像素（重点）', s: '::: chapter 02 | PART 02 | 标题文字 | 34', d: '第 4 段是「标题压进数字多少像素」，默认 20，范围 0–80。数字越大，标题越往上钻；填 0 就是完全不重叠。' },
        ],
      },
      {
        title: '装饰与分割线',
        items: [
          { n: '内置装饰', s: '::: deco dividerWave\n:::', d: '元素库「装饰元素」里有 18 个，点一下自动插入。' },
          { n: '分割线', s: '::: divider bold', d: 'line / bold / short 三种粗细长度。' },
          { n: '自定义 SVG', s: '元素库 → 自定义装饰 → 上传 SVG', d: '上传时自动去脚本、套尺寸；选「分割线」模式会缩到合适大小、居中、两侧补横线。' },
          { n: '换主题色', s: '{main} 和 {line}', d: 'SVG 里写这两个占位符，会被替换成当前主题的主色与线色。' },
        ],
      },
      {
        title: '结构块',
        items: [
          { n: '卡片 / 提示 / 警告', s: '::: card … :::    ::: tip … :::    ::: note … :::    ::: warn … :::', d: '四种语气：卡片（中性）、提示（正向）、备注（次要）、警告（风险）。' },
          { n: '居中', s: '::: center\n:::', d: '块内内容整体居中。' },
          { n: '正文信息', s: '::: meta … :::', d: '顶部信息块，适合放栏目名或署名。' },
        ],
      },
      {
        title: '动效（动态 SVG）',
        items: [
          { n: '入口', s: '左栏 → 动效 → 导入 SVG', d: '支持带 SMIL 的动画 SVG，导入时会归一化。' },
          { n: '三档模式', s: '静态 / 播放一遍 / 循环', d: '「播放一遍」会忽略源文件的循环设置；「循环」强制 repeatCount="indefinite"。' },
          { n: '怎么投递', s: '「复制动效代码」→ 后台 F12 → Edit as HTML', d: '富文本粘贴一定会丢动画，所以动效走独立通道，不混进主复制按钮。' },
        ],
      },
      {
        title: '图片',
        items: [
          { n: '粘贴截图', s: '编辑器里 Ctrl+V', d: '存到本机 images 目录，预览立即可见；同一张图按内容去重。' },
          { n: '图片面板', s: '工具栏「图片」', d: '看已存张数与占用、打开文件夹、把本机图片替换成 mmbiz 链接、删除清理。' },
          { n: '发布前必须换链接', d: '公众号只认自己的图床。不替换就复制，会弹窗提醒。' },
        ],
      },
      {
        title: '写作辅助',
        items: [
          { n: '文风指纹', s: '工具栏「文风」', d: '导入 1–5 篇旧稿，统计句长、人称、惯用词，生成一条改写指令。' },
          { n: '去 AI 味', s: '底栏「AI 腔」', d: '10 条确定性规则，命中后可一键定位到原文句子。' },
          { n: '体积体检', s: '底栏 KB / 10 MB', d: '60% 变黄、80% 变红；复制前超 80% 会拦一次。公众号正文上限约 10 MB。' },
          { n: '多文稿与排期', s: '顶部「文稿」下拉 / 日历图标', d: '多篇同时管理；把文稿拖到日期格子上就是排期。' },
          { n: '备份', s: '「更多」→ 导出 / 导入备份', d: '导出的是 JSON，含全部文稿与偏好，换机器时用得上。' },
        ],
      },
    ]

    /** 面板内的整页功能说明 */
    function GuidePage(props) {
      // 这是模块级组件，拿不到 Workbench 里的局部 t / flash，只能从 props 取
      // （1.3.0 里直接写 t(...) 导致点开「完整功能说明」整个工作台崩溃）
      const t = props.t || ((key) => key)
      const flash = props.flash || (() => {})
      const [filter, setFilter] = React.useState('')
      const kw = filter.trim()
      return h(
        'div',
        { className: 'wt-guide' },
        h(
          'div',
          { className: 'wt-guide-head' },
          h('b', null, currentLang() === 'zh' ? '功能说明' : 'Feature guide'),
          h(
            'span',
            { className: 'wt-guide-sub' },
            (currentLang() === 'zh' ? '所有语法都能直接复制去用' : 'Copy any syntax directly') + ' · v' + CLIENT_BUILD,
          ),
          h('div', { className: 'wt-spacer' }),
          h('input', {
            className: 'wt-input wt-guide-search',
            placeholder: currentLang() === 'zh' ? '搜索功能或语法…' : 'Search…',
            value: filter,
            onChange: (event) => setFilter(event.target.value),
          }),
          h('button', { type: 'button', className: 'wt-btn', onClick: () => props.onClose() }, t('close')),
        ),
        h(
          'div',
          { className: 'wt-guide-body' },
          GUIDE.map((group) =>
            h(
              'section',
              { className: 'wt-guide-sec', key: group.title },
              h('h3', null, group.title),
              group.items
                .filter((item) => {
                  if (!kw) return true
                  return (item.n + ' ' + (item.s || '') + ' ' + item.d).toLowerCase().includes(kw.toLowerCase())
                })
                .map((item) =>
                  h(
                    'article',
                    { className: 'wt-guide-item', key: item.n },
                    h('div', { className: 'wt-guide-name' }, item.n),
                    item.s
                      ? h(
                          'div',
                          { className: 'wt-guide-syntax' },
                          h('code', null, item.s),
                          h(
                            'button',
                            {
                              type: 'button',
                              className: 'wt-btn wt-btn-mini',
                              onClick: () => {
                                try {
                                  navigator.clipboard.writeText(item.s)
                                  flash(currentLang() === 'zh' ? '已复制语法' : 'Syntax copied')
                                } catch {
                                  flash(t('copyFailed'))
                                }
                              },
                            },
                            currentLang() === 'zh' ? '复制' : 'Copy',
                          ),
                        )
                      : null,
                    h('p', { className: 'wt-guide-desc' }, item.d),
                  ),
                ),
            ),
          ),
        ),
      )
    }

    /** 元素库分组图标：展开时随 is-open 变成主题色胶囊。 */
    function GroupIcon(props) {
      const size = 14
      const kind = props && props.kind
      const paths = {
        text: 'M5 6h14M5 12h9M5 18h12',
        inline: 'M7 18 12 6l5 12M9 15h6',
        deco: 'M12 4l2.2 5.2L20 11l-5.8 1.8L12 18l-2.2-5.2L4 11l5.8-1.8z',
        number: 'M9 4 7 20M17 4l-2 16M4 9h16M3 15h16',
        structure: 'M4 5h7v6H4zM13 5h7v6h-7zM4 13h16v6H4z',
        heading: 'M4 7h16M4 12h11M4 17h16',
        media: 'M4 5h16v14H4zM8 11l3 3 3-4 4 5',
        snips: 'M6 4h12v16H6zM9 8h6M9 12h6M9 16h4',
        custom: 'M12 4v16M4 12h16',
        motion: 'M9 7l8 5-8 5z',
      }
      return h(
        'span',
        { className: props && props.open ? 'wt-group-icon is-open' : 'wt-group-icon' },
        h(
          'svg',
          {
            width: size,
            height: size,
            viewBox: '0 0 24 24',
            fill: 'none',
            stroke: 'currentColor',
            strokeWidth: 1.7,
            strokeLinecap: 'round',
            strokeLinejoin: 'round',
            'aria-hidden': 'true',
          },
          h('path', { d: paths[kind] || paths.text }),
        ),
      )
    }

    /** 动效：播放三角。 */
    function IconPlay(props) {
      const size = (props && props.size) || 14
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('circle', { cx: 12, cy: 12, r: 8.6, strokeWidth: 1.7 }),
        h('path', { d: 'M10.4 8.6 15.6 12l-5.2 3.4z', strokeWidth: 1.7, strokeLinejoin: 'round' }),
      )
    }

    /** 排期：日历。 */
    function IconCalendar(props) {
      const size = (props && props.size) || 15
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('rect', { x: 3.6, y: 5, width: 16.8, height: 15.4, rx: 2.6, strokeWidth: 1.7 }),
        h('path', { d: 'M3.6 9.6h16.8', strokeWidth: 1.7 }),
        h('path', { d: 'M8.2 3.4v3.2M15.8 3.4v3.2', strokeWidth: 1.7, strokeLinecap: 'round' }),
      )
    }

    /** 元素库：叠起来的三层。 */
    function IconLayers(props) {
      const size = (props && props.size) || 14
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('path', { d: 'M12 3.2 3.6 7.4 12 11.6l8.4-4.2z', strokeWidth: 1.6, strokeLinejoin: 'round' }),
        h('path', { d: 'M3.6 12 12 16.2 20.4 12', strokeWidth: 1.6, strokeLinejoin: 'round' }),
        h('path', { d: 'M3.6 16.6 12 20.8l8.4-4.2', strokeWidth: 1.6, strokeLinejoin: 'round' }),
      )
    }

    /** 文稿：带笔的纸。 */
    function IconPencil(props) {
      const size = (props && props.size) || 14
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('rect', { x: 3.6, y: 2.8, width: 12, height: 18.4, rx: 2.4, strokeWidth: 1.6 }),
        h('path', { d: 'M6.6 7.4h5.6M6.6 10.6h5.6M6.6 13.8h3', strokeWidth: 1.5, strokeLinecap: 'round' }),
        h('path', { d: 'M17.4 8.8l2.4 2.4-4.9 4.9-2.6.4.4-2.6z', strokeWidth: 1.6, strokeLinejoin: 'round' }),
      )
    }

    /** 预览：手机视口。 */
    function IconPhone(props) {
      const size = (props && props.size) || 14
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('rect', { x: 6.4, y: 2.4, width: 11.2, height: 19.2, rx: 2.6, strokeWidth: 1.6 }),
        h('path', { d: 'M10.6 5.2h2.8', strokeWidth: 1.5, strokeLinecap: 'round' }),
        h('path', { d: 'M10.8 18.6h2.4', strokeWidth: 1.5, strokeLinecap: 'round' }),
      )
    }

    // ---------------------------------------------------------------- 状态读写
    async function loadState() {
      try {
        const response = await fetch(`${ROUTE}/state`)
        const body = await response.json()
        return body && body.ok ? body.value : null
      } catch {
        return null
      }
    }

    let saveTimer = 0
    let pendingSnapshot = null
    let pendingSince = 0

    function postState(snapshot, keepalive) {
      return fetch(`${ROUTE}/state`, {
        method: 'POST',
        headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
        body: JSON.stringify(snapshot),
        keepalive: !!keepalive,
      })
        .then((response) => !!response && response.ok)
        .catch(() => false)
    }

    /**
     * 防抖保存，但**最长等 2 秒**：用户连续打字不停顿时，也会每 2 秒落一次盘。
     * 返回 Promise<boolean>，让界面能显示"到底存没存上"。
     */
    function saveStateSoon(snapshot) {
      pendingSnapshot = snapshot
      if (!pendingSince) pendingSince = Date.now()
      if (saveTimer) clearTimeout(saveTimer)
      const waited = Date.now() - pendingSince
      const delay = Math.max(0, Math.min(700, 2000 - waited))
      return new Promise((resolve) => {
        saveTimer = setTimeout(() => {
          saveTimer = 0
          const snap = pendingSnapshot
          pendingSnapshot = null
          pendingSince = 0
          if (!snap) {
            resolve(true)
            return
          }
          postState(snap, false).then(resolve)
        }, delay)
      })
    }

    /** 关窗 / 切到后台时立刻把待写内容发出去（keepalive 让它活过页面卸载）。 */
    function flushStateNow(keepalive) {
      if (saveTimer) {
        clearTimeout(saveTimer)
        saveTimer = 0
      }
      const snap = pendingSnapshot
      pendingSnapshot = null
      pendingSince = 0
      if (snap) postState(snap, keepalive)
    }

    // ---------------------------------------------------------------- 工作台
    function Workbench(props) {
      const t = translator(props)
      const [markdown, setMarkdown] = useState('')
      // 外观：取消独立主题，改为「模板即外观」。look=null 时用默认的莫兰迪。
      const [look, setLook] = useState(null)
      const [size, setSize] = useState(15)
      const [paletteId, setPaletteId] = useState('fresh')
      const [customPalette, setCustomPalette] = useState(() => loadCustomPalette())
      const [drafts, setDrafts] = useState(() => loadDrafts())
      const draftsRef = useRef(drafts)
      draftsRef.current = drafts
      const [editingDraft, setEditingDraft] = useState('')
      const [calMonth, setCalMonth] = useState(() => {
        const now = new Date()
        return { year: now.getFullYear(), month: now.getMonth() }
      })
      const [copied, setCopied] = useState('')
      const [loaded, setLoaded] = useState(false)
      const [saveState, setSaveState] = useState('idle') // idle | saving | saved | failed
      const [quotaFull, setQuotaFull] = useState(false)
      const [onboarded, setOnboarded] = useState(false)
      // 顶部浮层同一时间只开一个：开新的会自动收起旧的
      const [pop, setPop] = useState('')
      const togglePop = (name) => setPop((current) => (current === name ? '' : name))
      const menuOpen = pop === 'menu'
      const helpOpen = pop === 'help'
      const [railOpen, setRailOpen] = useState(true)
      const [openGroups, setOpenGroups] = useState(() => {
        try {
          const raw = window.localStorage ? window.localStorage.getItem('dsh-wechat-typeset.groups.v1') : null
          return raw ? JSON.parse(raw) : {}
        } catch {
          return {}
        }
      })
      const [showCopyTip, setShowCopyTip] = useState(false)
      const [customDecos, setCustomDecos] = useState(() => safeCustomList())
      const [decoMode, setDecoMode] = useState('block')
      const [notice, setNotice] = useState('')
      const [syncScroll, setSyncScroll] = useState(true)
      const aiOpen = pop === 'ai'
      const styleOpen = pop === 'style'
      const paletteOpen = pop === 'palette'
      const [styles, setStyles] = useState(() => loadStyles())
      const [linkUrl, setLinkUrl] = useState('')
      const [motions, setMotions] = useState(() => loadMotions())
      const [motionMode, setMotionMode] = useState('auto+loop')
      const [imgList, setImgList] = useState([])
      const [imgTotal, setImgTotal] = useState(0)
      const [imgReplace, setImgReplace] = useState({})
      const [guideOpen, setGuideOpen] = useState(false)
      const [hdPreset, setHdPreset] = useState('card-bar-tail')
      const [hdLevels, setHdLevels] = useState(['h2'])
      const [hdShape, setHdShape] = useState('rect')
      const [hdWidth, setHdWidth] = useState(60)
      const [hdFront, setHdFront] = useState(false)
      const [hdDx, setHdDx] = useState(0)
      const [hdDy, setHdDy] = useState(0)
      const [hdCustom, setHdCustom] = useState('')
      const [hdCustomList, setHdCustomList] = useState([])
      const [hdImport, setHdImport] = useState('')
      const [hdSingle, setHdSingle] = useState('')
      const hdSvgInput = useRef(null)
      const motionInput = useRef(null)
      const [profileView, setProfileView] = useState(null)
      const [clipConflict, setClipConflict] = useState(null)
      // 统一的确认弹窗：resolve(true/false/'secondary')
      const [ask, setAsk] = useState(null)
      const askConfirm = (options) => new Promise((resolve) => setAsk({ options, resolve }))
      const [editingStyle, setEditingStyle] = useState('')
      const styleInput = useRef(null)
      const previewRef = useRef(null)
      const syncing = useRef(false)
      const taRef = useRef(null)
      const fileInput = useRef(null)
      const bakInput = useRef(null)
      const svgInput = useRef(null)
      // 撤回栈：past/future 存的是「上一次的 markdown」
      const past = useRef([])
      const future = useRef([])
      const lastPushAt = useRef(0)
      // 只为触发重渲染：撤销/重做按钮的可用性要跟着历史栈变化
      const [historyTick, setHistoryTick] = useState(0)
      // 收到「来自对话」的稿子时，面板不要立刻回写，避免覆盖按钮刚写入的内容
      const skipSaveUntil = useRef(0)

      const activeDraft = drafts.items.find((item) => item.id === drafts.activeId) || drafts.items[0] || null
      const templates = useMemo(() => templateList(), [])
      const palettes = useMemo(() => paletteList(customPalette), [customPalette])
      const decorations = useMemo(() => decorationList(), [])

      /** 记录一步历史（600ms 内的连续输入合并成一步）。 */
      const bumpHistory = () => setHistoryTick((n) => n + 1)

      /**
       * 记一步历史。
       * 600ms 内的连续输入算"一串"，只保留这一串**开始之前**的快照——
       * 旧实现每次把最后一条覆盖成当前值，结果一串输入只能回退一个字符。
       */
      const commit = (next) => {
        if (next === markdown) return
        const now = Date.now()
        const sameBurst = now - lastPushAt.current < 600
        if (!sameBurst) {
          past.current.push(markdown)
          // 按字符预算裁剪，长文不至于把内存撑爆
          let total = past.current.reduce((sum, item) => sum + item.length, 0)
          while (past.current.length > 120 || (total > 2000000 && past.current.length > 2)) {
            total -= past.current[0].length
            past.current.shift()
          }
        }
        lastPushAt.current = now
        future.current = []
        setMarkdown(next)
        bumpHistory()
      }

      /** 切换/新建/删除文稿时清空历史，避免把 A 的内容撤到 B 里。 */
      const resetHistory = () => {
        past.current = []
        future.current = []
        lastPushAt.current = 0
        bumpHistory()
      }

      const undo = () => {
        if (!past.current.length) return
        const previous = past.current.pop()
        future.current.push(markdown)
        lastPushAt.current = 0
        setMarkdown(previous)
        bumpHistory()
      }

      const redo = () => {
        if (!future.current.length) return
        const next = future.current.pop()
        past.current.push(markdown)
        bumpHistory()
        lastPushAt.current = 0
        setMarkdown(next)
      }

      /** 按比例同步滚动：两边内容高度不同，用进度比映射；用锁避免互相触发。 */
      const syncFrom = (side) => {
        if (!syncScroll || syncing.current) return
        const editor = taRef.current
        const preview = previewRef.current
        if (!editor || !preview) return
        const from = side === 'editor' ? editor : preview
        const to = side === 'editor' ? preview : editor
        const fromMax = from.scrollHeight - from.clientHeight
        const toMax = to.scrollHeight - to.clientHeight
        if (fromMax <= 0 || toMax <= 0) return
        const ratio = from.scrollTop / fromMax
        syncing.current = true
        to.scrollTop = Math.max(0, Math.min(toMax, ratio * toMax))
        requestAnimationFrame(() => {
          syncing.current = false
        })
      }

      const flash = (message) => {
        setNotice(message)
        setTimeout(() => setNotice(''), 2200)
      }

      // Esc：先关浮层，再关面板；Ctrl+Z / Ctrl+Shift+Z 撤回重做
      useEffect(() => {
        const onKey = (event) => {
          if (event.key === 'Escape') {
            // 优先级：确认弹窗 > 其它浮层 > 关闭面板
            if (ask) {
              const resolve = ask.resolve
              setAsk(null)
              resolve(false)
            } else if (clipConflict) setClipConflict(null)
            else if (profileView) setProfileView(null)
            else if (pop) setPop('')
            else closePanel()
            return
          }
          const mod = event.ctrlKey || event.metaKey
          if (!mod) return
          const key = String(event.key || '').toLowerCase()
          if (key === 'z') {
            event.preventDefault()
            if (event.shiftKey) redo()
            else undo()
          } else if (key === 'y') {
            event.preventDefault()
            redo()
          }
        }
        document.addEventListener('keydown', onKey)
        return () => document.removeEventListener('keydown', onKey)
      }, [pop, markdown, ask, clipConflict, profileView])

      // 另一个窗口改了草稿：合并进来，别让它被这个窗口的整块覆盖
      useEffect(() => {
        const onStorage = (event) => {
          if (!event || !event.key) return
          if (event.key !== DRAFTS_INDEX_KEY && !event.key.startsWith(DRAFT_KEY_PREFIX)) return
          const incoming = loadDrafts()
          const current = draftsRef.current
          if (!incoming.items.length) return
          const sameShape =
            incoming.activeId === current.activeId &&
            incoming.items.length === current.items.length &&
            incoming.items.every((item) => current.items.some((old) => old.id === item.id && old.updatedAt === item.updatedAt))
          if (sameShape) return
          setDrafts(incoming)
          const active = incoming.items.find((item) => item.id === incoming.activeId)
          if (active) setMarkdown(active.markdown)
        }
        window.addEventListener('storage', onStorage)
        return () => window.removeEventListener('storage', onStorage)
      }, [])

      // 关窗 / 切到后台：立刻把待写内容发出去，别让最后 700ms 的输入丢掉
      useEffect(() => {
        const onHide = () => flushStateNow(true)
        const onVisibility = () => {
          if (document.visibilityState === 'hidden') flushStateNow(true)
        }
        window.addEventListener('beforeunload', onHide)
        window.addEventListener('pagehide', onHide)
        document.addEventListener('visibilitychange', onVisibility)
        return () => {
          window.removeEventListener('beforeunload', onHide)
          window.removeEventListener('pagehide', onHide)
          document.removeEventListener('visibilitychange', onVisibility)
        }
      }, [])

      // 来自消息按钮的稿子：按钮已经把内容写进宿主，这里只管切到内存
      useEffect(
        () =>
          bus.on((payload) => {
            if (payload && typeof payload.markdown === 'string') {
              skipSaveUntil.current = Date.now() + 2000
              if (payload.draftId) {
                const data = loadDrafts()
                const items = data.items.map((item) =>
                  item.id === payload.draftId ? { ...item, markdown: payload.markdown, updatedAt: Date.now() } : item,
                )
                const next = { activeId: payload.draftId, items }
                setDrafts(next)
                saveDrafts(next)
              }
              setMarkdown(payload.markdown)
              setOnboarded(true)
            }
          }),
        [],
      )

      useEffect(() => {
        let alive = true
        loadState().then((state) => {
          if (!alive) return
          if (state) {
            const prefs = state.prefs || {}
            // 两处存储可能不同步：以 updatedAt 为准，别让旧的 state.json 覆盖更新的本地草稿
            const localSnap = loadDrafts()
            const localActive = localSnap.items.find((item) => item.id === localSnap.activeId)
            const hostMarkdown = typeof state.doc?.markdown === 'string' ? state.doc.markdown : ''
            const hostAt = typeof state.doc?.updatedAt === 'number' ? state.doc.updatedAt : 0
            if (localActive && localActive.updatedAt > hostAt) setMarkdown(localActive.markdown)
            else if (hostMarkdown) setMarkdown(hostMarkdown)
            if (typeof prefs.size === 'number' && prefs.size >= 12 && prefs.size <= 20) setSize(prefs.size)
            if (typeof prefs.palette === 'string' && prefs.palette) setPaletteId(prefs.palette)
            // 默认外观用「可爱风」，但**不再自动灌示例正文**：
            // 新用户应该看到空白 + 三步引导，而不是一篇冒充自己草稿的营销文。
            // prefs.template === '' 表示用户明确选了「默认外观」，不能当成「没选过」。
            const neverChosen = typeof prefs.template !== 'string'
            const savedTemplate = typeof prefs.template === 'string' && prefs.template ? prefs.template : neverChosen ? 'cute' : ''
            const tpl = savedTemplate ? templateList().find((item) => item.id === savedTemplate) : null
            setLook(tpl || null)
            const hasContent = typeof state.doc?.markdown === 'string' && state.doc.markdown.trim() !== ''
            setOnboarded(prefs.onboarded === true || hasContent)
            // 第一次用：把当前正文（或模板示例）落成第 1 篇文稿
            const data = loadDrafts()
            if (!data.items.length) {
              const seed = typeof state.doc?.markdown === 'string' && state.doc.markdown.trim() ? state.doc.markdown : ''
              const draft = { id: newDraftId(), name: `${t('draftWord')} 1`, markdown: seed, updatedAt: Date.now() }
              const next = { activeId: draft.id, items: [draft] }
              saveDrafts(next)
              setDrafts(next)
            } else {
              setDrafts(data)
            }
          }
          setLoaded(true)
        })
        return () => {
          alive = false
        }
      }, [])

      useEffect(() => {
        if (!loaded) return
        if (Date.now() < skipSaveUntil.current) return
        setSaveState('saving')
        saveStateSoon({
          version: 1,
          prefs: { template: look ? look.id : '', size, palette: paletteId, onboarded },
          doc: { title: '', markdown, updatedAt: Date.now() },
        }).then((ok) => setSaveState(ok ? 'saved' : 'failed'))
        const data = draftsRef.current
        if (data.activeId) {
          const items = data.items.map((item) => (item.id === data.activeId ? { ...item, markdown, updatedAt: Date.now() } : item))
          const next = { ...data, items }
          setDrafts(next)
          setQuotaFull(!saveDrafts(next))
        }
        return undefined
      }, [markdown, look, size, paletteId, onboarded, loaded])

      const themeObj = useMemo(() => {
        const th = buildTheme({ themeId: 'morandi', size, paletteId, template: look, customPalette })
        // ::: motion <id> 在这里解析成内联 SVG（含 <section> 包裹）
        th.motion = (id) => {
          const item = loadMotions().find((entry) => entry.id === id)
          return item ? motionMarkup(item) : ''
        }
        return th
      }, [size, paletteId, look, customPalette, motions])

      // 解析是 O(n)~O(n^2)：超长正文先不渲染，避免打字卡死（复制/导出仍然可用）
      const tooLong = markdown.length > 200000
      const rendered = useMemo(
        () => (tooLong ? { html: '', issues: [], error: t('tooLong') } : renderArticle(markdown, themeObj)),
        [markdown, themeObj, tooLong],
      )
      const volume = useMemo(() => measureOf(rendered.html), [rendered.html])
      const aiIssues = useMemo(() => aiSmell(markdown), [markdown])
      const images = useMemo(() => countImages(markdown), [markdown])
      const chars = markdown.length
      const empty = markdown.trim() === ''

      /** 在光标处插入；inline 元素会把选中文字包起来。 */
      const insertSnippet = (item) => {
        const el = taRef.current
        const source = markdown
        const start = el ? el.selectionStart : source.length
        const end = el ? el.selectionEnd : source.length
        const selected = source.slice(start, end)
        const zh = currentLang() === 'zh'
        const placeholder = item.ph || (zh ? '文字' : 'text')
        let text = item.md
        if (item.inline || text.includes('{{sel}}')) text = text.replace('{{sel}}', selected || placeholder)
        const next = source.slice(0, start) + text + source.slice(end)
        commit(next)
        setOnboarded(true)
        requestAnimationFrame(() => {
          if (!el) return
          el.focus()
          const anchor = selected ? start + text.length : start + Math.max(0, text.indexOf(placeholder)) + placeholder.length
          const pos = Math.max(start, Math.min(next.length, anchor))
          el.setSelectionRange(pos, pos)
        })
      }

      const applyTemplate = async (id) => {
        if (!id) {
          setLook(null)
          return
        }
        const tpl = templates.find((item) => item.id === id)
        if (!tpl) return
        if (!empty) {
          const proceed = await askConfirm({
            title: t('templateConfirmTitle'),
            message: t('templateConfirmBody'),
            primary: t('replaceDraft'),
            hint: t('templateConfirmHint'),
          })
          if (!proceed) return
        }
        commit(templateMarkdown(tpl))
        setLook(tpl)
        if (typeof tpl.size === 'number' && tpl.size >= 12 && tpl.size <= 20) setSize(tpl.size)
        setOnboarded(true)
      }

      /** 学一篇（或多篇）样本：合并分析，存成一份档案。 */
      const learnStyle = (files) => {
        const list = Array.from(files || [])
        if (!list.length) return
        let pending = list.length
        const texts = []
        list.forEach((file, index) => {
          const reader = new FileReader()
          reader.onload = () => {
            texts[index] = String(reader.result || '')
            pending -= 1
            if (pending > 0) return
            const joined = texts.filter(Boolean).join('\n\n')
            if (!joined.trim()) return
            const name = list[0].name.replace(/\.(md|markdown|txt|html?)$/i, '').slice(0, 24) || '档案'
            const profile = {
              id: 's' + Date.now().toString(36),
              name,
              createdAt: Date.now(),
              samples: list.length,
              stats: analyzeStyle(joined),
            }
            const next = [profile, ...styles].slice(0, 12)
            setStyles(next)
            saveStyles(next)
            flash(currentLang() === 'zh' ? `已学习「${name}」` : `Learned “${name}”`)
          }
          reader.readAsText(file, 'utf-8')
        })
      }

      /** 直接拿当前文稿当样本学一份（Markdown 符号在分析前会被洗掉）。 */
      const learnFromDraft = () => {
        const zh = currentLang() === 'zh'
        if (!markdown.trim()) {
          flash(zh ? '文稿是空的' : 'Draft is empty')
          return
        }
        const profile = {
          id: 's' + Date.now().toString(36),
          name: zh ? '当前文稿' : 'Current draft',
          createdAt: Date.now(),
          samples: 1,
          stats: analyzeStyle(markdown),
        }
        const next = [profile, ...styles].slice(0, 12)
        setStyles(next)
        saveStyles(next)
        flash(zh ? '已按当前文稿学习' : 'Learned from the current draft')
      }

      /** 读公众号链接：宿主侧抓取（浏览器端会被 CORS 挡住），失败给出原因。 */
      const fetchFromLink = async () => {
        const zh = currentLang() === 'zh'
        const url = String(linkUrl || '').trim()
        if (!/^https?:\/\//i.test(url)) {
          flash(zh ? '先填一个 http(s) 链接' : 'Enter an http(s) link first')
          return
        }
        flash(zh ? '正在读取…' : 'Fetching…')
        try {
          const response = await fetch(`${ROUTE}/fetch`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: JSON.stringify({ url }),
          })
          const body = await response.json()
          if (!body || body.ok !== true) {
            flash(String(body?.message || body?.error || 'fetch-failed'))
            return
          }
          const text = String(body.value?.text || '')
          if (!text.trim()) {
            flash(zh ? '没取到正文' : 'No article text found')
            return
          }
          if (markdown.trim()) {
            const proceed = await askConfirm({
              title: t('styleLinkConflictTitle'),
              message: `${t('styleLinkConflictBody')}${markdown.length} → ${text.length}`,
              primary: t('replaceDraft'),
              secondary: t('appendText'),
            })
            if (proceed === true) setMarkdown(text)
            else if (proceed === 'secondary') setMarkdown(`${markdown.trimEnd()}\n\n${text}`)
            else return
          } else {
            setMarkdown(text)
          }
          setLinkUrl('')
          flash(zh ? `已读入 ${text.length} 字` : `Imported ${text.length} chars`)
        } catch (error) {
          console.error('[dsh-wechat-tool] 读取链接失败：', error)
          flash(zh ? '读取失败' : 'Fetch failed')
        }
      }

      /** 用某份档案生成改写 prompt，复制到剪贴板（面板拿不到 composer，复制最稳）。 */
      const useStyle = async (profile) => {
        const prompt = buildStylePrompt(profile, markdown)
        try {
          if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(prompt)
          flash(currentLang() === 'zh' ? '改写指令已复制，粘到对话里让 Agent 改' : 'Prompt copied — paste it into the chat')
        } catch {
          flash(currentLang() === 'zh' ? '复制失败，请手动选中文稿' : 'Copy failed')
        }
      }

      /** 把当前正文写回当前文稿，然后切换。 */
      const switchDraft = (id) => {
        const data = draftsRef.current
        if (id === data.activeId) return
        const items = data.items.map((item) => (item.id === data.activeId ? { ...item, markdown, updatedAt: Date.now() } : item))
        const target = items.find((item) => item.id === id)
        if (!target) return
        const next = { activeId: id, items }
        setDrafts(next)
        saveDrafts(next)
        resetHistory()
        setMarkdown(target.markdown)
        setOnboarded(true)
      }

      /** 新建一篇空文稿（默认「文稿 N」）。 */
      const createDraft = () => {
        const data = draftsRef.current
        const items = data.items.map((item) => (item.id === data.activeId ? { ...item, markdown, updatedAt: Date.now() } : item))
        const index = items.length + 1
        const draft = { id: newDraftId(), name: `${t('draftWord')} ${index}`, markdown: '', updatedAt: Date.now() }
        const next = { activeId: draft.id, items: [...items, draft] }
        setDrafts(next)
        saveDrafts(next)
        resetHistory()
        setMarkdown('')
        setOnboarded(true)
      }

      const shiftMonth = (delta) => {
        setCalMonth((current) => {
          const base = new Date(current.year, current.month + delta, 1)
          return { year: base.getFullYear(), month: base.getMonth() }
        })
      }

      /** 生成月视图格子：周一开头，补齐前后空位，标出今天。 */
      const buildMonthCells = (month) => {
        const first = new Date(month.year, month.month, 1)
        const offset = (first.getDay() + 6) % 7
        const todayISO = dateKey(new Date())
        const cells = []
        for (let i = 0; i < 42; i += 1) {
          const date = new Date(month.year, month.month, 1 - offset + i)
          const iso = dateKey(date)
          cells.push({
            key: iso,
            iso,
            day: date.getDate(),
            inMonth: date.getMonth() === month.month,
            isToday: iso === todayISO,
            items: drafts.items.filter((item) => item.date === iso),
          })
        }
        return cells
      }

      /** 给文稿排期（date 传空字符串即取消）。 */
      const setDraftDate = (id, date) => {
        const clean = /^\d{4}-\d{2}-\d{2}$/.test(date || '') ? date : ''
        const next = {
          ...draftsRef.current,
          items: draftsRef.current.items.map((item) => (item.id === id ? { ...item, date: clean } : item)),
        }
        setDrafts(next)
        saveDrafts(next)
      }

      const renameDraft = (id, name) => {
        const clean = String(name || '').trim().slice(0, 40)
        if (!clean) return
        const next = { ...draftsRef.current, items: draftsRef.current.items.map((item) => (item.id === id ? { ...item, name: clean } : item)) }
        setDrafts(next)
        saveDrafts(next)
      }

      const deleteDraft = (id) => {
        const data = draftsRef.current
        const items = data.items.filter((item) => item.id !== id)
        const next = { activeId: items.some((item) => item.id === data.activeId) ? data.activeId : items[0] ? items[0].id : '', items }
        setDrafts(next)
        saveDrafts(next)
        resetHistory()
        if (next.activeId) {
          const target = items.find((item) => item.id === next.activeId)
          setMarkdown(target ? target.markdown : '')
        } else {
          setMarkdown('')
        }
      }

      /** 改第 index 个自定义颜色（十六进制由调用方保证合法）。 */
      const updateCustomColor = (index, value) => {
        const color = parseColor(value)
        if (!color) return
        const next = customPalette.slice()
        next[index] = color
        setCustomPalette(next)
        saveCustomPalette(next)
        setPaletteId('custom')
      }

      const addCustomColor = () => {
        if (customPalette.length >= 6) return
        const next = customPalette.concat(['#c9c9c9'])
        setCustomPalette(next)
        saveCustomPalette(next)
        setPaletteId('custom')
      }

      const removeCustomColor = (index) => {
        if (customPalette.length <= 2) return
        const next = customPalette.filter((_, i) => i !== index)
        setCustomPalette(next)
        saveCustomPalette(next)
      }

      const resetCustomPalette = () => {
        const next = PALETTE_DEFAULT.slice()
        setCustomPalette(next)
        saveCustomPalette(next)
        setPaletteId('custom')
      }

      /** 导入动态 SVG：归一化后存起来（按当前模式处理动画） */
      const importMotion = (file) => {
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          const raw = String(reader.result || '')
          const svg = normalizeMotion(raw, motionMode)
          if (!/^<svg/i.test(svg)) {
            flash(t('motionBadFile'))
            return
          }
          const item = {
            id: 'm' + Date.now().toString(36),
            name: String(file.name || '动效').replace(/\.svg$/i, '').slice(0, 24),
            mode: motionMode,
            svg,
            at: Date.now(),
          }
          const next = [item, ...motions].slice(0, MOTION_LIMIT)
          setMotions(next)
          if (!saveMotions(next)) flash(t('quotaFull'))
          else flash(t('motionAdded'))
        }
        reader.readAsText(file, 'utf-8')
      }

      const insertMotion = (item) => {
        insertSnippet({ md: `\n::: motion ${item.id}\n:::\n` })
        setPop('')
      }

      /** 动效走独立通道：复制 <section> 包裹的代码，粘贴时不能用主复制按钮 */
      const copyMotionCode = async (item) => {
        const code = motionMarkup(item)
        try {
          await navigator.clipboard.writeText(code)
          flash(t('motionCopied'))
        } catch {
          flash(t('copyFailed'))
        }
      }

      const removeMotion = async (item) => {
        const proceed = await askConfirm({
          title: t('remove'),
          message: t('motionDeleteConfirm', item.name),
          primary: t('remove'),
          danger: true,
        })
        if (!proceed) return
        const next = motions.filter((entry) => entry.id !== item.id)
        setMotions(next)
        saveMotions(next)
      }

      /** 粘贴图片：上传到宿主 images/，正文里插入本地地址（预览可见，发布前需上传素材库） */
      const handlePasteImage = (event) => {
        const items = event.clipboardData && event.clipboardData.items
        if (!items) return
        for (const item of items) {
          if (!item.type || item.type.indexOf('image/') !== 0) continue
          const blob = item.getAsFile()
          if (!blob) continue
          event.preventDefault()
          if (blob.size > 3 * 1024 * 1024) {
            flash(t('imageTooLarge'))
            return
          }
          const reader = new FileReader()
          reader.onload = async () => {
            try {
              const res = await fetch(`${ROUTE}/image`, {
                method: 'POST',
                headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
                body: JSON.stringify({ dataUrl: String(reader.result || '') }),
              })
              if (!res.ok) {
                flash(t('imageFailed'))
                return
              }
              const payload = await res.json()
              const url = payload && payload.value && payload.value.url
              if (!url) {
                flash(t('imageFailed'))
                return
              }
              insertSnippet({ md: `![](${url})` })
              flash(t('imageStored'))
            } catch {
              flash(t('imageFailed'))
            }
          }
          reader.readAsDataURL(blob)
          return
        }
      }

      /** 拉取宿主已存图片列表 */
      const loadImages = async () => {
        try {
          const res = await fetch(`${ROUTE}/images`, { headers: { 'x-wt-client': 'wechat-typeset' } })
          if (!res.ok) return
          const payload = await res.json()
          const value = (payload && payload.value) || {}
          setImgList(Array.isArray(value.items) ? value.items : [])
          setImgTotal(typeof value.total === 'number' ? value.total : 0)
        } catch {
          /* 拿不到就当空 */
        }
      }

      /** 打开图片目录（路径由宿主决定，前端不传路径） */
      const openImageDir = async () => {
        try {
          await fetch(`${ROUTE}/images/open`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: '{}',
          })
        } catch {
          flash(t('imgOpenFailed'))
        }
      }

      const deleteImage = async (item) => {
        const yes = await askConfirm({
          title: t('remove'),
          message: t('imgDeleteConfirm', item.name),
          primary: t('remove'),
          danger: true,
        })
        if (!yes) return
        try {
          await fetch(`${ROUTE}/images/delete`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: JSON.stringify({ name: item.name }),
          })
          loadImages()
        } catch {
          flash(t('imgDeleteFailed'))
        }
      }

      /** 把正文里的本机图片地址换成用户填的 mmbiz 链接 */
      const applyImgReplace = () => {
        let next = markdown
        let changed = 0
        Object.keys(imgReplace).forEach((local) => {
          const target = String(imgReplace[local] || '').trim()
          if (!target) return
          if (next.indexOf(local) === -1) return
          next = next.split(local).join(target)
          changed += 1
        })
        if (!changed) {
          flash(t('imgReplaceEmpty'))
          return
        }
        commit(next)
        setImgReplace({})
        flash(t('imgReplaced', changed))
      }

      /* ---------- 标题装饰：把面板里的选择拼成 ::: hdeco 配置 ---------- */
      const hdShapes = [
        { id: 'none', label: '不要装饰' },
        { id: 'rect', label: '矩形渐变' },
        { id: 'circle', label: '圆形渐变' },
        { id: 'pill', label: '胶囊渐变' },
        { id: 'diamond', label: '菱形' },
        { id: 'ring', label: '圆环' },
        { id: 'stripe', label: '条纹' },
        { id: 'dots', label: '点阵' },
        { id: 'glow', label: '光晕' },
        { id: 'flower-css', label: '小花（纯 CSS）' },
        { id: 'flower', label: '小花（装饰库）' },
        { id: 'custom', label: '自定义 SVG' },
      ]
      const hdRecipes = [
        { id: 'classic', name: '经典竖线' },
        { id: 'underline', name: '简洁下划线' },
        { id: 'badge', name: '淡底色块' },
        { id: 'card-bar-tail', name: '白卡·方块' },
        { id: 'card-circle', name: '白卡·圆点' },
        { id: 'card-pill', name: '白卡·胶囊' },
        { id: 'card-flower', name: '白卡·小花' },
      ]

      /** 面板状态 → hdeco 配置对象（自定义一个 cur 配方，叠加右侧装饰参数） */
      const buildHdeco = () => {
        const base = (vendor.heading && vendor.heading.recipes && vendor.heading.recipes[hdPreset]) || { id: hdPreset, layout: 'classic' }
        const recipe = JSON.parse(JSON.stringify(base))
        recipe.id = 'cur'
        recipe.name = '我的标题样式'
        if (hdShape === 'none') {
          delete recipe.tail
        } else {
          const tail = {
            show: true,
            width: hdWidth + 'px',
            from: '%MAIN%',
            to: '%MAIN_SOFT%',
            margin: '0 8px',
          }
          if (hdShape === 'rect' || hdShape === 'circle' || hdShape === 'pill') {
            tail.shape = hdShape
            tail.height = hdShape === 'circle' ? hdWidth + 'px' : hdShape === 'pill' ? '10px' : '18px'
          } else if (hdShape === 'custom') {
            tail.shape = 'deco'
            tail.deco = hdCustom
            tail.width = hdWidth + 'px'
            tail.height = hdWidth + 'px'
            tail.color = '%MAIN%'
            tail.color2 = '%MAIN_SOFT%'
          } else if (hdShape === 'flower') {
            tail.shape = 'deco'
            tail.deco = 'flower'
            tail.width = '42px'
            tail.height = '42px'
            tail.color = '%MAIN%'
            tail.color2 = '%MAIN_SOFT%'
          } else {
            tail.shape = 'css'
            tail.height = hdWidth + 'px'
            tail.from = '%MAIN%'
            tail.to = '%MAIN_SOFT%'
            tail.css = { preset: hdShape === 'flower-css' ? 'flower' : hdShape }
          }
          if (hdFront) tail.front = true
          if (hdDx) tail.dx = hdDx + 'px'
          if (hdDy) tail.dy = hdDy + 'px'
          recipe.tail = tail
        }
        const levels = {}
        hdLevels.forEach((lv) => { levels[lv] = 'cur' })
        return { levels, recipes: { cur: recipe } }
      }

      /** 配方缩略图：用 CSS 画「结构示意」，小尺寸下比缩放真渲染清楚得多 */
      function HdThumb(props) {
        const id = String(props.id || '')
        const isCard = id.indexOf('card-') === 0
        const tail = id === 'card-bar-tail' ? 'rect' : id === 'card-circle' ? 'circle' : id === 'card-pill' ? 'pill' : id === 'card-flower' ? 'flower' : ''
        const isBadge = id === 'badge'
        const isUnderline = id === 'underline'
        return h(
          'span',
          { className: 'wt-ht' + (isCard ? ' is-card' : '') + (isBadge ? ' is-badge' : '') },
          isCard
            ? h('span', { className: 'wt-ht-bar' })
            : isUnderline
              ? null
              : h('span', { className: 'wt-ht-bar' }),
          h(
            'span',
            { className: 'wt-ht-body' },
            h('span', { className: 'wt-ht-line is-title' }),
            h('span', { className: 'wt-ht-line is-sub' }),
            isUnderline ? h('span', { className: 'wt-ht-rule' }) : null,
          ),
          tail
            ? h('span', { className: 'wt-ht-tail is-' + tail })
            : null,
        )
      }

      const hdConfig = buildHdeco()
      // 预览要按当前选中的级别画：只选 h3 时还画 h2，就会「看起来没反应」
      const hdPreviewHtml = (() => {
        try {
          const cfgJson = JSON.stringify(hdConfig)
          const levels = hdLevels.length ? hdLevels : ['h2']
          const sample = levels.map((lv) => '#'.repeat(Number(lv.slice(1))) + ' 这一节讲什么').join('\n\n')
          const src = '::: hdeco\n' + cfgJson + '\n:::\n\n' + sample + '\n'
          const out = vendor.render.render(src, themeObj, {})
          return out || ''
        } catch {
          return ''
        }
      })()

      /** 文稿里的标题清单（用于「只改一个标题」） */
      const hdHeadings = (() => {
        const list = []
        const lines = markdown.split('\n')
        let inFence = false
        for (let i = 0; i < lines.length; i += 1) {
          const line = lines[i]
          if (/^\s*```/.test(line)) {
            inFence = !inFence
            continue
          }
          if (inFence) continue
          const m = /^(#{1,6})\s+(.*)$/.exec(line)
          if (m) {
            list.push({
              line: i,
              level: m[1].length,
              text: m[2].replace(/\s*:h\[[^\]]*\]:\s*/g, '').trim(),
            })
          }
        }
        return list
      })()

      /** 读取文稿里已有的 hdeco 配置（没有就返回空壳） */
      const readHdeco = () => {
        const re = /^::: hdeco[\s\S]*?^:::[ \t]*$/m
        const hit = re.exec(markdown)
        if (!hit) return { levels: {}, recipes: {} }
        const body = hit[0].replace(/^::: hdeco\s*/, '').replace(/\n?:::\s*$/, '')
        try {
          const parsed = JSON.parse(body)
          return parsed && typeof parsed === 'object' ? parsed : { levels: {}, recipes: {} }
        } catch {
          return { levels: {}, recipes: {} }
        }
      }

      /** 把配置块写回文稿（替换已有块，或插到最前面） */
      const writeHdeco = (cfg) => {
        const block = '::: hdeco\n' + JSON.stringify(cfg, null, 2) + '\n:::\n'
        const re = /^::: hdeco[\s\S]*?^:::[ \t]*$/m
        return re.test(markdown) ? markdown.replace(re, block.replace(/\n$/, '')) : block + '\n' + markdown
      }

      /** 写入文稿：替换已有 hdeco 块，或插到最前面 */
      const applyHdeco = () => {
        const next = writeHdeco(hdConfig)
        const missing = hdLevels.filter(
          (lv) => !new RegExp('^' + '#'.repeat(Number(lv.slice(1))) + '\\s+', 'm').test(markdown),
        )
        commit(next)
        setPop('')
        if (missing.length) flash(t('hdNoHeading', missing.join(' / ')))
        else flash(t('hdApplied'))
      }

      /** 只给某一个标题应用（自定义配方 + :h[id]: 覆盖），其余标题不动 */
      const applyHdecoToOne = () => {
        const idx = Number(hdSingle)
        const heading = hdHeadings[idx]
        if (!heading) {
          flash(t('hdPickHeading'))
          return
        }
        const rid = 'one' + Date.now().toString(36).slice(-5)
        const cfg = readHdeco()
        cfg.recipes = cfg.recipes || {}
        cfg.recipes[rid] = hdConfig.recipes.cur
        cfg.levels = cfg.levels || {}

        // 用「原始整行 + 它是第几个同名行」定位，避免行号平移、也避免同名标题打错
        const srcLines = markdown.split('\n')
        const origLine = srcLines[heading.line] || ''
        const nthSame = srcLines.slice(0, heading.line).filter((line) => line === origLine).length
        const lines = writeHdeco(cfg).split('\n')
        let seen = 0
        let target = -1
        for (let i = 0; i < lines.length; i += 1) {
          if (lines[i] === origLine) {
            if (seen === nthSame) {
              target = i
              break
            }
            seen += 1
          }
        }
        if (target < 0) {
          flash(t('hdPickHeading'))
          return
        }
        const marker = ' :h[' + rid + ']:'
        lines[target] = lines[target].replace(/\s*:h\[[^\]]*\]:\s*/g, '').replace(/\s*$/, '') + marker
        commit(lines.join('\n'))
        setPop('')
        flash(t('hdOneApplied', heading.text.slice(0, 16)))
      }

      /** 只给当前光标所在标题加单段覆盖 */
      const applyHdecoInline = () => {
        insertSnippet({ md: ' :h[' + hdPreset + ']:' })
        setPop('')
        flash(t('hdInlineApplied'))
      }

      /** 重新读一遍自定义装饰库 */
      const loadCustomDecos = () => {
        try {
          const list = (vendor.decorations && vendor.decorations.custom && vendor.decorations.custom.list()) || []
          setHdCustomList(list.map((x) => ({ id: x.id, name: x.name || x.id })))
          if (!hdCustom && list.length) setHdCustom(list[0].id)
        } catch {
          setHdCustomList([])
        }
      }

      /** 面板里直接上传一个 SVG 当右侧装饰 */
      const uploadHdSvg = (file) => {
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          try {
            const prepared = vendor.decorations.custom.prepare(String(reader.result || ''), [], { maxH: 160, maxW: 200 })
            if (!prepared || !prepared.svg) {
              flash(t('hdSvgBad'))
              return
            }
            const name = String(file.name || '自定义装饰').replace(/\.svg$/i, '').slice(0, 20)
            const id = vendor.decorations.custom.add(name, prepared.svg, { maxH: 160, maxW: 200 })
            setHdCustom(id)
            setHdShape('custom')
            loadCustomDecos()
            flash(t('hdSvgAdded'))
          } catch {
            flash(t('hdSvgBad'))
          }
        }
        reader.readAsText(file, 'utf-8')
      }

      const exportHdJson = async () => {
        try {
          await navigator.clipboard.writeText(JSON.stringify(hdConfig, null, 2))
          flash(t('hdExported'))
        } catch {
          flash(t('copyFailed'))
        }
      }

      const importHdJson = () => {
        const raw = String(hdImport || '').trim()
        if (!raw) {
          flash(t('hdImportEmpty'))
          return
        }
        try {
          const cfg = JSON.parse(raw)
          if (!cfg || typeof cfg !== 'object' || !cfg.levels) throw new Error('bad')
          const block = '::: hdeco\n' + JSON.stringify(cfg, null, 2) + '\n:::\n'
          const re = /^::: hdeco[\s\S]*?^:::[ \t]*$/m
          commit(re.test(markdown) ? markdown.replace(re, block.replace(/\n$/, '')) : block + '\n' + markdown)
          setHdImport('')
          setPop('')
          flash(t('hdImported'))
        } catch {
          flash(t('hdImportBad'))
        }
      }

      const removeStyle = (id) => {
        const next = styles.filter((item) => item.id !== id)
        setStyles(next)
        saveStyles(next)
      }

      const onCopy = async () => {
        if (!rendered.html) return
        // ≥8 MB 先确认：粘贴后微信还会重写 DOM，体积会再涨，不能贴着 10 MB 才提醒
        if (volume.ratio >= 0.8) {
          const zh = currentLang() === 'zh'
          const fmt = vendor.checker.formatBytes
          const biggest = (volume.top && volume.top[0]) || null
          const detail = biggest
            ? zh
              ? `最大一块 ${fmt(biggest.bytes)}，位于正文 ${Math.round((biggest.at || 0) * 100)}% 处。`
              : `Largest block ${fmt(biggest.bytes)} at ${Math.round((biggest.at || 0) * 100)}% of the body.`
            : ''
          const proceed = await askConfirm({
            title: t('copyRiskTitle'),
            message: zh
              ? `当前约 ${fmt(volume.bytes)}，上限约 ${fmt(volume.limit)}，粘贴后很可能提示超过 10 兆保存失败。\n${detail}`
              : `About ${fmt(volume.bytes)} of a ${fmt(volume.limit)} limit — pasting may fail.\n${detail}`,
            primary: zh ? '仍然复制' : 'Copy anyway',
            danger: true,
          })
          if (!proceed) return
        }
        // 正文里还有本机图片时先提醒：它们粘到公众号会失效
        const localImgs = Array.from(new Set(markdown.match(/\/dsh-wechat-tool\/img\/[a-f0-9]{16,64}\.(?:png|jpg|gif|webp)/g) || []))
        if (localImgs.length) {
          const proceed = await askConfirm({
            title: t('imgWarnTitle'),
            message: t('imgWarnBody', localImgs.length),
            primary: t('imgWarnGo'),
            secondary: t('copyAnyway'),
          })
          if (!proceed) {
            setPop('images')
            return
          }
        }
        const ok = await copyRichText(rendered.html, markdown)
        setCopied(ok ? 'copied' : 'copyFailed')
        if (ok) {
          setShowCopyTip(true)
          setTimeout(() => setShowCopyTip(false), 9000)
        }
        setTimeout(() => setCopied(''), 2400)
      }

      const readFile = (file) => {
        if (!file) return
        // .docx 是二进制：走宿主解析，不走 readAsText
        if (/\.docx$/i.test(file.name || '')) {
          const binReader = new FileReader()
          binReader.onload = async () => {
            try {
              const buffer = binReader.result
              const bytes = new Uint8Array(buffer)
              let binary = ''
              for (let i = 0; i < bytes.length; i += 1) binary += String.fromCharCode(bytes[i])
              const res = await fetch(`${ROUTE}/import-docx`, {
                method: 'POST',
                headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
                body: JSON.stringify({ base64: btoa(binary) }),
              })
              if (!res.ok) {
                flash(t('docxFailed'))
                return
              }
              const payload = await res.json()
              const value = (payload && payload.value) || {}
              if (!value.markdown) {
                flash(t('docxFailed'))
                return
              }
              commit(value.markdown)
              setOnboarded(true)
              flash(t('docxImported', value.headings || 0, value.paragraphs || 0))
            } catch {
              flash(t('docxFailed'))
            }
          }
          binReader.readAsArrayBuffer(file)
          return
        }
        const reader = new FileReader()
        reader.onload = () => {
          const text = String(reader.result || '')
          const isHtml = /\.html?$/i.test(file.name || '')
          if (isHtml) {
            try {
              commit(vendor.markdown.htmlToMarkdown(text))
            } catch {
              commit(text)
            }
            // HTML 里的内联样式表达不进 Markdown，必须说清楚，否则用户以为工具坏了
            flash(t('importHtmlHint'))
          } else {
            commit(text)
          }
          setOnboarded(true)
        }
        reader.readAsText(file, 'utf-8')
      }

      /** 从剪贴板读纯文本 —— 把对话里复制的内容一步搬进来。 */
      const readClipboard = async () => {
        try {
          if (!navigator.clipboard?.readText) {
            flash(currentLang() === 'zh' ? '当前环境不支持读剪贴板' : 'Clipboard read unsupported')
            return
          }
          const text = await navigator.clipboard.readText()
          if (text && text.trim() && markdown.trim()) {
            // 和「导入到公众号助手」用同一个弹窗，行为一致
            setClipConflict(text)
            return
          }
          if (!text || !text.trim()) {
            flash(currentLang() === 'zh' ? '剪贴板是空的' : 'Clipboard is empty')
            return
          }
          commit(text)
          setOnboarded(true)
          flash(currentLang() === 'zh' ? `已读入 ${text.length} 字` : `Imported ${text.length} chars`)
        } catch (error) {
          console.error('[dsh-wechat-tool] 读剪贴板失败：', error)
          flash(currentLang() === 'zh' ? '读剪贴板被拒绝' : 'Clipboard read denied')
        }
      }

      /** 上传自定义 SVG：交给 vendor 归一化（剥 script、套尺寸），存进 localStorage。 */
      const addCustomDeco = (file) => {
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          const raw = String(reader.result || '')
          try {
            const custom = vendor.decorations?.custom
            if (!custom || typeof custom.add !== 'function') throw new Error('no custom api')
            const name = String(file.name || 'custom.svg').replace(/\.svg$/i, '').slice(0, 24)
            // 先归一化：剥离 XML 声明/注释/外层 div，套上 width/height（很多下载的 SVG 只有 viewBox）
            let svg = raw
            try {
              const prepared = custom.prepare(raw, [], {})
              if (prepared && typeof prepared.svg === 'string' && prepared.svg) svg = prepared.svg
            } catch {
              /* 归一化失败就按原样继续，交给 validate 报错 */
            }
            // 分割线模式：先缩到合适尺寸，再在两侧补横线并居中（原项目 addLines 就是干这个的）
            if (decoMode === 'divider') {
              try {
                const notes = []
                const sized = custom.fitSize ? custom.fitSize(svg, notes, {}) : svg
                if (typeof sized === 'string' && sized) svg = sized
                const lined = custom.addLines ? custom.addLines(svg, notes, {}) : svg
                if (typeof lined === 'string' && lined) svg = lined
              } catch (error) {
                console.error('[dsh-wechat-tool] 分割线处理失败：', error)
              }
            }
            const problem = typeof custom.validate === 'function' ? custom.validate(svg) : null
            if (problem) {
              flash(String(problem))
              return
            }
            const id = custom.add(name, svg, {})
            // 单块体积提醒：让用户在上传那一刻就知道它有多重
            const rawBytes = (() => {
              try {
                return new Blob([svg]).size
              } catch {
                return svg.length
              }
            })()
            if (rawBytes > 32 * 1024) {
              const mb = (rawBytes / 1024).toFixed(0)
              const wouldReach = Math.max(1, Math.floor((10 * 1024 * 1024) / rawBytes))
              flash(
                currentLang() === 'zh'
                  ? `这块约 ${mb} KB，全文用 ${wouldReach} 块就会达到 10 MB 上限`
                  : `This block is ~${mb} KB; ${wouldReach} of them reach the 10 MB limit`,
              )
            } else {
              flash(currentLang() === 'zh' ? `已添加「${name}」` : `Added “${name}”`)
            }
            // 分割线一定是块级；行内模式才是跟随文字
            setCustomDecos(safeCustomList())
            insertSnippet({ md: decoMode === 'inline' ? `:deco[${id}]:` : `\n::: deco ${id}\n:::\n`, inline: decoMode === 'inline' })
          } catch (error) {
            console.error('[dsh-wechat-tool] 自定义 SVG 失败：', error)
            flash(currentLang() === 'zh' ? '这个 SVG 处理失败' : 'Could not process this SVG')
          }
        }
        reader.readAsText(file, 'utf-8')
      }

      const removeCustomDeco = (id) => {
        try {
          vendor.decorations?.custom?.remove?.(id)
          setCustomDecos(safeCustomList())
        } catch (error) {
          console.error('[dsh-wechat-tool] 删除自定义装饰失败：', error)
        }
      }

      const exportBackup = () => {
        const payload = {
          app: 'dsh-wechat-typeset',
          version: 1,
          exportedAt: new Date().toISOString(),
          prefs: { template: look ? look.id : '', size, palette: paletteId, onboarded },
          doc: { markdown },
          drafts: draftsRef.current,
          customPalette,
          customDecorations: safeCustomList(),
          styleProfiles: styles,
        }
        try {
          const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' })
          const url = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = url
          a.download = `wechat-typeset-${new Date().toISOString().slice(0, 10)}.json`
          document.body.appendChild(a)
          a.click()
          a.remove()
          setTimeout(() => URL.revokeObjectURL(url), 4000)
        } catch (error) {
          console.error('[dsh-wechat-tool] 导出失败：', error)
        }
        setPop('')
      }

      const importBackup = async (file) => {
        if (!file) return
        // 导入会整块替换文稿与设置：先问，再把当前数据存一份快照
        const proceed = await askConfirm({
          title: t('importBackupTitle'),
          message: t('importBackupBody'),
          primary: t('importBackupOk'),
          danger: true,
          hint: t('importBackupHint'),
        })
        if (!proceed) return
        try {
          const snapshot = JSON.stringify({ at: Date.now(), drafts: draftsRef.current, palette: customPalette, styles })
          window.localStorage?.setItem(`dsh-wechat-typeset.drafts.v1.bak.${Date.now()}`, snapshot)
        } catch {
          /* 快照存不下不阻断，但下面的校验才是硬门槛 */
        }
        const reader = new FileReader()
        reader.onload = () => {
          try {
            const data = JSON.parse(String(reader.result || '{}'))
            if (data && data.app && data.app !== 'dsh-wechat-typeset' && data.app !== 'dsh-wechat-tool') {
              flash(t('importBackupWrongApp'))
              return
            }
            const prefs = data.prefs || {}
            resetHistory()
            if (typeof data.doc?.markdown === 'string') commit(data.doc.markdown)
            if (typeof prefs.size === 'number' && prefs.size >= 12 && prefs.size <= 20) setSize(prefs.size)
            if (typeof prefs.palette === 'string') setPaletteId(prefs.palette)
            if (typeof prefs.template === 'string' && prefs.template) {
              const tpl = templateList().find((item) => item.id === prefs.template)
              if (tpl) setLook(tpl)
            }
            if (data.drafts && Array.isArray(data.drafts.items)) {
              const items = data.drafts.items
                .filter((item) => item && typeof item.id === 'string')
                .slice(0, 40)
                .map((item) => ({
                  id: item.id,
                  name: String(item.name || '文稿').slice(0, 40),
                  markdown: typeof item.markdown === 'string' ? item.markdown.slice(0, 400000) : '',
                  updatedAt: typeof item.updatedAt === 'number' ? item.updatedAt : Date.now(),
                  date: typeof item.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(item.date) ? item.date : '',
                }))
              const activeId = items.some((item) => item.id === data.drafts.activeId)
                ? data.drafts.activeId
                : items[0]
                  ? items[0].id
                  : ''
              const restored = { activeId, items }
              setDrafts(restored)
              saveDrafts(restored)
            }
            if (Array.isArray(data.customPalette) && data.customPalette.length) {
              const colors = data.customPalette.map((c) => parseColor(c)).filter(Boolean).slice(0, 6)
              if (colors.length) {
                setCustomPalette(colors)
                saveCustomPalette(colors)
              }
            }
            if (Array.isArray(data.styleProfiles)) {
              const restored = data.styleProfiles.filter((item) => item && item.id && item.stats).slice(0, 12)
              setStyles(restored)
              saveStyles(restored)
            }
            if (Array.isArray(data.customDecorations)) {
              try {
                // 备份里的 SVG 同样当不可信输入：逐条归一化 + 校验 + 限量，别把恶意/超大块塞进 localStorage
                const clean = []
                for (const item of data.customDecorations.slice(0, 40)) {
                  if (!item || typeof item.tpl !== 'string') continue
                  const prepared = vendor.decorations.custom.prepare(item.tpl, [], {})
                  const svg = prepared && typeof prepared.svg === 'string' ? prepared.svg : item.tpl
                  if (svg.length > 262144) continue
                  if (vendor.decorations.custom.validate(svg)) continue
                  clean.push({ id: String(item.id || `custom_${clean.length}`), name: String(item.name || '导入').slice(0, 24), tpl: svg })
                }
                vendor.decorations.custom.save(clean)
                setCustomDecos(safeCustomList())
              } catch {
                /* 备份里的自定义装饰坏掉不影响正文导入 */
              }
            }
            setOnboarded(true)
          } catch (error) {
            console.error('[dsh-wechat-tool] 导入失败：', error)
            flash(currentLang() === 'zh' ? '备份文件无法解析' : 'Backup file is not valid JSON')
          }
        }
        reader.readAsText(file, 'utf-8')
      }

      /** 导出成品 HTML：交给 wechat-publisher 之类的技能直发草稿箱。 */
      const exportHtml = () => {
        if (!rendered.html) return
        try {
          const doc = `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>公众号助手</title></head><body>${rendered.html}</body></html>`
          const blob = new Blob([doc], { type: 'text/html;charset=utf-8' })
          const url = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = url
          a.download = `wechat-typeset-${new Date().toISOString().slice(0, 10)}.html`
          document.body.appendChild(a)
          a.click()
          a.remove()
          setTimeout(() => URL.revokeObjectURL(url), 4000)
        } catch (error) {
          console.error('[dsh-wechat-tool] 导出 HTML 失败：', error)
        }
        setPop('')
      }

      const riskDot = volume.ratio >= 0.8 ? 'wt-dot wt-dot-bad' : volume.ratio >= 0.6 ? 'wt-dot wt-dot-warn' : 'wt-dot'
      const issueCount = rendered.issues.length

      const onboarding = !onboarded && empty
        ? h(
            'div',
            { className: 'wt-onboard' },
            h('h3', null, t('onboardTitle')),
            h('p', null, t('onboardTip')),
            h(
              'div',
              { className: 'wt-steps' },
              [t('onboardStep1'), t('onboardStep2'), t('onboardStep3')].map((line, index) =>
                h(
                  'div',
                  { className: 'wt-step', key: `s${index}` },
                  h('span', { className: 'wt-step-n' }, String(index + 1)),
                  h('span', null, line),
                ),
              ),
            ),
            h(
              'div',
              { className: 'wt-onboard-actions' },
              h('button', { type: 'button', className: 'wt-btn wt-btn-primary', onClick: () => { commit(SAMPLE); setOnboarded(true) } }, t('onboardStart')),
              h('button', { type: 'button', className: 'wt-btn', onClick: () => setOnboarded(true) }, t('onboardBlank')),
              h('button', { type: 'button', className: 'wt-btn', style: { border: 'none' }, onClick: () => setOnboarded(true) }, t('onboardDismiss')),
            ),
            h('p', { style: { marginBottom: 8 } }, t('onboardPick')),
            h(
              'div',
              { className: 'wt-tpl-list' },
              templates.map((tpl) =>
                h(
                  'button',
                  { type: 'button', className: 'wt-tpl', key: tpl.id, onClick: () => applyTemplate(tpl.id) },
                  h('b', null, tpl.name),
                  h('span', null, tpl.desc || ''),
                ),
              ),
            ),
          )
        : null

      const railGroups = [
        ...ELEMENTS.map((group, gi) => ({
          key: `e${gi}`,
          title: group.group,
          items: group.items.map((item) => ({ label: item.name, item })),
        })),
        { key: 'snips', title: t('snippets'), items: SNIPPETS.map((item) => ({ label: item.name, item })) },
        {
          key: 'decos',
          title: t('decos'),
          items: decorations.map((deco) => ({ label: deco.name, item: { md: `\n::: deco ${deco.id}\n:::\n` } })),
        },
      ]

      return h(
        'div',
        { className: 'wt-root' },
        h('style', null, CSS),
        guideOpen ? h(GuidePage, { onClose: () => setGuideOpen(false), t, flash }) : null,

        h(
          'div',
          { className: 'wt-head' },
          h(PanelIcon, { size: 18 }),
          h(
            'div',
            null,
            h('div', { className: 'wt-name' }, t('title')),
            h('div', { className: 'wt-sub' }, look ? `${t('template')} · ${look.name}` : t('subtitle')),
          ),
          h('div', { className: 'wt-spacer' }),
          h(
            'label',
            { className: 'wt-field' },
            t('draft'),
            h(Select, {
              value: drafts.activeId,
              onChange: (value) => switchDraft(value),
              options: drafts.items.map((item) => ({ value: item.id, label: item.name })),
            }),
            h(
              'button',
              { type: 'button', className: 'wt-btn wt-btn-icon', onClick: createDraft, title: t('draftNew') },
              '＋',
            ),
            h(
              'button',
              { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => togglePop('drafts'), title: t('draftManage') },
              '⋯',
            ),
            h(
              'button',
              { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => togglePop('calendar'), title: t('schedule') },
              h(IconCalendar),
            ),
          ),
          h(
            'label',
            { className: 'wt-field' },
            t('template'),
            h(Select, {
              value: look ? look.id : '',
              onChange: (value) => applyTemplate(value),
              options: [{ value: '', label: t('templateDefault') }].concat(templates.map((tpl) => ({ value: tpl.id, label: tpl.name }))),
            }),
          ),
          h(
            'label',
            { className: 'wt-field' },
            t('size'),
            h(Select, {
              value: String(size),
              onChange: (value) => setSize(Number(value)),
              options: SIZES.map((value) => ({ value: String(value), label: `${value}px` })),
            }),
          ),
          h(
            'label',
            { className: 'wt-field' },
            t('palette'),
            h(Select, {
              value: paletteId,
              onChange: (value) => {
                setPaletteId(value)
                if (value === 'custom') setPop('palette')
              },
              options: palettes.map((item) => ({ value: item.id, label: item.name })),
            }),
          ),
          h(
            'button',
            { type: 'button', className: 'wt-btn wt-btn-icon', onClick: undo, disabled: past.current.length === 0, title: t('undoHint') },
            h(IconUndo),
          ),
          h(
            'button',
            { type: 'button', className: 'wt-btn wt-btn-icon', onClick: redo, disabled: future.current.length === 0, title: t('redoHint') },
            h(IconRedo),
          ),
          h(
            'button',
            { type: 'button', className: 'wt-btn wt-btn-primary', onClick: onCopy, disabled: !rendered.html },
            copied === 'copied' ? t('copied') : copied === 'copyFailed' ? t('copyFailed') : t('copy'),
          ),
          h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('style') }, t('style')),
          h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('menu') }, t('more')),
          h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('help'), title: t('help') }, t('helpLabel')),
          h('button', { type: 'button', className: 'wt-btn', onClick: () => closePanel(), title: t('closeHint') }, t('close')),
        ),

        ask
          ? h(ConfirmDialog, {
              ...ask.options,
              open: true,
              onPrimary: () => {
                const resolve = ask.resolve
                setAsk(null)
                resolve(true)
              },
              onSecondary: ask.options.secondary
                ? () => {
                    const resolve = ask.resolve
                    setAsk(null)
                    resolve('secondary')
                  }
                : undefined,
              onCancel: () => {
                const resolve = ask.resolve
                setAsk(null)
                resolve(false)
              },
              onClose: () => {
                const resolve = ask.resolve
                setAsk(null)
                resolve(false)
              },
            })
          : null,

        h(ConfirmDialog, {
          open: !!clipConflict,
          title: t('clipTitle'),
          message: `${t('clipTitle')}: ${markdown.length} → ${clipConflict ? clipConflict.length : 0}`,
          hint: t('clipHint'),
          primary: t('replaceDraft'),
          secondary: t('appendText'),
          onPrimary: () => {
            commit(clipConflict || '')
            setOnboarded(true)
            setClipConflict(null)
            flash(t('clipDone'))
          },
          onSecondary: () => {
            commit(`${markdown.trimEnd()}\n\n${clipConflict || ''}`)
            setOnboarded(true)
            setClipConflict(null)
            flash(t('clipDone'))
          },
          onCancel: () => setClipConflict(null),
          onClose: () => setClipConflict(null),
        }),

        profileView
          ? h(
              'div',
              { className: 'wt-modal-backdrop', onClick: () => setProfileView(null) },
              h(
                'div',
                { className: 'wt-modal', onClick: (event) => event.stopPropagation() },
                h(
                  'div',
                  { className: 'wt-modal-head' },
                  h('span', { className: 'wt-modal-title' }, t('styleProfileTitle')),
                  h('div', { className: 'wt-spacer' }),
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-btn',
                      onClick: async () => {
                        try {
                          if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(profileView)
                          flash(t('styleCopied'))
                        } catch {
                          flash(t('copyFailed'))
                        }
                      },
                    },
                    t('copy'),
                  ),
                  h('button', { type: 'button', className: 'wt-btn', onClick: () => setProfileView(null) }, t('close')),
                ),
                h('pre', { className: 'wt-modal-body' }, profileView),
              ),
            )
          : null,

        pop === 'calendar'
          ? h(
              'div',
              { className: 'wt-cal-pop' },
              h(
                'div',
                { className: 'wt-cal-head' },
                h('button', { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => shiftMonth(-1), title: t('prevMonth') }, '‹'),
                h('span', { className: 'wt-cal-title' }, monthLabel(calMonth)),
                h('button', { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => shiftMonth(1), title: t('nextMonth') }, '›'),
                h('div', { className: 'wt-spacer' }),
                h(
                  'button',
                  {
                    type: 'button',
                    className: 'wt-btn',
                    onClick: () => {
                      const now = new Date()
                      setCalMonth({ year: now.getFullYear(), month: now.getMonth() })
                    },
                  },
                  t('today'),
                ),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h('div', { className: 'wt-cal-hint' }, t('scheduleHint')),
              h(
                'div',
                { className: 'wt-cal-week' },
                t('weekLabels')
                  .split(',')
                  .map((label, index) => h('span', { key: `${index}-${label}` }, label)),
              ),
              h(
                'div',
                { className: 'wt-cal-grid' },
                buildMonthCells(calMonth).map((cell) =>
                  h(
                    'div',
                    {
                      key: cell.key,
                      className: `wt-cal-cell${cell.inMonth ? '' : ' is-out'}${cell.isToday ? ' is-today' : ''}`,
                      onDragOver: (event) => event.preventDefault(),
                      onDrop: (event) => {
                        event.preventDefault()
                        const id = event.dataTransfer.getData('text/plain')
                        if (id) setDraftDate(id, cell.iso)
                      },
                    },
                    h('div', { className: 'wt-cal-day' }, String(cell.day)),
                    cell.items.map((item) =>
                      h(
                        'button',
                        {
                          type: 'button',
                          key: item.id,
                          className: drafts.activeId === item.id ? 'wt-cal-draft is-on' : 'wt-cal-draft',
                          draggable: true,
                          onDragStart: (event) => {
                            event.dataTransfer.setData('text/plain', item.id)
                            event.dataTransfer.effectAllowed = 'move'
                          },
                          onClick: () => {
                            switchDraft(item.id)
                            setPop('')
                          },
                          onDoubleClick: () => setDraftDate(item.id, ''),
                          title: t('scheduleChipHint'),
                        },
                        item.name,
                      ),
                    ),
                  ),
                ),
              ),
              h(
                'div',
                { className: 'wt-cal-foot' },
                h('span', { className: 'wt-cal-foot-label' }, t('unscheduled')),
                drafts.items.filter((item) => !item.date).length
                  ? drafts.items
                      .filter((item) => !item.date)
                      .map((item) =>
                        h(
                          'button',
                          {
                            type: 'button',
                            key: item.id,
                            className: 'wt-cal-draft',
                            draggable: true,
                            onDragStart: (event) => {
                              event.dataTransfer.setData('text/plain', item.id)
                              event.dataTransfer.effectAllowed = 'move'
                            },
                            onClick: () => switchDraft(item.id),
                          },
                          item.name,
                        ),
                      )
                  : h('span', { className: 'wt-cal-empty' }, t('allScheduled')),
              ),
            )
          : null,

        pop === 'drafts'
          ? h(
              'div',
              { className: 'wt-drafts-pop' },
              h(
                'div',
                { className: 'wt-palette-head' },
                h('span', { className: 'wt-palette-title' }, t('draftManage')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: createDraft }, t('draftNew')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h('div', { className: 'wt-palette-hint' }, t('draftManageHint')),
              drafts.items.map((item) =>
                h(
                  'div',
                  { className: 'wt-draft-row', key: item.id },
                  editingDraft === item.id
                    ? h('input', {
                        className: 'wt-input',
                        autoFocus: true,
                        defaultValue: item.name,
                        onBlur: (event) => {
                          renameDraft(item.id, event.target.value)
                          setEditingDraft('')
                        },
                        onKeyDown: (event) => {
                          if (event.key === 'Enter') event.target.blur()
                          if (event.key === 'Escape') setEditingDraft('')
                        },
                      })
                    : h(
                        'button',
                        {
                          type: 'button',
                          className: drafts.activeId === item.id ? 'wt-draft-name is-on' : 'wt-draft-name',
                          onClick: () => switchDraft(item.id),
                          onDoubleClick: () => setEditingDraft(item.id),
                          title: t('draftRenameHint'),
                        },
                        item.name,
                        h('span', { className: 'wt-draft-meta' }, charCount(item.markdown.length)),
                      ),
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-style-use',
                      title: t('draftRenameHint'),
                      onClick: () => setEditingDraft(item.id),
                    },
                    t('draftRename'),
                  ),
                  h('input', {
                    type: 'date',
                    className: 'wt-input wt-draft-date',
                    value: item.date || '',
                    onChange: (event) => setDraftDate(item.id, event.target.value),
                    title: t('schedule'),
                  }),
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-deco-del',
                      title: t('remove'),
                      onClick: async () => {
                        const proceed = await askConfirm({
                          title: t('remove'),
                          message: t('draftDeleteConfirm', item.name),
                          primary: t('remove'),
                          danger: true,
                        })
                        if (proceed) deleteDraft(item.id)
                      },
                    },
                    '×',
                  ),
                ),
              ),
            )
          : null,

        paletteOpen
          ? h(
              'div',
              { className: 'wt-palette-pop' },
              h(
                'div',
                { className: 'wt-palette-head' },
                h('span', { className: 'wt-palette-title' }, t('customPalette')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: resetCustomPalette }, t('reset')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h('div', { className: 'wt-palette-hint' }, t('customPaletteHint')),
              h(
                'div',
                { className: 'wt-palette-list' },
                customPalette.map((color, index) =>
                  h(
                    'div',
                    { className: 'wt-palette-slot', key: `${index}-${color}` },
                    h('span', { className: 'wt-palette-idx' }, `@${index + 1}`),
                    h('input', {
                      type: 'color',
                      className: 'wt-color',
                      value: color,
                      onChange: (event) => updateCustomColor(index, event.target.value),
                      'aria-label': `color ${index + 1}`,
                    }),
                    h('input', {
                      className: 'wt-input wt-hex',
                      defaultValue: color,
                      key: `hex-${index}-${color}`,
                      onBlur: (event) => {
                        const parsed = parseColor(event.target.value)
                        if (parsed) updateCustomColor(index, parsed)
                        else event.target.value = color
                      },
                      onKeyDown: (event) => {
                        if (event.key === 'Enter') event.target.blur()
                      },
                      placeholder: '#rrggbb / rgb(…)',
                    }),
                    customPalette.length > 2
                      ? h(
                          'button',
                          { type: 'button', className: 'wt-color-del', onClick: () => removeCustomColor(index), title: t('remove') },
                          '×',
                        )
                      : null,
                  ),
                ),
                customPalette.length < 6
                  ? h('button', { type: 'button', className: 'wt-color-add', onClick: addCustomColor }, '＋')
                  : null,
              ),
              h(
                'div',
                { className: 'wt-palette-preview' },
                customPalette.map((color) => h('span', { key: color, style: { background: color } })),
              ),
            )
          : null,

        pop === 'heading'
          ? h(
              'div',
              { className: 'wt-hd-pop' },
              h(
                'div',
                { className: 'wt-palette-head' },
                h('span', { className: 'wt-palette-title' }, t('hdTitle')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: applyHdeco }, t('hdApply')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h('div', { className: 'wt-hd-row' }, t('hdLevels')),
              h(
                'div',
                { className: 'wt-hd-chips' },
                ['h2', 'h3', 'h4'].map((lv) =>
                  h(
                    'button',
                    {
                      type: 'button',
                      key: lv,
                      className: hdLevels.indexOf(lv) > -1 ? 'wt-chip is-on' : 'wt-chip',
                      onClick: () =>
                        setHdLevels((prev) => (prev.indexOf(lv) > -1 ? prev.filter((x) => x !== lv) : prev.concat(lv))),
                    },
                    lv,
                  ),
                ),
              ),
              h('div', { className: 'wt-hd-row' }, t('hdPreset')),
              h(
                'div',
                { className: 'wt-hd-cards' },
                hdRecipes.map((r) =>
                  h(
                    'button',
                    {
                      type: 'button',
                      key: r.id,
                      className: hdPreset === r.id ? 'wt-hd-card is-on' : 'wt-hd-card',
                      onClick: () => setHdPreset(r.id),
                    },
                    h('span', { className: 'wt-hd-thumb' }, h(HdThumb, { id: r.id })),
                    h('span', { className: 'wt-hd-name' }, r.name),
                  ),
                ),
              ),
              h(
                'div',
                { className: 'wt-hd-grid' },
                h(
                  'label',
                  { className: 'wt-hd-field' },
                  h('span', null, t('hdShape')),
                  h(
                    'select',
                    { className: 'wt-input', value: hdShape, onChange: (e) => setHdShape(e.target.value) },
                    hdShapes.map((s) => h('option', { key: s.id, value: s.id }, s.label)),
                  ),
                ),
                hdShape === 'custom'
                  ? h(
                      'label',
                      { className: 'wt-hd-field' },
                      h('span', null, t('hdCustomPick')),
                      h(
                        'select',
                        { className: 'wt-input', value: hdCustom, onChange: (e) => setHdCustom(e.target.value) },
                        hdCustomList.length
                          ? hdCustomList.map((c) => h('option', { key: c.id, value: c.id }, c.name))
                          : h('option', { value: '' }, t('hdCustomEmpty')),
                      ),
                    )
                  : null,
                hdShape === 'custom'
                  ? h(
                      'label',
                      { className: 'wt-hd-field' },
                      h('span', null, t('hdCustomUpload')),
                      h(
                        'button',
                        { type: 'button', className: 'wt-btn', onClick: () => hdSvgInput.current?.click() },
                        t('hdCustomUploadBtn'),
                      ),
                      h('input', {
                        ref: hdSvgInput,
                        type: 'file',
                        accept: '.svg,image/svg+xml',
                        className: 'wt-sr',
                        tabIndex: -1,
                        'aria-hidden': true,
                        onChange: (e) => uploadHdSvg(e.target.files?.[0]),
                      }),
                    )
                  : null,
                h(
                  'label',
                  { className: 'wt-hd-field' },
                  h('span', null, `${t('hdWidth')} ${hdWidth}px`),
                  h('input', {
                    type: 'range',
                    min: 16,
                    max: 120,
                    step: 2,
                    value: hdWidth,
                    onChange: (e) => setHdWidth(Number(e.target.value)),
                  }),
                ),
                h(
                  'label',
                  { className: 'wt-hd-field' },
                  h('span', null, `${t('hdOffsetX')} ${hdDx}px`),
                  h('input', {
                    type: 'range',
                    min: -16,
                    max: 16,
                    step: 1,
                    value: hdDx,
                    onChange: (e) => setHdDx(Number(e.target.value)),
                  }),
                ),
                h(
                  'label',
                  { className: 'wt-hd-field' },
                  h('span', null, `${t('hdOffsetY')} ${hdDy}px`),
                  h('input', {
                    type: 'range',
                    min: -16,
                    max: 16,
                    step: 1,
                    value: hdDy,
                    onChange: (e) => setHdDy(Number(e.target.value)),
                  }),
                ),
              ),
              h(
                'label',
                { className: 'wt-hd-check' },
                h('input', { type: 'checkbox', checked: hdFront, onChange: (e) => setHdFront(e.target.checked) }),
                t('hdFront'),
              ),
              h(
                'div',
                { className: 'wt-hd-single' },
                h('div', { className: 'wt-hd-row' }, t('hdSingleTitle')),
                h(
                  'div',
                  { className: 'wt-hd-single-row' },
                  h(
                    'select',
                    { className: 'wt-input', value: hdSingle, onChange: (e) => setHdSingle(e.target.value) },
                    h('option', { value: '' }, t('hdSinglePick')),
                    hdHeadings.map((hd, i) =>
                      h(
                        'option',
                        { key: hd.line, value: String(i) },
                        `${'#'.repeat(hd.level)} ${hd.text.slice(0, 20)}`,
                      ),
                    ),
                  ),
                  h('button', { type: 'button', className: 'wt-btn', onClick: applyHdecoToOne }, t('hdOneApply')),
                ),
              ),
              h('div', { className: 'wt-hd-row' }, t('hdPreview')),
              h('div', { className: 'wt-hd-preview', dangerouslySetInnerHTML: { __html: sanitizeHtml(hdPreviewHtml) } }),
              h(
                'details',
                { className: 'wt-hd-json' },
                h('summary', null, t('hdJsonTitle')),
                h(
                  'div',
                  { className: 'wt-hd-json-body' },
                  h(
                    'button',
                    { type: 'button', className: 'wt-btn', onClick: exportHdJson },
                    t('hdExport'),
                  ),
                  h('textarea', {
                    className: 'wt-input wt-hd-import',
                    placeholder: t('hdImportHint'),
                    value: hdImport,
                    onChange: (e) => setHdImport(e.target.value),
                  }),
                  h('button', { type: 'button', className: 'wt-btn', onClick: importHdJson }, t('hdImportBtn')),
                ),
              ),
              h(
                'div',
                { className: 'wt-hd-actions' },
                h('button', { type: 'button', className: 'wt-btn', onClick: applyHdecoInline }, t('hdInline')),
                h('button', { type: 'button', className: 'wt-btn wt-btn-primary', onClick: applyHdeco }, t('hdApply')),
              ),
            )
          : null,

        pop === 'images'
          ? h(
              'div',
              { className: 'wt-img-pop' },
              h(
                'div',
                { className: 'wt-palette-head' },
                h('span', { className: 'wt-palette-title' }, t('imgPanelTitle')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: openImageDir }, t('imgOpenDir')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => { loadImages(); } }, t('refresh')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h('div', { className: 'wt-palette-hint' }, t('imgPanelHint', imgList.length, vendor.checker.formatBytes(Number(imgTotal) || 0))),
              (() => {
                const locals = Array.from(
                  new Set(markdown.match(/\/dsh-wechat-tool\/img\/[a-f0-9]{16,64}\.(?:png|jpg|gif|webp)/g) || []),
                )
                if (!locals.length) return h('div', { className: 'wt-style-empty' }, t('imgNoneInDoc'))
                return h(
                  'div',
                  null,
                  h('div', { className: 'wt-img-sec' }, t('imgReplaceTitle')),
                  locals.map((local) =>
                    h(
                      'div',
                      { className: 'wt-img-row', key: local },
                      h('span', { className: 'wt-img-thumb', style: { backgroundImage: `url(${local})` } }),
                      h('span', { className: 'wt-img-name' }, local.split('/').pop()),
                      h('input', {
                        className: 'wt-input wt-img-input',
                        placeholder: 'https://mmbiz.qpic.cn/…',
                        value: imgReplace[local] || '',
                        onChange: (event) => setImgReplace((prev) => ({ ...prev, [local]: event.target.value })),
                      }),
                    ),
                  ),
                  h('button', { type: 'button', className: 'wt-btn wt-btn-primary', onClick: applyImgReplace }, t('imgReplaceApply')),
                )
              })(),
              h('div', { className: 'wt-img-sec' }, t('imgStoredTitle')),
              imgList.length
                ? imgList.slice(0, 40).map((item) =>
                    h(
                      'div',
                      { className: 'wt-img-row', key: item.name },
                      h('span', { className: 'wt-img-thumb', style: { backgroundImage: `url(${item.url})` } }),
                      h('span', { className: 'wt-img-name' }, item.name),
                      h('span', { className: 'wt-img-meta' }, vendor.checker.formatBytes(item.bytes)),
                      h('button', { type: 'button', className: 'wt-style-use', onClick: () => insertSnippet({ md: `![](${item.url})` }) }, t('imgInsert')),
                      h('button', { type: 'button', className: 'wt-style-del', onClick: () => deleteImage(item) }, '×'),
                    ),
                  )
                : h('div', { className: 'wt-style-empty' }, t('imgEmpty')),
            )
          : null,

        styleOpen
          ? h(
              'div',
              { className: 'wt-style-pop' },
              h(
                'div',
                { className: 'wt-style-head' },
                h('span', { className: 'wt-style-title' }, t('styleTitle')),
              ),
              h(
                'div',
                { className: 'wt-style-actions' },
                h(
                  'div',
                  { className: 'wt-style-row' },
                  h('button', { type: 'button', className: 'wt-btn', onClick: learnFromDraft }, t('styleFromDraft')),
                ),
                h(
                  'div',
                  { className: 'wt-style-row' },
                  h('button', { type: 'button', className: 'wt-btn', onClick: () => styleInput.current?.click() }, t('styleLearn')),
                  h('span', { className: 'wt-style-tip' }, t('styleLearnHint')),
                ),
                h(
                  'div',
                  { className: 'wt-style-row' },
                  h('button', { type: 'button', className: 'wt-btn', onClick: fetchFromLink }, t('styleLinkRead')),
                  h('input', {
                    className: 'wt-input',
                    value: linkUrl,
                    placeholder: t('styleLinkHint'),
                    onChange: (event) => setLinkUrl(event.target.value),
                    onKeyDown: (event) => {
                      if (event.key === 'Enter') fetchFromLink()
                    },
                  }),
                ),
              ),
              h('div', { className: 'wt-style-hint' }, t('styleHint')),
              h('input', {
                ref: styleInput,
                type: 'file',
                multiple: true,
                accept: '.md,.markdown,.txt',
                className: 'wt-sr',
              tabIndex: -1,
              'aria-hidden': true,
                onChange: (event) => learnStyle(event.target.files),
              }),
              styles.length
                ? styles.map((profile) =>
                    h(
                      'div',
                      { className: 'wt-style-row', key: profile.id },
                      h(
                        'div',
                        { className: 'wt-style-meta' },
                        editingStyle === profile.id
                          ? h('input', {
                              className: 'wt-input wt-style-rename',
                              autoFocus: true,
                              defaultValue: profile.name,
                              onBlur: (event) => {
                                const next = String(event.target.value || '').trim()
                                if (next && next !== profile.name) {
                                  const list = styles.map((item) => (item.id === profile.id ? { ...item, name: next } : item))
                                  setStyles(list)
                                  saveStyles(list)
                                }
                                setEditingStyle('')
                              },
                              onKeyDown: (event) => {
                                if (event.key === 'Enter') event.target.blur()
                                if (event.key === 'Escape') setEditingStyle('')
                              },
                            })
                          : h(
                              'b',
                              {
                                title: t('styleRenameHint'),
                                onDoubleClick: () => setEditingStyle(profile.id),
                              },
                              profile.name,
                            ),
                        h(
                          'span',
                          null,
                          `${profile.stats.sentences} ${t('styleSentences')} · ${t('styleAvg')} ${profile.stats.avgSentence} ${t('styleChars')}`,
                        ),
                      ),
                      h(
                        'button',
                        {
                          type: 'button',
                          className: 'wt-style-use',
                          onClick: () => setProfileView(buildStyleProfileMarkdown(profile)),
                        },
                        t('styleProfile'),
                      ),
                      h('button', { type: 'button', className: 'wt-style-use', onClick: () => useStyle(profile) }, t('styleUse')),
                      h('button', { type: 'button', className: 'wt-style-del', onClick: () => removeStyle(profile.id), title: t('remove') }, '×'),
                    ),
                  )
                : h('div', { className: 'wt-style-empty' }, t('styleEmpty')),
            )
          : null,

        menuOpen
          ? h(
              'div',
              { className: 'wt-menu' },
              h('button', { type: 'button', onClick: exportBackup }, t('export')),
              h('button', { type: 'button', onClick: () => { bakInput.current?.click(); setPop('') } }, t('import')),
              h('button', { type: 'button', onClick: exportHtml, disabled: !rendered.html }, t('exportHtml')),
              h('button', { type: 'button', onClick: async () => {
                  const proceed = await askConfirm({ title: t('clearDraft'), message: t('clearDraftConfirm'), primary: t('clearDraft'), danger: true })
                  if (proceed) { commit(''); setLook(null) }
                  setPop('')
                } }, t('clearDraft')),
            )
          : null,

        helpOpen
          ? h(
              'div',
              { className: 'wt-help' },
              h('h4', null, t('helpTitle')),
              h('ol', null, (DICT[currentLang()].helpTips || []).map((tip, index) => h('li', { key: `tip${index}` }, tip))),
              h(
                'div',
                { className: 'wt-help-foot' },
                h('span', { className: 'wt-help-tip' }, t('communityTip')),
                h(
                  'button',
                  {
                    type: 'button',
                    className: 'wt-btn',
                    style: { marginTop: 8, width: '100%' },
                    onClick: () => {
                      setPop('')
                      setGuideOpen(true)
                    },
                  },
                  currentLang() === 'zh' ? '完整功能说明' : 'Full feature guide',
                ),
                h(
                  'a',
                  { href: COMMUNITY_URL, target: '_blank', rel: 'noopener noreferrer', className: 'wt-help-link' },
                  t('communityLink'),
                ),
                h('div', { className: 'wt-help-ver' }, 'v' + CLIENT_BUILD),
              ),
            )
          : null,

        h(
          'div',
          { className: 'wt-body' },
          railOpen
            ? h(
                'div',
                { className: 'wt-pane wt-pane-rail' },
                h(
                  'div',
                  { className: 'wt-rail-head' },
                  h(IconLayers, { size: 14 }),
                  h('span', { className: 'wt-rail-title' }, t('elementsLib')),
                ),
                railGroups.map((group) => {
                  // 分组默认收起：全部展开太占地方；只有用户主动点开才展开。
                  // （注意与「元素栏本身」区分：那个默认展开，见 railOpen。）
                  const open = openGroups[group.title] === true
                  return h(
                    'div',
                    { className: 'wt-group', key: group.key },
                    h(
                      'button',
                      {
                        type: 'button',
                        className: open ? 'wt-group-head is-open' : 'wt-group-head',
                        onClick: () =>
                          setOpenGroups((prev) => {
                            const next = { ...prev, [group.title]: !open }
                            try {
                              if (window.localStorage) window.localStorage.setItem('dsh-wechat-typeset.groups.v1', JSON.stringify(next))
                            } catch {
                              /* 存不下不影响使用 */
                            }
                            return next
                          }),
                      },
                      h(GroupIcon, { kind: group.key, open }),
                      h('span', { className: 'wt-group-name' }, pick(group.title)),
                      h('span', { className: 'wt-spacer' }),
                      h('span', { className: open ? 'wt-group-count is-open' : 'wt-group-count' }, String(group.items.length)),
                      h('span', { className: 'wt-caret' }, open ? '▾' : '▸'),
                    ),
                    open
                      ? h(
                          'div',
                          { className: 'wt-group-body' },
                          group.items.map((entry, index) =>
                            h(
                              'button',
                              {
                                type: 'button',
                                className: group.key === 'decos' ? 'wt-deco' : 'wt-chip',
                                key: `${group.key}-${index}`,
                                onClick: () => insertSnippet(entry.item),
                                title: entry.label,
                              },
                              entry.label,
                            ),
                          ),
                        )
                      : null,
                  )
                }),
                // 动效（动态 SVG）：和装饰一样就地展开，不弹浮层
                // 用 order 排在「自定义装饰」之后（容器是 flex 列）
                (() => {
                  const motionOpen = openGroups[t('motion')] === true
                  return h(
                    'div',
                    { className: 'wt-group is-motion' },
                    h(
                      'button',
                      {
                        type: 'button',
                        className: motionOpen ? 'wt-group-head is-open' : 'wt-group-head',
                        onClick: () =>
                          setOpenGroups((prev) => {
                            const next = { ...prev, [t('motion')]: !motionOpen }
                            try {
                              if (window.localStorage) window.localStorage.setItem('dsh-wechat-typeset.groups.v1', JSON.stringify(next))
                            } catch {
                              /* 存不下不影响使用 */
                            }
                            return next
                          }),
                      },
                      h(GroupIcon, { kind: 'motion', open: motionOpen }),
                      h('span', { className: 'wt-group-name' }, t('motion')),
                      h('span', { className: 'wt-spacer' }),
                      h('span', { className: motionOpen ? 'wt-group-count is-open' : 'wt-group-count' }, String(motions.length)),
                      h('span', { className: 'wt-caret' }, motionOpen ? '▾' : '▸'),
                    ),
                    motionOpen
                      ? h(
                          'div',
                          { className: 'wt-motion-body' },
                          h(
                            'div',
                            { className: 'wt-motion-row' },
                            h('span', { className: 'wt-motion-label' }, t('motionMode')),
                            h(Select, {
                              value: motionMode,
                              onChange: (value) => setMotionMode(value),
                              options: [
                                { value: 'static', label: t('motionStatic') },
                                { value: 'auto', label: t('motionAuto') },
                                { value: 'auto+loop', label: t('motionLoop') },
                              ],
                            }),
                          ),
                          h(
                            'button',
                            { type: 'button', className: 'wt-btn', onClick: () => motionInput.current?.click() },
                            t('motionUpload'),
                          ),
                          h('input', {
                            ref: motionInput,
                            type: 'file',
                            accept: '.svg,image/svg+xml',
                            className: 'wt-sr',
              tabIndex: -1,
              'aria-hidden': true,
                            onChange: (event) => importMotion(event.target.files?.[0]),
                          }),
                          h('div', { className: 'wt-motion-hint' }, t('motionHint')),
                          motions.length
                            ? motions.map((item) =>
                                h(
                                  'div',
                                  { className: 'wt-motion-item', key: item.id },
                                  h('b', null, item.name),
                                  h('span', { className: 'wt-motion-meta' }, `${item.mode} · ${(item.svg.length / 1024).toFixed(1)} KB`),
                                  h('button', { type: 'button', className: 'wt-style-use', onClick: () => insertMotion(item) }, t('motionInsert')),
                                  h('button', { type: 'button', className: 'wt-style-use', onClick: () => copyMotionCode(item) }, t('motionCopy')),
                                  h('button', { type: 'button', className: 'wt-style-del', onClick: () => removeMotion(item) }, '×'),
                                ),
                              )
                            : h('div', { className: 'wt-style-empty' }, t('motionEmpty')),
                          h('div', { className: 'wt-motion-foot' }, t('motionF12')),
                        )
                      : null,
                  )
                })(),

                // 自定义装饰：上传 SVG → 自动归一化 → 按模式插入
                h(
                  'div',
                  { className: 'wt-group is-custom' },
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-group-head',
                      onClick: () => setOpenGroups((prev) => ({ ...prev, [t('customDecos')]: !prev[t('customDecos')] })),
                    },
                    h(GroupIcon, { kind: 'custom', open: openGroups[t('customDecos')] === true }),
                    h('span', { className: 'wt-group-name' }, t('customDecos')),
                    h('span', { className: 'wt-spacer' }),
                    h(
                      'span',
                      { className: openGroups[t('customDecos')] ? 'wt-group-count is-open' : 'wt-group-count' },
                      String(customDecos.length),
                    ),
                    h('span', { className: 'wt-caret' }, openGroups[t('customDecos')] ? '▾' : '▸'),
                  ),
                  openGroups[t('customDecos')]
                    ? h(
                        'div',
                        { className: 'wt-group-body', style: { flexDirection: 'column', alignItems: 'stretch' } },
                        h(
                          'div',
                          { style: { display: 'flex', gap: 6, alignItems: 'center' } },
                          h('button', { type: 'button', className: 'wt-btn', onClick: () => svgInput.current?.click() }, t('uploadSvg')),
                          h(
                            'select',
                            { className: 'wt-select', value: decoMode, onChange: (event) => setDecoMode(event.target.value) },
                            h('option', { value: 'block' }, t('decoBlock')),
                            h('option', { value: 'inline' }, t('decoInline')),
                            h('option', { value: 'divider' }, t('decoDivider')),
                          ),
                        ),
                        h('div', { style: { fontSize: 11, color: 'var(--wt-muted)', lineHeight: 1.6 } }, t('uploadSvgHint')),
                        customDecos.length
                          ? h(
                              'div',
                              { style: { display: 'flex', flexWrap: 'wrap', gap: 5 } },
                              customDecos.map((deco) =>
                                h(
                                  'span',
                                  { key: deco.id, className: 'wt-custom-deco' },
                                  h(
                                    'button',
                                    {
                                      type: 'button',
                                      className: 'wt-deco',
                                      title: deco.name,
                                      onClick: () => insertSnippet({ md: decoMode === 'inline' ? `:deco[${deco.id}]:` : `\n::: deco ${deco.id}\n:::\n` }),
                                    },
                                    deco.name,
                                  ),
                                  h(
                                    'button',
                                    {
                                      type: 'button',
                                      className: 'wt-deco-del',
                                      title: t('remove'),
                                      onClick: async () => {
                                        const proceed = await askConfirm({
                                          title: t('remove'),
                                          message: t('removeConfirm'),
                                          primary: t('remove'),
                                          danger: true,
                                        })
                                        if (proceed) removeCustomDeco(deco.id)
                                      },
                                    },
                                    '×',
                                  ),
                                ),
                              ),
                            )
                          : null,
                      )
                    : null,
                ),
              )
            : null,
          h(
            'div',
            { className: 'wt-pane wt-pane-editor' },
            h(
              'div',
              { className: 'wt-pane-head' },
              h(IconPencil, { size: 14 }),
              h('span', { className: 'wt-pane-title' }, t('editor')),
              h('div', { className: 'wt-spacer' }),
              h('button', { type: 'button', className: 'wt-btn', onClick: () => setRailOpen((v) => !v) }, railOpen ? t('railHide') : t('rail')),
              h('button', { type: 'button', className: 'wt-btn', onClick: readClipboard, title: t('pasteHint') }, t('pasteClipboard')),
              h(
                'button',
                {
                  type: 'button',
                  className: 'wt-btn',
                  onClick: () => {
                    const next = pop === 'images' ? '' : 'images'
                    setPop(next)
                    if (next) loadImages()
                  },
                  title: t('imgPanelTitle'),
                },
                t('imgPanel'),
              ),
              h(
                'button',
                {
                  type: 'button',
                  className: 'wt-btn',
                  onClick: () => {
                    const next = pop === 'heading' ? '' : 'heading'
                    if (next) loadCustomDecos()
                    setPop(next)
                  },
                  title: t('hdTitle'),
                },
                t('hdButton'),
              ),
              h(
                'button',
                { type: 'button', className: 'wt-btn', onClick: () => fileInput.current?.click(), title: t('importHint') },
                t('importFile'),
              ),
            ),
            h('input', {
              ref: fileInput,
              type: 'file',
              accept: '.md,.markdown,.txt,.html,.htm,.docx,text/markdown,text/plain,text/html',
              className: 'wt-sr',
              tabIndex: -1,
              'aria-hidden': true,
              onChange: (event) => readFile(event.target.files?.[0]),
            }),
            h('input', { ref: bakInput, type: 'file', accept: '.json,application/json', className: 'wt-sr',
              tabIndex: -1,
              'aria-hidden': true, onChange: (event) => importBackup(event.target.files?.[0]) }),
            h('input', { ref: svgInput, type: 'file', accept: '.svg,image/svg+xml', className: 'wt-sr',
              tabIndex: -1,
              'aria-hidden': true, onChange: (event) => addCustomDeco(event.target.files?.[0]) }),
            onboarding,
            h('textarea', {
              ref: taRef,
              className: 'wt-editor',
              onScroll: () => syncFrom('editor'),
              style: onboarding ? { display: 'none' } : undefined,
              value: markdown,
              placeholder: t('placeholder'),
              spellCheck: false,
              onPaste: handlePasteImage,
              onChange: (event) => {
                commit(event.target.value)
                setOnboarded(true)
              },
            }),
          ),
          h(
            'div',
            { className: 'wt-pane wt-pane-preview' },
            h(
              'div',
              { className: 'wt-pane-head' },
              h(IconPhone, { size: 14 }),
              h('span', { className: 'wt-pane-title' }, t('preview')),
              h('div', { className: 'wt-spacer' }),
              h(
                'button',
                {
                  type: 'button',
                  className: syncScroll ? 'wt-btn wt-btn-on' : 'wt-btn',
                  onClick: () => setSyncScroll((v) => !v),
                  title: syncScroll ? t('syncOn') : t('syncOff'),
                },
                syncScroll ? t('syncOn') : t('syncOff'),
              ),
            ),
            h(
              'div',
              { className: 'wt-preview-scroll', ref: previewRef, onScroll: () => syncFrom('preview') },
              rendered.error
                ? h('div', { className: 'wt-empty' }, rendered.error)
                : rendered.html
                  ? h('div', { className: 'wt-paper', dangerouslySetInnerHTML: { __html: rendered.html } })
                  : h(
                    'div',
                    { className: 'wt-empty' },
                    h(PanelIcon, { size: 26 }),
                    h('div', { className: 'wt-empty-title' }, t('emptyTitle')),
                    h('div', { className: 'wt-empty-hint' }, t('empty')),
                  ),
            ),
          ),
        ),

        aiOpen && aiIssues.length
          ? h(
              'div',
              { className: 'wt-ai-pop' },
              h('div', { className: 'wt-ai-pop-title' }, t('aiTitle')),
              h('div', { className: 'wt-ai-note' }, t('aiNote')),
              aiIssues.map((issue, index) =>
                h(
                  'div',
                  { className: 'wt-ai-row', key: `ai${index}` },
                  h('span', { className: 'wt-ai-label' }, issue.label),
                  h('span', { className: 'wt-ai-sample' }, `「${issue.sample}」`),
                  h('span', { className: 'wt-ai-hint' }, issue.hint),
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-ai-locate',
                      onClick: () => {
                        const el = taRef.current
                        if (!el || typeof issue.index !== 'number') return
                        el.focus()
                        el.setSelectionRange(issue.index, issue.index + (issue.length || 1))
                        const ratio = issue.index / Math.max(1, markdown.length)
                        el.scrollTop = ratio * (el.scrollHeight - el.clientHeight)
                      },
                    },
                    t('locate'),
                  ),
                ),
              ),
            )
          : null,

        h(
          'div',
          { className: 'wt-foot' },
          notice
            ? h('span', { className: 'wt-copy-tip', role: 'status', 'aria-live': 'polite' }, notice)
            : showCopyTip
              ? h('span', { className: 'wt-copy-tip', role: 'status' }, t('copyTip'))
              : [
                  h('span', { className: 'wt-badge', key: 'chars' }, `${chars} ${t('chars')}`),
                  h(
                    'span',
                    {
                      className: 'wt-badge',
                      key: 'bytes',
                      title: volumeDetail(volume, t),
                    },
                    h('span', { className: riskDot }),
                    `${vendor.checker.formatBytes(volume.bytes)} / ${vendor.checker.formatBytes(volume.limit)} · ${Math.round(volume.ratio * 100)}%`,
                  ),
                  h(
                    'span',
                    { className: 'wt-badge', key: 'issues' },
                    h('span', { className: issueCount ? 'wt-dot wt-dot-warn' : 'wt-dot' }),
                    issueCount ? t('issueCount', issueCount) : t('noIssues'),
                  ),
                    aiIssues.length
                      ? h(
                          'button',
                          {
                            type: 'button',
                            className: 'wt-badge wt-badge-btn',
                            key: 'ai',
                            onClick: () => togglePop('ai'),
                            title: aiIssues.map((i) => i.label).join(' · '),
                          },
                          h('span', { className: 'wt-dot wt-dot-warn' }),
                          t('aiCount', aiIssues.length),
                          h('span', { style: { fontSize: 10, marginLeft: 2 } }, aiOpen ? '▾' : '▸'),
                        )
                      : h('span', { className: 'wt-badge', key: 'ai' }, h('span', { className: 'wt-dot' }), t('aiClean')),
                  images ? h('span', { className: 'wt-badge', key: 'img' }, h('span', { className: 'wt-dot wt-dot-warn' }), t('imgHint', images)) : null,
                  h('div', { className: 'wt-spacer', key: 'sp' }),
                  issueCount
                    ? h(
                        'div',
                        { className: 'wt-issues', key: 'list' },
                        rendered.issues.slice(0, 2).map((issue, index) =>
                          h('span', { className: 'wt-issue', key: `i${index}`, title: issue?.msg || '' }, issue?.msg || String(issue)),
                        ),
                      )
                    : aiIssues.length
                      ? h(
                          'div',
                          { className: 'wt-issues', key: 'ai-list' },
                          aiIssues.slice(0, 2).map((issue, index) =>
                            h('span', { className: 'wt-issue', key: `a${index}`, title: issue.hint }, `${issue.label} · ${issue.hint}`),
                          ),
                        )
                      : null,
                  h(
                    'span',
                    { className: saveState === 'failed' ? 'wt-badge wt-badge-bad' : 'wt-badge', key: 'save', title: quotaFull ? t('quotaHint') : '' },
                    quotaFull
                      ? t('quotaFull')
                      : saveState === 'saving'
                        ? t('saving')
                        : saveState === 'failed'
                          ? t('saveFailed')
                          : t('saved'),
                  ),
                ],
        ),
      )
    }

    /** localStorage 里的自定义装饰（坏数据不影响界面）。 */
    function safeCustomList() {
      try {
        const list = vendor.decorations?.custom?.list?.()
        return Array.isArray(list) ? list : []
      } catch {
        return []
      }
    }

    /**
     * 错误边界：渲染期抛错时显示原因，而不是留一片空白。
     * 面板是整页插槽，一旦白屏用户没有任何线索，所以这里必须兜住。
     */
    class PanelBoundary extends React.Component {
      constructor(props) {
        super(props)
        this.state = { error: null }
      }

      static getDerivedStateFromError(error) {
        return { error }
      }

      componentDidCatch(error, info) {
        console.error('[dsh-wechat-tool] 渲染失败：', error, info)
      }

      render() {
        const error = this.state.error
        if (!error) return this.props.children
        const zh = currentLang() === 'zh'
        const detail = `${String((error && error.message) || error)}\n\n${String((error && error.stack) || '').slice(0, 1200)}`
        return React.createElement(
          'div',
          { className: 'wt-crash' },
          React.createElement('div', { className: 'wt-crash-title' }, zh ? '排版工作台渲染失败' : 'The workbench failed to render'),
          React.createElement('pre', { className: 'wt-crash-detail' }, detail),
          React.createElement(
            'div',
            { className: 'wt-crash-actions' },
            React.createElement(
              'button',
              {
                type: 'button',
                className: 'wt-btn',
                onClick: () => {
                  try {
                    navigator.clipboard?.writeText(detail)
                  } catch {
                    /* 复制失败就算了 */
                  }
                },
              },
              zh ? '复制错误信息' : 'Copy error',
            ),
            React.createElement(
              'button',
              { type: 'button', className: 'wt-btn', onClick: () => this.setState({ error: null }) },
              zh ? '重试' : 'Retry',
            ),
            React.createElement('button', { type: 'button', className: 'wt-btn', onClick: () => closePanel() }, zh ? '关闭' : 'Close'),
          ),
          React.createElement(
            'div',
            { className: 'wt-crash-hint' },
            zh ? '把上面的信息贴给 Agent 就能定位。' : 'Paste the text above to the agent to diagnose.',
          ),
        )
      }
    }

    /** 通用弹窗：主操作 / 次操作（可选）/ 取消 / 右上角 ×。
     * 所有需要用户确认的地方都走它，避免系统原生 confirm 的复古观感。
     */
    function ConfirmDialog(props) {
      // 早退放在这里会把 hook 数量搞乱（下面有 useEffect），所以判空后交给内部组件
      if (!props || !props.open) return null
      return React.createElement(ConfirmDialogBox, props)
    }

    /** 对话框实现：只在打开时挂载，钩子数量恒定。 */
    function ConfirmDialogBox(props) {
      const zh = currentLang() === 'zh'
      const btnBase = { height: 30, padding: '0 13px', borderRadius: 8, fontSize: 12.5, cursor: 'pointer', fontFamily: 'inherit' }
      const primary = {
        ...btnBase,
        border: 0,
        background: props.danger
          ? 'var(--dsw-alias-state-error-primary,#f04438)'
          : 'var(--dsw-alias-brand-primary-new-color,#4d6bfe)',
        color: '#fff',
        fontWeight: 600,
      }
      const ghost = { ...btnBase, border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))', background: 'transparent', color: 'inherit' }
      const close = () => (props.onClose ? props.onClose() : null)

      // 焦点管理：打开时把焦点送进对话框，Tab 在对话框内循环，关闭后还原
      const boxRef = React.useRef(null)
      React.useEffect(() => {
        const previous = document.activeElement
        const box = boxRef.current
        const first = box && box.querySelector('button')
        if (first && typeof first.focus === 'function') first.focus()
        const onKey = (event) => {
          if (event.key !== 'Tab' || !boxRef.current) return
          const items = boxRef.current.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])')
          if (!items.length) return
          const list = Array.from(items)
          const head = list[0]
          const tail = list[list.length - 1]
          if (event.shiftKey && document.activeElement === head) {
            event.preventDefault()
            tail.focus()
          } else if (!event.shiftKey && document.activeElement === tail) {
            event.preventDefault()
            head.focus()
          }
        }
        document.addEventListener('keydown', onKey)
        return () => {
          document.removeEventListener('keydown', onKey)
          if (previous && typeof previous.focus === 'function') previous.focus()
        }
      }, [])

      return React.createElement(
        'div',
        { onClick: close, style: { position: 'fixed', inset: 0, zIndex: 9998, background: 'var(--dsw-alias-bg-mask-1,rgba(15,17,20,.32))', display: 'grid', placeItems: 'center' } },
        React.createElement(
          'div',
          {
            onClick: (event) => event.stopPropagation(),
            role: 'dialog',
            'aria-modal': 'true',
            style: {
              width: 'min(380px, calc(100% - 24px))',
              background: 'var(--dsw-alias-bg-layer-2,#fff)',
              color: 'var(--dsw-alias-label-primary,#1f2328)',
              border: '1px solid var(--dsw-alias-border-l1,rgba(0,0,0,.08))',
              borderRadius: 'var(--dsw-radius-lg,16px)',
              boxShadow: 'var(--dsw-elevation-panel,0 18px 48px -20px rgba(0,0,0,.35))',
              padding: '16px 18px 14px',
              font: '13px/1.6 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif',
            },
          },
          React.createElement(
            'div',
            { style: { display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 } },
            React.createElement('div', { style: { fontSize: 14, fontWeight: 650 } }, props.title || ''),
            React.createElement('div', { style: { flex: 1 } }),
            React.createElement(
              'button',
              {
                type: 'button',
                onClick: close,
                'aria-label': zh ? '关闭' : 'Close',
                style: {
                  width: 22,
                  height: 22,
                  border: 0,
                  background: 'transparent',
                  color: 'var(--dsw-alias-label-secondary,#667085)',
                  cursor: 'pointer',
                  borderRadius: 6,
                  fontSize: 15,
                  lineHeight: 1,
                  fontFamily: 'inherit',
                },
              },
              '×',
            ),
          ),
          React.createElement(
            'div',
            { style: { color: 'var(--dsw-alias-label-secondary,#667085)', marginBottom: 14, whiteSpace: 'pre-wrap' } },
            props.message || '',
          ),
          React.createElement(
            'div',
            { style: { display: 'flex', gap: 8, justifyContent: 'flex-end' } },
            React.createElement('button', { type: 'button', onClick: () => props.onPrimary && props.onPrimary(), style: primary }, props.primary || (zh ? '确定' : 'OK')),
            props.secondary
              ? React.createElement('button', { type: 'button', onClick: () => props.onSecondary && props.onSecondary(), style: ghost }, props.secondary)
              : null,
            props.cancel === false
              ? null
              : React.createElement('button', { type: 'button', onClick: () => (props.onCancel ? props.onCancel() : close()), style: ghost }, props.cancel || (zh ? '取消' : 'Cancel')),
          ),
          props.hint
            ? React.createElement('div', { style: { marginTop: 10, fontSize: 11.5, color: 'var(--dsw-alias-label-caption,#98a2b3)' } }, props.hint)
            : null,
        ),
      )
    }

    /** 导入时选择目标文稿（只在有多篇时出现）。 */
    function DraftPicker(props) {
      if (!props || !props.open) return null
      const zh = currentLang() === 'zh'
      const items = props.drafts && props.drafts.items ? props.drafts.items : []
      return React.createElement(
        'div',
        { onClick: () => props.onClose && props.onClose(), style: { position: 'fixed', inset: 0, zIndex: 9998, background: 'var(--dsw-alias-bg-mask-1,rgba(15,17,20,.32))', display: 'grid', placeItems: 'center' } },
        React.createElement(
          'div',
          {
            onClick: (event) => event.stopPropagation(),
            role: 'dialog',
            'aria-modal': 'true',
            style: {
              width: 'min(400px, calc(100% - 24px))',
              maxHeight: '70vh',
              display: 'flex',
              flexDirection: 'column',
              background: 'var(--dsw-alias-bg-layer-2,#fff)',
              color: 'var(--dsw-alias-label-primary,#1f2328)',
              border: '1px solid var(--dsw-alias-border-l1,rgba(0,0,0,.08))',
              borderRadius: 'var(--dsw-radius-lg,16px)',
              boxShadow: 'var(--dsw-elevation-panel,0 18px 48px -20px rgba(0,0,0,.35))',
              padding: '16px 18px 14px',
              font: '13px/1.6 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif',
            },
          },
          React.createElement('div', { style: { fontSize: 14, fontWeight: 650, marginBottom: 4 } }, zh ? '导入到哪篇文稿？' : 'Which draft?'),
          React.createElement(
            'div',
            { style: { color: 'var(--dsw-alias-label-secondary,#667085)', marginBottom: 12 } },
            zh ? `这条消息 ${props.chars || 0} 字，选一篇文稿放进去。` : `${props.chars || 0} characters — pick a draft.`,
          ),
          React.createElement(
            'div',
            { style: { overflow: 'auto', display: 'flex', flexDirection: 'column', gap: 6 } },
            items.map((item) =>
              React.createElement(
                'button',
                {
                  key: item.id,
                  type: 'button',
                  onClick: () => props.onPick && props.onPick(item.id),
                  style: {
                    display: 'flex',
                    alignItems: 'center',
                    gap: 8,
                    textAlign: 'left',
                    padding: '8px 10px',
                    borderRadius: 9,
                    border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))',
                    background: 'transparent',
                    color: 'inherit',
                    cursor: 'pointer',
                    font: 'inherit',
                    fontSize: 12.5,
                  },
                },
                React.createElement('span', { style: { flex: 1, minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' } }, item.name),
                React.createElement(
                  'span',
                  { style: { flex: 'none', color: 'var(--dsw-alias-label-caption,#98a2b3)', fontSize: 11 } },
                  charCount(item.markdown.length),
                ),
              ),
            ),
          ),
          React.createElement(
            'div',
            { style: { display: 'flex', gap: 8, justifyContent: 'flex-end', marginTop: 12 } },
            React.createElement(
              'button',
              {
                type: 'button',
                onClick: () => props.onCreate && props.onCreate(),
                style: { height: 30, padding: '0 13px', borderRadius: 8, border: 0, background: 'var(--dsw-alias-brand-primary-new-color,#4d6bfe)', color: '#fff', fontSize: 12.5, fontWeight: 600, cursor: 'pointer', fontFamily: 'inherit' },
              },
              zh ? '新建文稿并导入' : 'New draft',
            ),
            React.createElement(
              'button',
              {
                type: 'button',
                onClick: () => props.onClose && props.onClose(),
                style: { height: 30, padding: '0 13px', borderRadius: 8, border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))', background: 'transparent', color: 'inherit', fontSize: 12.5, cursor: 'pointer', fontFamily: 'inherit' },
              },
              zh ? '取消' : 'Cancel',
            ),
          ),
        ),
      )
    }

    /** 轻量下拉：避免原生 select 的系统控件观感。 */
    function Select(props) {
      const [open, setOpen] = React.useState(false)
      const boxRef = React.useRef(null)
      React.useEffect(() => {
        if (!open) return undefined
        const onDoc = (event) => {
          if (boxRef.current && !boxRef.current.contains(event.target)) setOpen(false)
        }
        document.addEventListener('mousedown', onDoc)
        return () => document.removeEventListener('mousedown', onDoc)
      }, [open])
      const options = props.options || []
      const current = options.find((item) => String(item.value) === String(props.value))
      const [active, setActive] = React.useState(-1)

      /** 键盘操作：↑↓ 移动、Home/End 跳首尾、Enter/空格 选中、Esc 关闭 */
      const onKeyDown = (event) => {
        const last = options.length - 1
        if (event.key === 'Escape') {
          setOpen(false)
          setActive(-1)
          return
        }
        if (event.key === 'Enter' || event.key === ' ') {
          if (!open) {
            setOpen(true)
            setActive(Math.max(0, options.findIndex((item) => String(item.value) === String(props.value))))
          } else if (active >= 0 && active <= last) {
            const picked = options[active]
            if (picked && props.onChange) props.onChange(picked.value)
            setOpen(false)
            setActive(-1)
          }
          event.preventDefault()
          return
        }
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
          event.preventDefault()
          if (!open) {
            setOpen(true)
            const index = options.findIndex((item) => String(item.value) === String(props.value))
            setActive(Math.max(0, index))
            return
          }
          const step = event.key === 'ArrowDown' ? 1 : -1
          setActive((prev) => {
            const from = prev < 0 ? 0 : prev
            const next = from + step
            if (next < 0) return last
            if (next > last) return 0
            return next
          })
          return
        }
        if (event.key === 'Home' || event.key === 'End') {
          if (!open) return
          event.preventDefault()
          setActive(event.key === 'Home' ? 0 : last)
        }
      }
      const listProps = { role: 'listbox' }
      return React.createElement(
        'div',
        { className: 'wt-dd', ref: boxRef },
        React.createElement(
          'button',
          {
            type: 'button',
            className: open ? 'wt-dd-btn is-open' : 'wt-dd-btn',
            onClick: () => setOpen((value) => !value),
            onKeyDown,
            'aria-haspopup': 'listbox',
            'aria-expanded': open,
          },
          React.createElement('span', { className: 'wt-dd-label' }, current ? current.label : '—'),
          React.createElement(
            'svg',
            { className: 'wt-dd-caret', width: 10, height: 10, viewBox: '0 0 10 10', 'aria-hidden': 'true' },
            React.createElement('path', {
              d: 'M2 3.6 5 6.6 8 3.6',
              fill: 'none',
              stroke: 'currentColor',
              strokeWidth: 1.4,
              strokeLinecap: 'round',
              strokeLinejoin: 'round',
            }),
          ),
        ),
        open
          ? React.createElement(
              'div',
              { className: 'wt-dd-list', role: 'listbox' },
              options.map((item) =>
                React.createElement(
                  'button',
                  {
                    key: item.value,
                    type: 'button',
                    role: 'option',
                    'aria-selected': String(item.value) === String(props.value),
                    className: String(item.value) === String(props.value) ? 'wt-dd-item is-on' : 'wt-dd-item',
                    onClick: () => {
                      setOpen(false)
                      if (props.onChange) props.onChange(item.value)
                    },
                  },
                  item.label,
                ),
              ),
            )
          : null,
      )
    }

    /** 仿宿主的深色圆角 tooltip：约 120ms 延迟，固定定位，移开即消。 */
    function Tip(props) {
      const [pos, setPos] = React.useState(null)
      const timer = React.useRef(0)
      const show = (event) => {
        const rect = event.currentTarget.getBoundingClientRect()
        window.clearTimeout(timer.current)
        // 宿主 Tooltip 默认 200ms；出现位置在控件下方
        timer.current = window.setTimeout(
          () => setPos({ x: rect.left + rect.width / 2, y: rect.bottom }),
          200,
        )
      }
      const hide = () => {
        window.clearTimeout(timer.current)
        setPos(null)
      }
      return React.createElement(
        'span',
        { style: { display: 'inline-flex' }, onMouseEnter: show, onMouseLeave: hide, onMouseDown: hide },
        props.children,
        pos
          ? React.createElement(
              'span',
              {
                style: {
                  position: 'fixed',
                  left: pos.x,
                  top: pos.y + 8,
                  transform: 'translate(-50%,0)',
                  background: 'rgba(28,32,38,.95)',
                  color: '#fff',
                  fontSize: 12,
                  lineHeight: 1.5,
                  padding: '5px 9px',
                  borderRadius: 7,
                  whiteSpace: 'nowrap',
                  pointerEvents: 'none',
                  zIndex: 10000,
                  boxShadow: '0 8px 20px -10px rgba(0,0,0,.5)',
                },
              },
              props.label,
            )
          : null,
      )
    }

    /** ---------------------------------------------------------------
     * 每条助手消息底部的「导入到公众号助手」按钮。
     * 插槽把 useChat 递进来了：按 messageId 找到该节点，把 blocks 拼回 Markdown。
     * --------------------------------------------------------------- */
    function blocksToMarkdown(blocks) {
      const out = []
      const walk = (list) => {
        if (!Array.isArray(list)) return
        for (const block of list) {
          if (!block || typeof block !== 'object') continue
          if (typeof block.text === 'string' && block.text.trim() && (block.kind === 'text' || block.kind === undefined)) {
            out.push(block.text.trim())
            continue
          }
          if (Array.isArray(block.blocks)) walk(block.blocks)
          else if (Array.isArray(block.items)) walk(block.items)
        }
      }
      walk(blocks)
      return out.join('\n\n').trim()
    }

    function findAssistantNode(root, messageId) {
      // 快路径：宿主把节点存在 nodes.valuesCache 里，先扫这一层，命中就直接返回。
      try {
        const cache = root && root.nodes && (root.nodes.valuesCache || root.nodes.values)
        if (cache && typeof cache.length === 'number') {
          for (let i = 0; i < cache.length; i += 1) {
            const finalNode = cache[i] && cache[i].data && cache[i].data.finalNode
            if (finalNode && finalNode.messageId === messageId) return finalNode
          }
        }
      } catch {
        /* 结构变了就退回深度遍历 */
      }

      const seen = new Set()
      let hit = null
      const walk = (value, depth) => {
        if (hit || value === null || typeof value !== 'object' || depth > 7 || seen.has(value)) return
        seen.add(value)
        if (Array.isArray(value)) {
          for (let i = 0; i < Math.min(value.length, 800); i += 1) walk(value[i], depth + 1)
          return
        }
        if (typeof value.messageId === 'string' && value.messageId === messageId) {
          hit = value
          return
        }
        const keys = Object.keys(value)
        for (let i = 0; i < Math.min(keys.length, 80); i += 1) walk(value[keys[i]], depth + 1)
      }
      walk(root, 0)
      return hit
    }

    /**
     * 取「这一轮」的完整正文。
     * 一条回复可能由多个步骤拼成（中间夹着工具调用），finalNode 只是最后一步，
     * 所以按 turn 把所有 assistant 步骤按 seq 排序后拼起来，并去重。
     */
    function collectTurnMarkdown(snapshot, messageId) {
      const target = snapshot ? findAssistantNode(snapshot, messageId) : null
      if (!target) return ''
      const direct = blocksToMarkdown(target.blocks)
      if (typeof target.turn !== 'number') return direct

      const found = []
      const seen = new Set()
      const walk = (value, depth) => {
        if (value === null || typeof value !== 'object' || depth > 8) return
        if (seen.has(value)) return
        seen.add(value)
        if (Array.isArray(value)) {
          for (let i = 0; i < Math.min(value.length, 900); i += 1) walk(value[i], depth + 1)
          return
        }
        if (value.kind === 'assistant' && Array.isArray(value.blocks) && value.turn === target.turn) {
          found.push(value)
          return
        }
        const keys = Object.keys(value)
        for (let i = 0; i < Math.min(keys.length, 80); i += 1) walk(value[keys[i]], depth + 1)
      }
      walk(snapshot, 0)

      const unique = []
      const dedupe = new Set()
      for (const node of found) {
        const key = `${node.messageId || ''}:${node.seq ?? ''}:${node.step ?? ''}`
        if (dedupe.has(key)) continue
        dedupe.add(key)
        unique.push(node)
      }
      unique.sort((a, b) => (a.seq ?? 0) - (b.seq ?? 0))
      const parts = unique.map((node) => blocksToMarkdown(node.blocks)).filter((text) => text.trim())
      if (!parts.length) return direct
      return parts.join('\n\n').trim()
    }

    function AssistantImportAction(props) {
      const [dialog, setDialog] = React.useState(null)
      const [notice, setNotice] = React.useState('')
      const [picker, setPicker] = React.useState(null)
      const [busy, setBusy] = React.useState(false)
      // 不在每次状态变化时重新渲染：selector 只回一个便宜的指纹，快照存进 ref，
      // 点击时才真正取正文。否则流式输出期间这个按钮会跟着每一帧重渲染。
      const snapRef = React.useRef(null)
      const fingerprint =
        typeof props.useChat === 'function'
          ? props.useChat((state) => {
              snapRef.current = state
              const nodes = state && state.nodes && state.nodes.valuesCache
              const order = state && state.order
              return `${nodes ? nodes.length : 0}:${order ? order.length : 0}`
            })
          : ''
      const messageId = props && props.messageId ? String(props.messageId) : ''
      const zh = currentLang() === 'zh'

      const extract = () => collectTurnMarkdown(snapRef.current, messageId)

      const readState = async () => {
        try {
          const response = await fetch(`${ROUTE}/state`)
          const body = await response.json()
          return body && body.ok ? body.value : null
        } catch {
          return null
        }
      }

      /** 把正文写进指定文稿：本地多文稿 + 宿主 state 双写，再通知面板。 */
      const writeIntoDraft = async (draftId, markdown) => {
        const data = loadDrafts()
        const items = data.items.slice()
        const index = items.findIndex((item) => item.id === draftId)
        const now = Date.now()
        if (index >= 0) items[index] = { ...items[index], markdown, updatedAt: now }
        else items.push({ id: draftId || newDraftId(), name: `${currentLang() === 'zh' ? '文稿' : 'Draft'} ${items.length + 1}`, markdown, updatedAt: now })
        const next = { activeId: index >= 0 ? draftId : items[items.length - 1].id, items }
        saveDrafts(next)
        const state = await readState()
        try {
          await fetch(`${ROUTE}/state`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: JSON.stringify({
              version: 1,
              prefs: (state && state.prefs) || {},
              doc: { title: '', markdown, updatedAt: now },
            }),
          })
        } catch (error) {
          console.error('[dsh-wechat-tool] 写入失败：', error)
        }
        bus.emit({ markdown, draftId: next.activeId })
      }

      const openPanel = () => {
        try {
          if (layoutApi && typeof layoutApi.selectPanel === 'function') layoutApi.selectPanel(PANEL_ID)
        } catch (error) {
          console.error('[dsh-wechat-tool] 打开工作台失败：', error)
        }
      }

      const onClick = async () => {
        const markdown = extract()
        if (!markdown.trim()) {
          setNotice(zh ? '这条消息里没有可导入的正文。' : 'No importable text in this message.')
          return
        }
        const data = loadDrafts()
        // 多篇文稿时先让用户选放哪一篇；只有一篇（或还没有）就直接导入
        if (data.items.length > 1) {
          setPicker({ markdown })
          return
        }
        const target = data.items[0]
        if (target && target.markdown.trim()) {
          setDialog({ markdown, existing: target.markdown, draftId: target.id })
          return
        }
        await writeIntoDraft(target ? target.id : newDraftId(), markdown)
        openPanel()
      }

      const choose = async (action) => {
        const current = dialog
        if (!current) return
        setBusy(true)
        try {
          if (action === 'replace') await writeIntoDraft(current.draftId, current.markdown)
          else if (action === 'append') await writeIntoDraft(current.draftId, `${current.existing.trimEnd()}\n\n${current.markdown}`)
          setDialog(null)
          openPanel()
        } finally {
          setBusy(false)
        }
      }

      const dialogNode = dialog
        ? React.createElement(ConfirmDialog, {
            open: true,
            title: zh ? '导入到公众号助手' : 'Import into WeChat Assistant',
            message: zh
              ? `工作台里已有 ${dialog.existing.length} 字，这次导入 ${dialog.markdown.length} 字。`
              : `The workbench has ${dialog.existing.length} characters; this import has ${dialog.markdown.length}.`,
            primary: zh ? '替换原文' : 'Replace',
            secondary: zh ? '追加文本' : 'Append',
            onPrimary: () => choose('replace'),
            onSecondary: () => choose('append'),
            onCancel: () => choose('cancel'),
            onClose: () => setDialog(null),
            hint: zh ? '「取消」不改内容只打开工作台；点 × 或空白处则不导入。' : 'Cancel keeps the draft; × or the backdrop cancels.',
          })
        : null

      return React.createElement(
        React.Fragment,
        null,
        React.createElement(
          Tip,
          { label: zh ? '导入到公众号助手' : 'Import into WeChat Assistant' },
          React.createElement(
            'button',
            {
              type: 'button',
              onClick,
              'aria-label': zh ? '导入到公众号助手' : 'Import into WeChat Assistant',
              style: {
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: 24,
                height: 24,
                padding: 0,
                border: 0,
                background: 'transparent',
                color: 'inherit',
                opacity: 0.75,
                cursor: 'pointer',
                borderRadius: 6,
              },
            },
            React.createElement(
              'svg',
              {
                width: 16,
                height: 16,
                viewBox: '0 0 24 24',
                fill: 'none',
                stroke: 'currentColor',
                strokeWidth: 1.7,
                strokeLinecap: 'round',
                strokeLinejoin: 'round',
                'aria-hidden': 'true',
              },
              React.createElement('rect', { x: 3.8, y: 2.8, width: 11.4, height: 18.4, rx: 2.4 }),
              React.createElement('path', { d: 'M6.6 7.4h5.4M6.6 10.6h5.4M6.6 13.8h3' }),
              React.createElement('path', { d: 'M17.2 9.2l2.3 2.3-4.7 4.7-2.5.4.4-2.5z' }),
            ),
          ),
        ),
        dialogNode,
        React.createElement(DraftPicker, {
          open: !!picker,
          drafts: picker ? loadDrafts() : null,
          chars: picker ? picker.markdown.length : 0,
          onPick: async (draftId) => {
            const data = loadDrafts()
            const item = data.items.find((entry) => entry.id === draftId)
            const markdown = picker ? picker.markdown : ''
            setPicker(null)
            if (item && item.markdown.trim()) {
              setDialog({ markdown, existing: item.markdown, draftId })
              return
            }
            await writeIntoDraft(draftId, markdown)
            openPanel()
          },
          onCreate: async () => {
            const markdown = picker ? picker.markdown : ''
            setPicker(null)
            await writeIntoDraft(newDraftId(), markdown)
            openPanel()
          },
          onClose: () => setPicker(null),
        }),
        React.createElement(ConfirmDialog, {
          open: !!notice,
          title: zh ? '提示' : 'Notice',
          message: notice,
          primary: zh ? '知道了' : 'OK',
          cancel: false,
          onPrimary: () => setNotice(''),
          onClose: () => setNotice(''),
        }),
      )
    }

    // ---------------------------------------------------------------- 注册
    return {
      name: 'wechat-typeset',
      inject: ['slots', 'locale', 'layout'],

      apply(ctx) {
        const report = (stage, error) => {
          try {
            fetch(`${ROUTE}/hello`, {
              method: 'POST',
              headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
              body: JSON.stringify({
                version: CLIENT_BUILD,
                stage,
                error: error ? String((error && error.message) || error) : null,
              }),
            }).catch(() => {})
          } catch {
            /* 报到失败不影响插件 */
          }
        }

        let failure = null
        const step = (label, fn) => {
          try {
            fn()
            return true
          } catch (error) {
            failure = failure || `${label}: ${(error && error.message) || error}`
            console.error(`[dsh-wechat-tool] ${label} 失败：`, error)
            return false
          }
        }

        console.info('[dsh-wechat-tool] apply', CLIENT_BUILD)

        step('locale', () => {
          if (ctx.locale && typeof ctx.locale.register === 'function') {
            ctx.effect(() => ctx.locale.register(NS, DICT))
          }
        })

        // 冷启动时宿主的插槽可能还没声明，直接 register 会抛错且不再重试。
        // slots.inject(name, cb) 会等该插槽就绪后再执行 cb —— dsh-context 也是这么写的。
        const registerInto = (name, options, component) => {
          const register = () => {
            try {
              return ctx.slots.register(options, component)
            } catch (error) {
              console.error(`[dsh-wechat-tool] 注册 ${name} 失败：`, error)
              return () => {}
            }
          }
          return ctx.effect(() => {
            // inject 会等插槽就绪再执行；宿主没有这个 API 时退回直接注册
            if (typeof ctx.slots.inject === 'function') {
              try {
                return ctx.slots.inject(name, register)
              } catch {
                return register()
              }
            }
            return register()
          })
        }

        step('sidebar', () =>
          registerInto(
            'sidebar.panellist',
            { name: 'sidebar.panellist', id: PANEL_ID, order: 6, label: () => (currentLang() === 'zh' ? '公众号助手' : 'WeChat Assistant'), locale: NS },
            (owner) => h(PanelIcon, { size: (owner && owner.size) || 16 }),
          ),
        )

        step('panel', () =>
          registerInto('main', { name: 'main', key: PANEL_ID, locale: NS }, (props) =>
            h(PanelBoundary, null, h(Workbench, props)),
          ),
        )

        step('assistant-actions', () =>
          registerInto(
            'conversation.chat.assistant-actions',
            { name: 'conversation.chat.assistant-actions', id: 'wx-typeset', order: 40, locale: NS },
            AssistantImportAction,
          ),
        )

        step('layout', () => {
          layoutApi = ctx.layout || null
        })

        // 看门狗：冷启动时插槽可能晚于 apply 就绪，检查行是否真的挂上，没挂上就补注册。
        step('watchdog', () => {
          const hasEntry = (slotName, id) => {
            try {
              const list = ctx.slots.entries(slotName)
              if (!Array.isArray(list)) return true
              return list.some((entry) => {
                const options = (entry && entry.options) || entry
                return options && (options.id === id || options.key === id)
              })
            } catch {
              return true
            }
          }
          const check = (attempt) => {
            const ok = hasEntry('sidebar.panellist', PANEL_ID)
            if (!ok) {
              console.warn(`[dsh-wechat-tool] 侧边栏行未挂上，第 ${attempt} 次补注册`)
              try {
                ctx.slots.register(
                  { name: 'sidebar.panellist', id: PANEL_ID, order: 6, label: () => (currentLang() === 'zh' ? '公众号助手' : 'WeChat Assistant'), locale: NS },
                  (owner) => h(PanelIcon, { size: (owner && owner.size) || 16 }),
                )
              } catch (error) {
                console.error('[dsh-wechat-tool] 补注册失败：', error)
              }
            }
            if (attempt < 3) setTimeout(() => check(attempt + 1), 1500)
          }
          setTimeout(() => check(1), 800)
        })
        if (!layoutApi) console.warn('[dsh-wechat-tool] 没有 layout 服务，关闭按钮会失效')

        console.info('[dsh-wechat-tool] registered', failure ? `（有失败：${failure}）` : 'ok')
        report(failure ? 'apply-partial' : 'apply', failure)
      },
    }
  },
})
