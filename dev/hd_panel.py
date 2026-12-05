# -*- coding: utf-8 -*-
"""标题装饰可视化面板：7 个配方缩略卡 + 右侧装饰选择 + 滑杆 + 实时预览 + 一键应用。"""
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


# ---------------------------------------------------------------- 1. 状态
sub(
    "      const [guideOpen, setGuideOpen] = useState(false)",
    "      const [guideOpen, setGuideOpen] = useState(false)\n"
    "      const [hdPreset, setHdPreset] = useState('card-bar-tail')\n"
    "      const [hdLevels, setHdLevels] = useState(['h2'])\n"
    "      const [hdShape, setHdShape] = useState('rect')\n"
    "      const [hdWidth, setHdWidth] = useState(60)\n"
    "      const [hdFront, setHdFront] = useState(false)\n"
    "      const [hdDx, setHdDx] = useState(0)\n"
    "      const [hdDy, setHdDy] = useState(0)",
    "state",
)

# ---------------------------------------------------------------- 2. 配置构建 + 应用
sub(
    "      const removeStyle = (id) => {",
    """      /* ---------- 标题装饰：把面板里的选择拼成 ::: hdeco 配置 ---------- */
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

      const hdConfig = buildHdeco()
      const hdPreviewHtml = (() => {
        try {
          const cfgJson = JSON.stringify(hdConfig)
          const src = '::: hdeco\\n' + cfgJson + '\\n:::\\n\\n## 这一节讲什么\\n'
          const out = vendor.render.render(src, themeObj, {})
          return out || ''
        } catch {
          return ''
        }
      })()

      /** 写入文稿：替换已有 hdeco 块，或插到最前面 */
      const applyHdeco = () => {
        const block = '::: hdeco\\n' + JSON.stringify(hdConfig, null, 2) + '\\n:::\\n'
        const re = /^::: hdeco[\\s\\S]*?^:::[ \\t]*$/m
        const next = re.test(markdown) ? markdown.replace(re, block.replace(/\\n$/, '')) : block + '\\n' + markdown
        commit(next)
        setPop('')
        flash(t('hdApplied'))
      }

      /** 只给当前光标所在标题加单段覆盖 */
      const applyHdecoInline = () => {
        insertSnippet({ md: ' :h[' + hdPreset + ']:' })
        setPop('')
        flash(t('hdInlineApplied'))
      }

      const removeStyle = (id) => {""",
    "hd-logic",
)

# ---------------------------------------------------------------- 3. 工具栏按钮
sub(
    "                  title: t('imgPanelTitle'),\n                },\n                t('imgPanel'),\n              ),",
    "                  title: t('imgPanelTitle'),\n                },\n                t('imgPanel'),\n              ),\n"
    "              h(\n"
    "                'button',\n"
    "                {\n"
    "                  type: 'button',\n"
    "                  className: 'wt-btn',\n"
    "                  onClick: () => setPop(pop === 'heading' ? '' : 'heading'),\n"
    "                  title: t('hdTitle'),\n"
    "                },\n"
    "                t('hdButton'),\n"
    "              ),",
    "toolbar",
)

# ---------------------------------------------------------------- 4. 浮层
sub(
    "        pop === 'images'\n          ? h(",
    """        pop === 'heading'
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
                    r.name,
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
              h('div', { className: 'wt-hd-row' }, t('hdPreview')),
              h('div', { className: 'wt-hd-preview', dangerouslySetInnerHTML: { __html: sanitizeHtml(hdPreviewHtml) } }),
              h(
                'div',
                { className: 'wt-hd-actions' },
                h('button', { type: 'button', className: 'wt-btn', onClick: applyHdecoInline }, t('hdInline')),
                h('button', { type: 'button', className: 'wt-btn wt-btn-primary', onClick: applyHdeco }, t('hdApply')),
              ),
            )
          : null,

        pop === 'images'
          ? h(""",
    "popover",
)

