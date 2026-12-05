# -*- coding: utf-8 -*-
"""1.5.0：标题面板加配方缩略图、自定义 SVG 右侧装饰、JSON 导入导出。"""
import io
import json
import os
import subprocess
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
    "      const [hdDy, setHdDy] = useState(0)",
    "      const [hdDy, setHdDy] = useState(0)\n"
    "      const [hdCustom, setHdCustom] = useState('')\n"
    "      const [hdCustomList, setHdCustomList] = useState([])\n"
    "      const [hdImport, setHdImport] = useState('')\n"
    "      const hdSvgInput = useRef(null)",
    "state",
)

# ---------------------------------------------------------------- 2. 形状列表加「自定义 SVG」
sub(
    "        { id: 'flower', label: '小花（装饰库）' },",
    "        { id: 'flower', label: '小花（装饰库）' },\n"
    "        { id: 'custom', label: '自定义 SVG' },",
    "shape-list",
)

# ---------------------------------------------------------------- 3. buildHdeco 支持自定义 SVG
sub(
    "          } else if (hdShape === 'flower') {",
    "          } else if (hdShape === 'custom') {\n"
    "            tail.shape = 'deco'\n"
    "            tail.deco = hdCustom\n"
    "            tail.width = hdWidth + 'px'\n"
    "            tail.height = hdWidth + 'px'\n"
    "            tail.color = '%MAIN%'\n"
    "            tail.color2 = '%MAIN_SOFT%'\n"
    "          } else if (hdShape === 'flower') {",
    "build-custom",
)

# ---------------------------------------------------------------- 4. 自定义库加载 / 上传 / JSON
sub(
    "      const removeStyle = (id) => {",
    """      /** 重新读一遍自定义装饰库 */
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
            const name = String(file.name || '自定义装饰').replace(/\\.svg$/i, '').slice(0, 20)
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
          const block = '::: hdeco\\n' + JSON.stringify(cfg, null, 2) + '\\n:::\\n'
          const re = /^::: hdeco[\\s\\S]*?^:::[ \\t]*$/m
          commit(re.test(markdown) ? markdown.replace(re, block.replace(/\\n$/, '')) : block + '\\n' + markdown)
          setHdImport('')
          setPop('')
          flash(t('hdImported'))
        } catch {
          flash(t('hdImportBad'))
        }
      }

      const removeStyle = (id) => {""",
    "handlers",
)

# ---------------------------------------------------------------- 5. 缩略图（用真渲染，缩放显示）
sub(
    "      const hdConfig = buildHdeco()",
    """      // 每个配方的缩略图：用真渲染器画一行标题，再按比例缩放，所见即所得
      const hdThumbs = (() => {
        const out = {}
        hdRecipes.forEach((r) => {
          try {
            const src = '::: hdeco\\n' + JSON.stringify({ levels: { h2: r.id }, recipes: {} }) + '\\n:::\\n\\n## 示例标题\\n'
            out[r.id] = vendor.render.render(src, themeObj, {})
          } catch {
            out[r.id] = ''
          }
        })
        return out
      })()

      const hdConfig = buildHdeco()""",
    "thumbs",
)

# ---------------------------------------------------------------- 6. 面板：缩略图卡片
sub(
    """                    r.name,
                  ),
                ),
              ),""",
    """                    h(
                      'span',
                      { className: 'wt-hd-thumb', dangerouslySetInnerHTML: { __html: sanitizeHtml(hdThumbs[r.id] || '') } },
                    ),
                    h('span', { className: 'wt-hd-name' }, r.name),
                  ),
                ),
              ),""",
    "cards",
)

# ---------------------------------------------------------------- 7. 面板：自定义 SVG 选择 + 上传
sub(
    "                h(\n                  'label',\n                  { className: 'wt-hd-field' },\n                  h('span', null, `${t('hdWidth')} ${hdWidth}px`),",
    """                hdShape === 'custom'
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
                  h('span', null, `${t('hdWidth')} ${hdWidth}px`),""",
    "custom-ui",
)

