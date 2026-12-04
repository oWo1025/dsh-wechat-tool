# -*- coding: utf-8 -*-
"""功能说明页：面板内整页帮助，覆盖所有语法（含渐变、重叠像素等复杂项）。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
P = os.path.join(ROOT, "src", "shell.js")
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. 说明数据 + 组件
GUIDE_CODE = r'''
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
      const [filter, setFilter] = React.useState('')
      const kw = filter.trim()
      return h(
        'div',
        { className: 'wt-guide' },
        h(
          'div',
          { className: 'wt-guide-head' },
          h('b', null, currentLang() === 'zh' ? '功能说明' : 'Feature guide'),
          h('span', { className: 'wt-guide-sub' }, currentLang() === 'zh' ? '所有语法都能直接复制去用' : 'Copy any syntax into the editor'),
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

'''

sub("    /** 元素库分组图标：展开时随 is-open 变成主题色胶囊。 */", GUIDE_CODE + "    /** 元素库分组图标：展开时随 is-open 变成主题色胶囊。 */", "guide-component")

# ---------------------------------------------------------------- 2. 状态
sub(
    "      const [imgReplace, setImgReplace] = useState({})",
    "      const [imgReplace, setImgReplace] = useState({})\n      const [guideOpen, setGuideOpen] = useState(false)",
    "state",
)

# ---------------------------------------------------------------- 3. 帮助浮层里加入口
sub(
    "                h(\n                  'a',\n                  { href: COMMUNITY_URL, target: '_blank', rel: 'noopener noreferrer', className: 'wt-help-link' },\n                  t('communityLink'),\n                ),",
    "                h(\n                  'button',\n                  {\n                    type: 'button',\n                    className: 'wt-btn',\n                    style: { marginTop: 8, width: '100%' },\n                    onClick: () => {\n                      setPop('')\n                      setGuideOpen(true)\n                    },\n                  },\n                  currentLang() === 'zh' ? '完整功能说明' : 'Full feature guide',\n                ),\n                h(\n                  'a',\n                  { href: COMMUNITY_URL, target: '_blank', rel: 'noopener noreferrer', className: 'wt-help-link' },\n                  t('communityLink'),\n                ),",
    "help-entry",
)

# ---------------------------------------------------------------- 4. 渲染整页
sub(
    "      return h(\n        'div',\n        { className: 'wt-root' },\n        h('style', null, CSS),",
    "      return h(\n        'div',\n        { className: 'wt-root' },\n        h('style', null, CSS),\n        guideOpen ? h(GuidePage, { onClose: () => setGuideOpen(false) }) : null,",
    "render-guide",
)

# ---------------------------------------------------------------- 5. 样式
sub(
    ".wt-img-pop{",
    ".wt-guide{position:absolute;inset:0;z-index:20;display:flex;flex-direction:column;background:var(--wt-surface)}\n"
    ".wt-guide-head{display:flex;align-items:center;gap:8px;padding:10px 14px;border-bottom:1px solid var(--wt-line)}\n"
    ".wt-guide-head b{font-size:13px}\n"
    ".wt-guide-sub{font-size:11.5px;color:var(--wt-muted)}\n"
    ".wt-guide-search{width:180px;height:26px;font-size:12px}\n"
    ".wt-guide-body{flex:1;overflow:auto;padding:14px 18px 40px;max-width:820px;margin:0 auto;width:100%}\n"
    ".wt-guide-sec{margin-bottom:18px}\n"
    ".wt-guide-sec h3{margin:0 0 8px;font-size:13px;color:var(--wt-accent);letter-spacing:.3px}\n"
    ".wt-guide-item{padding:8px 0;border-top:1px solid var(--wt-border)}\n"
    ".wt-guide-name{font-size:12.5px;font-weight:600;margin-bottom:4px}\n"
    ".wt-guide-syntax{display:flex;align-items:center;gap:8px;background:var(--wt-hover);border-radius:6px;padding:5px 8px;margin-bottom:4px}\n"
    ".wt-guide-syntax code{flex:1;font-size:11.5px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-wrap;word-break:break-all;color:var(--wt-ink)}\n"
    ".wt-btn-mini{height:20px;padding:0 8px;font-size:11px}\n"
    ".wt-guide-desc{margin:0;font-size:12px;line-height:1.7;color:var(--wt-muted)}\n"
    ".wt-img-pop{",
    "css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