# ---------------------------------------------------------------- 5. 样式
sub(
    ".wt-guide{",
    ".wt-hd-pop{position:absolute;right:12px;top:48px;z-index:9;width:min(520px,calc(100% - 24px));\n"
    "max-height:74vh;overflow:auto;background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;\n"
    "box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}\n"
    ".wt-hd-row{margin:8px 0 4px;font-size:12px;font-weight:600;color:var(--wt-muted)}\n"
    ".wt-hd-chips{display:flex;gap:6px;margin-bottom:4px}\n"
    ".wt-chip{height:24px;padding:0 12px;border-radius:999px;border:1px solid var(--wt-border);\n"
    "background:var(--wt-surface);color:var(--wt-ink);font-size:11.5px;cursor:pointer}\n"
    ".wt-chip.is-on{background:var(--wt-accent);border-color:var(--wt-accent);color:#fff}\n"
    ".wt-hd-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}\n"
    ".wt-hd-card{height:34px;border-radius:8px;border:1px solid var(--wt-border);background:var(--wt-hover);\n"
    "color:var(--wt-ink);font-size:11.5px;cursor:pointer;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".wt-hd-card.is-on{border-color:var(--wt-accent);box-shadow:inset 0 0 0 1px var(--wt-accent);font-weight:600}\n"
    ".wt-hd-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px 12px;margin:8px 0}\n"
    ".wt-hd-field{display:flex;flex-direction:column;gap:4px;font-size:11.5px;color:var(--wt-muted)}\n"
    ".wt-hd-field .wt-input{height:26px;font-size:11.5px}\n"
    ".wt-hd-field input[type=range]{width:100%}\n"
    ".wt-hd-check{display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--wt-muted);margin:4px 0 8px}\n"
    ".wt-hd-preview{border:1px dashed var(--wt-border);border-radius:8px;padding:10px 12px;background:#fff;\n"
    "max-height:150px;overflow:hidden}\n"
    ".wt-hd-actions{display:flex;gap:8px;justify-content:flex-end;margin-top:10px}\n"
    ".wt-guide{",
    "css",
)

# ---------------------------------------------------------------- 6. 文案
sub(
    "        imgPanel: '图片',",
    "        imgPanel: '图片',\n"
    "        hdButton: '标题',\n"
    "        hdTitle: '标题装饰',\n"
    "        hdLevels: '作用级别',\n"
    "        hdPreset: '样式配方',\n"
    "        hdShape: '右侧装饰',\n"
    "        hdWidth: '装饰宽度',\n"
    "        hdFront: '浮在标题上层',\n"
    "        hdOffsetX: '左右微调',\n"
    "        hdOffsetY: '上下微调',\n"
    "        hdPreview: '实时预览',\n"
    "        hdApply: '应用到文稿',\n"
    "        hdInline: '只改这一行',\n"
    "        hdApplied: '已写入标题装饰配置',\n"
    "        hdInlineApplied: '已在光标处插入单段覆盖标记',",
    "dict-zh",
)

sub(
    "        imgPanel: 'Images',",
    "        imgPanel: 'Images',\n"
    "        hdButton: 'Headings',\n"
    "        hdTitle: 'Heading decoration',\n"
    "        hdLevels: 'Applied to',\n"
    "        hdPreset: 'Recipe',\n"
    "        hdShape: 'Right ornament',\n"
    "        hdWidth: 'Ornament width',\n"
    "        hdFront: 'Float above the title',\n"
    "        hdOffsetX: 'Offset X',\n"
    "        hdOffsetY: 'Offset Y',\n"
    "        hdPreview: 'Live preview',\n"
    "        hdApply: 'Apply to draft',\n"
    "        hdInline: 'Only this heading',\n"
    "        hdApplied: 'Heading decoration written',\n"
    "        hdInlineApplied: 'Per-heading marker inserted',",
    "dict-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
