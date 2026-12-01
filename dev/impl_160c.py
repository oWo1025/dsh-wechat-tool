# -*- coding: utf-8 -*-
"""0.16.0 阶段三：调色板界面与接线。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: expected {count} got {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 状态
sub(
    "      const [paletteId, setPaletteId] = useState('fresh')",
    "      const [paletteId, setPaletteId] = useState('fresh')\n"
    "      const [customPalette, setCustomPalette] = useState(() => loadCustomPalette())\n"
    "      const [paletteOpen, setPaletteOpen] = useState(false)",
    "state",
)

# palettes 依赖自定义
sub(
    "      const palettes = useMemo(() => paletteList(), [])",
    "      const palettes = useMemo(() => paletteList(customPalette), [customPalette])",
    "palettes",
)

# themeObj 传自定义
sub(
    "        () => buildTheme({ themeId: 'morandi', size, paletteId, template: look }),\n        [size, paletteId, look],",
    "        () => buildTheme({ themeId: 'morandi', size, paletteId, template: look, customPalette }),\n        [size, paletteId, look, customPalette],",
    "themeobj",
)

# ---------------------------------------------------------------- 更新颜色
sub(
    "      const removeStyle = (id) => {",
    """      /** 改第 index 个自定义颜色（十六进制由调用方保证合法）。 */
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

      const removeStyle = (id) => {""",
    "handlers",
)

# ---------------------------------------------------------------- 下拉：自定义项
sub(
    """            h(Select, {
              value: paletteId,
              onChange: (value) => setPaletteId(value),
              options: palettes.map((item) => ({ value: item.id, label: item.name })),
            }),""",
    """            h(Select, {
              value: paletteId,
              onChange: (value) => {
                setPaletteId(value)
                if (value === 'custom') setPaletteOpen(true)
              },
              options: palettes.map((item) => ({ value: item.id, label: item.name })),
            }),""",
    "select-custom",
)

# ---------------------------------------------------------------- 调色浮层
sub(
    """        styleOpen
          ? h(""",
    """        paletteOpen
          ? h(
              'div',
              { className: 'wt-palette-pop' },
              h(
                'div',
                { className: 'wt-palette-head' },
                h('span', { className: 'wt-palette-title' }, t('customPalette')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: resetCustomPalette }, t('reset')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPaletteOpen(false) }, t('close')),
              ),
              h('div', { className: 'wt-palette-hint' }, t('customPaletteHint')),
              h(
                'div',
                { className: 'wt-palette-list' },
                customPalette.map((color, index) =>
                  h(
                    'div',
                    { className: 'wt-palette-slot', key: `${index}-${color}` },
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

        styleOpen
          ? h(""",
    "palette-pop",
)

# ---------------------------------------------------------------- 字典
sub(
    "        customDecos: '自定义装饰',",
    "        customDecos: '自定义装饰',\n"
    "        customPalette: '自定义配色',\n"
    "        customPaletteHint: '点色块用系统调色板取色，或直接输入 #rrggbb / rgb(r,g,b)。这些颜色供 @1–@6 与 @auto 取色。',\n"
    "        reset: '恢复默认',",
    "dict-zh",
)
sub(
    "        customDecos: 'Custom decorations',",
    "        customDecos: 'Custom decorations',\n"
    "        customPalette: 'Custom palette',\n"
    "        customPaletteHint: 'Pick with the system color picker or type #rrggbb / rgb(r,g,b). Used by @1–@6 and @auto.',\n"
    "        reset: 'Reset',",
    "dict-en",
)

# ---------------------------------------------------------------- 样式
sub(
    ".wt-style-pop{position:absolute;right:12px;top:48px;",
    ".wt-palette-pop{position:absolute;right:12px;top:48px;z-index:8;width:min(360px,calc(100% - 24px));\n"
    "background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;\n"
    "box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}\n"
    ".wt-palette-head{display:flex;align-items:center;gap:8px;margin-bottom:4px}\n"
    ".wt-palette-title{font-size:13px;font-weight:650}\n"
    ".wt-palette-hint{font-size:11.5px;color:var(--wt-muted);line-height:1.65;margin-bottom:10px}\n"
    ".wt-palette-list{display:flex;flex-direction:column;gap:6px}\n"
    ".wt-palette-slot{display:flex;align-items:center;gap:8px}\n"
    ".wt-color{width:30px;height:26px;padding:0;border:1px solid var(--wt-line);border-radius:7px;background:transparent;cursor:pointer}\n"
    ".wt-color::-webkit-color-swatch-wrapper{padding:2px}\n"
    ".wt-color::-webkit-color-swatch{border:0;border-radius:5px}\n"
    ".wt-hex{flex:1;min-width:0;height:26px;font-size:12px}\n"
    ".wt-color-del{border:0;background:transparent;color:var(--wt-muted);cursor:pointer;font-size:13px;padding:2px 4px;border-radius:4px}\n"
    ".wt-color-del:hover{color:var(--dsw-alias-state-error,#f04438)}\n"
    ".wt-color-add{height:26px;border-radius:7px;border:1px dashed var(--wt-line);background:transparent;color:var(--wt-muted);\n"
    "cursor:pointer;font-size:14px;line-height:1}\n"
    ".wt-color-add:hover{border-color:var(--wt-accent);color:var(--wt-accent)}\n"
    ".wt-palette-preview{display:flex;gap:4px;margin-top:10px}\n"
    ".wt-palette-preview span{flex:1;height:8px;border-radius:999px}\n"
    ".wt-style-pop{position:absolute;right:12px;top:48px;",
    "palette-css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stage3 ->", len(s), "chars")
