# -*- coding: utf-8 -*-
"""0.14.0：弹窗互斥、自定义下拉、主按钮配色修复。"""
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


# ---------------------------------------------------------------- 1. 单一弹窗状态
sub(
    """      const [helpOpen, setHelpOpen] = useState(false)
      const [menuOpen, setMenuOpen] = useState(false)""",
    """      // 顶部浮层同一时间只开一个：开新的会自动收起旧的
      const [pop, setPop] = useState('')
      const togglePop = (name) => setPop((current) => (current === name ? '' : name))
      const menuOpen = pop === 'menu'
      const helpOpen = pop === 'help'""",
    "pop-state",
)

sub(
    """      const [aiOpen, setAiOpen] = useState(false)
      const [styleOpen, setStyleOpen] = useState(false)""",
    "      const aiOpen = pop === 'ai'\n      const styleOpen = pop === 'style'",
    "style-pop",
)

# Esc：先关浮层
sub(
    """            if (helpOpen) setHelpOpen(false)
            else if (menuOpen) setMenuOpen(false)
            else closePanel()""",
    """            if (pop) setPop('')
            else closePanel()""",
    "esc",
)

sub("      }, [helpOpen, menuOpen, markdown])", "      }, [pop, markdown])", "esc-deps")

# 各按钮改为 togglePop
sub("onClick: () => setMenuOpen((v) => !v)", "onClick: () => togglePop('menu')", "toggle-menu")
sub("onClick: () => setHelpOpen((v) => !v)", "onClick: () => togglePop('help')", "toggle-help")
sub("onClick: () => setStyleOpen((v) => !v)", "onClick: () => togglePop('style')", "toggle-style")
sub("onClick: () => setAiOpen((v) => !v)", "onClick: () => togglePop('ai')", "toggle-ai")

n_menu = s.count("setMenuOpen(false)")
s = s.replace("setMenuOpen(false)", "setPop('')")
print("ok menu-close ×", n_menu)

# ---------------------------------------------------------------- 2. 自定义下拉
sub(
    "    /** 仿宿主的深色圆角 tooltip：约 120ms 延迟，固定定位，移开即消。 */",
    """    /** 轻量下拉：避免原生 select 的系统控件观感。 */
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
      return React.createElement(
        'div',
        { className: 'wt-dd', ref: boxRef },
        React.createElement(
          'button',
          {
            type: 'button',
            className: open ? 'wt-dd-btn is-open' : 'wt-dd-btn',
            onClick: () => setOpen((value) => !value),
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

    /** 仿宿主的深色圆角 tooltip：约 120ms 延迟，固定定位，移开即消。 */""",
    "select-component",
)

# 三个下拉替换
sub(
    """            h(
              'select',
              { className: 'wt-select', value: look ? look.id : '', onChange: (event) => applyTemplate(event.target.value) },
              h('option', { value: '' }, t('templateDefault')),
              templates.map((tpl) => h('option', { key: tpl.id, value: tpl.id }, tpl.name)),
            ),""",
    """            h(Select, {
              value: look ? look.id : '',
              onChange: (value) => applyTemplate(value),
              options: [{ value: '', label: t('templateDefault') }].concat(templates.map((tpl) => ({ value: tpl.id, label: tpl.name }))),
            }),""",
    "dd-template",
)

sub(
    """            h(
              'select',
              { className: 'wt-select', value: String(size), onChange: (event) => setSize(Number(event.target.value)) },
              SIZES.map((value) => h('option', { key: value, value: String(value) }, `${value}px`)),
            ),""",
    """            h(Select, {
              value: String(size),
              onChange: (value) => setSize(Number(value)),
              options: SIZES.map((value) => ({ value: String(value), label: `${value}px` })),
            }),""",
    "dd-size",
)

sub(
    """            h(
              'select',
              { className: 'wt-select', value: paletteId, onChange: (event) => setPaletteId(event.target.value) },
              palettes.map((item) => h('option', { key: item.id, value: item.id }, item.name)),
            ),""",
    """            h(Select, {
              value: paletteId,
              onChange: (value) => setPaletteId(value),
              options: palettes.map((item) => ({ value: item.id, label: item.name })),
            }),""",
    "dd-palette",
)

# 文风面板里的模式下拉保持原生（在面板内），只把它样式统一
# ---------------------------------------------------------------- 3. 主按钮配色
sub(
    ".wt-btn-primary{background:var(--wt-primary);border-color:var(--wt-on-primary);color:var(--wt-on-primary);font-weight:600}",
    ".wt-btn.wt-btn-primary{background:var(--wt-primary);border-color:transparent;color:#fff;font-weight:600}\n"
    ".wt-btn.wt-btn-primary:hover,.wt-btn.wt-btn-primary:active{background:var(--wt-primary-hover);color:#fff;filter:none}",
    "primary-fix",
)

sub(
    ".wt-btn-primary:hover{filter:brightness(1.06)}",
    ".wt-btn.wt-btn-primary:disabled{background:var(--wt-line);color:var(--wt-muted);cursor:not-allowed}",
    "primary-hover-fix",
)

# token：主色回到品牌蓝，hover 自己算
sub(
    "--wt-primary:var(--dsw-alias-button-primary-fill,var(--dsw-alias-brand-primary-new-color,#4d6bfe));\n"
    "--wt-primary-hover:var(--dsw-alias-button-primary-hover,var(--dsw-alias-brand-primary-new-color,#3f5cf0));",
    "--wt-primary:var(--dsw-alias-brand-primary-new-color,#4d6bfe);\n"
    "--wt-primary-hover:color-mix(in srgb,var(--wt-primary) 88%,#000);",
    "primary-token",
)

# ---------------------------------------------------------------- 4. 下拉样式
sub(
    ".wt-select{height:27px;",
    ".wt-dd{position:relative;display:inline-flex}\n"
    ".wt-dd-btn{display:inline-flex;align-items:center;gap:6px;height:27px;max-width:170px;padding:0 8px;cursor:pointer;\n"
    "border-radius:8px;border:1px solid var(--wt-line);background:var(--wt-surface);color:var(--wt-ink);font-size:12.5px;font:inherit;font-size:12.5px}\n"
    ".wt-dd-btn:hover{background:var(--wt-hover);border-color:var(--wt-line-strong)}\n"
    ".wt-dd-btn.is-open{border-color:var(--wt-accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--wt-accent) 14%,transparent)}\n"
    ".wt-dd-label{max-width:132px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".wt-dd-caret{flex:none;color:var(--wt-muted);transition:transform .16s ease}\n"
    ".wt-dd-btn.is-open .wt-dd-caret{transform:rotate(180deg)}\n"
    ".wt-dd-list{position:absolute;left:0;top:calc(100% + 5px);z-index:30;min-width:100%;max-height:240px;overflow:auto;\n"
    "padding:4px;border-radius:10px;border:1px solid var(--wt-line);background:var(--wt-surface);\n"
    "box-shadow:var(--wt-elev-soft),inset 0 0 0 .5px var(--wt-border)}\n"
    ".wt-dd-item{display:block;width:100%;text-align:left;padding:6px 8px;border:0;border-radius:7px;background:transparent;\n"
    "color:var(--wt-ink);font:inherit;font-size:12.5px;cursor:pointer;white-space:nowrap}\n"
    ".wt-dd-item:hover{background:var(--wt-hover)}\n"
    ".wt-dd-item.is-on{background:color-mix(in srgb,var(--wt-accent) 12%,transparent);color:var(--wt-accent);font-weight:600}\n"
    ".wt-select{height:27px;",
    "dd-css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
