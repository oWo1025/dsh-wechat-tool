# -*- coding: utf-8 -*-
"""0.16.0：撤销/重做图标、默认可爱风、自定义配色。"""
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


# ---------------------------------------------------------------- 1. 撤销/重做图标
sub(
    "    /** 元素库：叠起来的三层。 */",
    """    /** 撤销：向左的回环箭头。 */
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

    /** 元素库：叠起来的三层。 */""",
    "icons",
)

sub(
    """            { type: 'button', className: 'wt-btn', onClick: undo, disabled: past.current.length === 0, title: t('undoHint') },
            '↶',
          ),""",
    """            { type: 'button', className: 'wt-btn wt-btn-icon', onClick: undo, disabled: past.current.length === 0, title: t('undoHint') },
            h(IconUndo),
          ),""",
    "undo-btn",
)

sub(
    """            { type: 'button', className: 'wt-btn', onClick: redo, disabled: future.current.length === 0, title: t('redoHint') },
            '↷',
          ),""",
    """            { type: 'button', className: 'wt-btn wt-btn-icon', onClick: redo, disabled: future.current.length === 0, title: t('redoHint') },
            h(IconRedo),
          ),""",
    "redo-btn",
)

sub(
    ".wt-btn.wt-btn-primary{background:var(--wt-primary);",
    ".wt-btn-icon{display:inline-flex;align-items:center;justify-content:center;width:27px;padding:0;color:var(--wt-muted)}\n"
    ".wt-btn-icon:hover{color:var(--wt-ink)}\n"
    ".wt-btn-icon:disabled{opacity:.4;cursor:not-allowed}\n"
    ".wt-btn.wt-btn-primary{background:var(--wt-primary);",
    "icon-css",
)

# ---------------------------------------------------------------- 2. 默认可爱风
sub(
    """            if (typeof prefs.template === 'string' && prefs.template) {
              const tpl = A_templateById(prefs.template)
              if (tpl) setLook(tpl)
            }""",
    "",
    "noop-unused",
    count=0,
) if False else None

sub(
    """            if (typeof prefs.size === 'number' && prefs.size >= 12 && prefs.size <= 20) setSize(prefs.size)
            if (typeof prefs.palette === 'string' && prefs.palette) setPaletteId(prefs.palette)
            if (typeof prefs.template === 'string' && prefs.template) {
              const tpl = templateList().find((item) => item.id === prefs.template)
              if (tpl) setLook(tpl)
            }
            setOnboarded(prefs.onboarded === true)""",
    """            if (typeof prefs.size === 'number' && prefs.size >= 12 && prefs.size <= 20) setSize(prefs.size)
            if (typeof prefs.palette === 'string' && prefs.palette) setPaletteId(prefs.palette)
            // 默认外观用「可爱风」：新用户一进来就看到成品，比空白页有说服力
            const savedTemplate = typeof prefs.template === 'string' && prefs.template ? prefs.template : 'cute'
            const tpl = templateList().find((item) => item.id === savedTemplate)
            if (tpl) {
              setLook(tpl)
              const hasDraft = typeof state.doc?.markdown === 'string' && state.doc.markdown.trim() !== ''
              if (!hasDraft && !prefs.template) {
                setMarkdown(templateMarkdown(tpl))
                setOnboarded(true)
              }
            }
            setOnboarded(prefs.onboarded === true || (!prefs.template && !!tpl))""",
    "default-cute",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stage1 ->", len(s), "chars")