# ---------------------------------------------------------------- 8. 面板：JSON 导入导出
sub(
    """              h(
                'div',
                { className: 'wt-hd-actions' },""",
    """              h(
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
                { className: 'wt-hd-actions' },""",
    "json-ui",
)

# ---------------------------------------------------------------- 9. 打开面板时载入自定义库
sub(
    "                  onClick: () => setPop(pop === 'heading' ? '' : 'heading'),",
    "                  onClick: () => {\n"
    "                    const next = pop === 'heading' ? '' : 'heading'\n"
    "                    if (next) loadCustomDecos()\n"
    "                    setPop(next)\n"
    "                  },",
    "open-hook",
)

# ---------------------------------------------------------------- 10. 样式
sub(
    ".wt-hd-card{height:34px;",
    ".wt-hd-card{height:62px;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;\n"
    "padding:4px 6px;gap:2px;",
    "css-card",
)
sub(
    ".wt-hd-card.is-on{",
    ".wt-hd-thumb{display:block;height:34px;overflow:hidden;transform:scale(.42);transform-origin:left top;width:250%}\n"
    ".wt-hd-name{display:block;font-size:10.5px;color:var(--wt-caption);text-align:center;line-height:1.2}\n"
    ".wt-hd-json{margin-top:8px;font-size:11.5px;color:var(--wt-muted)}\n"
    ".wt-hd-json summary{cursor:pointer;user-select:none}\n"
    ".wt-hd-json-body{display:flex;flex-direction:column;gap:6px;margin-top:6px}\n"
    ".wt-hd-import{min-height:64px;font-size:11px;font-family:ui-monospace,Menlo,monospace}\n"
    ".wt-hd-card.is-on{",
    "css-json",
)

# ---------------------------------------------------------------- 11. 文案
sub(
    "        hdButton: '标题',",
    "        hdButton: '标题',\n"
    "        hdCustomPick: '选择自定义 SVG',\n"
    "        hdCustomEmpty: '（还没有上传过）',\n"
    "        hdCustomUpload: '上传新的 SVG',\n"
    "        hdCustomUploadBtn: '选择文件',\n"
    "        hdSvgAdded: '已加入装饰库并选中',\n"
    "        hdSvgBad: '这个 SVG 读不出来',\n"
    "        hdJsonTitle: '导入 / 导出配方（JSON）',\n"
    "        hdExport: '复制当前配置',\n"
    "        hdExported: '配置 JSON 已复制',\n"
    "        hdImportHint: '把别人给的 hdeco JSON 粘到这里 → 导入并应用到文稿',\n"
    "        hdImportBtn: '导入并应用',\n"
    "        hdImported: '已导入配置并写入文稿',\n"
    "        hdImportEmpty: '先粘贴一段 JSON',\n"
    "        hdImportBad: 'JSON 格式不对（需要有 levels 字段）',",
    "dict-zh",
)

sub(
    "        hdButton: 'Headings',",
    "        hdButton: 'Headings',\n"
    "        hdCustomPick: 'Custom SVG',\n"
    "        hdCustomEmpty: '(none uploaded yet)',\n"
    "        hdCustomUpload: 'Upload a new SVG',\n"
    "        hdCustomUploadBtn: 'Choose file',\n"
    "        hdSvgAdded: 'Added to the library and selected',\n"
    "        hdSvgBad: 'Could not read that SVG',\n"
    "        hdJsonTitle: 'Import / export recipe (JSON)',\n"
    "        hdExport: 'Copy current config',\n"
    "        hdExported: 'Config JSON copied',\n"
    "        hdImportHint: 'Paste an hdeco JSON here → import into the draft',\n"
    "        hdImportBtn: 'Import and apply',\n"
    "        hdImported: 'Config imported into the draft',\n"
    "        hdImportEmpty: 'Paste some JSON first',\n"
    "        hdImportBad: 'Invalid JSON (needs a levels field)',",
    "dict-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
