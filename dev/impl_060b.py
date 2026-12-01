# -*- coding: utf-8 -*-
"""0.6.0（修正锚点）：AI 腔定位、导入三选弹窗、tooltip 对齐、视觉。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: expected 1 got {n}"
    s = s.replace(old, new)
    print("ok", label)


# 1) aiSmell 记录位置
sub(
    """      const found = []
      for (const rule of AI_RULES) {
        rule.re.lastIndex = 0
        const hits = text.match(rule.re) || []
        if (!hits.length) continue
        if (rule.threshold && hits.length <= rule.threshold) continue
        found.push({ id: rule.id, label: rule.label, hint: rule.hint, count: hits.length })
      }""",
    """      const found = []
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
          label: rule.label,
          hint: rule.hint,
          count: hits.length,
          index: first.index,
          length: first.text.length,
          sample: first.text.slice(0, 40),
        })
      }""",
    "aiSmell-index",
)

# 2) Tip 组件
sub(
    "    /** ---------------------------------------------------------------\n     * 每条助手消息底部的「导入到公众号排版」按钮。",
    """    /** 仿宿主的深色圆角 tooltip：约 120ms 延迟，固定定位，移开即消。 */
    function Tip(props) {
      const [pos, setPos] = React.useState(null)
      const timer = React.useRef(0)
      const show = (event) => {
        const rect = event.currentTarget.getBoundingClientRect()
        window.clearTimeout(timer.current)
        timer.current = window.setTimeout(() => setPos({ x: rect.left + rect.width / 2, y: rect.top }), 120)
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
                  top: pos.y - 8,
                  transform: 'translate(-50%,-100%)',
                  background: 'rgba(28,32,38,.95)',
                  color: '#fff',
                  fontSize: 11.5,
                  lineHeight: 1.5,
                  padding: '4px 8px',
                  borderRadius: 6,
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
     * 每条助手消息底部的「导入到公众号排版」按钮。""",
    "tip-component",
)

# 3) 底栏 AI 徽标 → 可点按钮
sub(
    """                  h(
                    'span',
                    { className: 'wt-badge', key: 'ai', title: aiIssues.map((i) => i.label).join(' · ') },
                    h('span', { className: aiIssues.length ? 'wt-dot wt-dot-warn' : 'wt-dot' }),
                    aiIssues.length ? t('aiCount', aiIssues.length) : t('aiClean'),
                  ),""",
    """                    aiIssues.length
                      ? h(
                          'button',
                          {
                            type: 'button',
                            className: 'wt-badge wt-badge-btn',
                            key: 'ai',
                            onClick: () => setAiOpen((v) => !v),
                            title: aiIssues.map((i) => i.label).join(' · '),
                          },
                          h('span', { className: 'wt-dot wt-dot-warn' }),
                          t('aiCount', aiIssues.length),
                          h('span', { style: { fontSize: 10, marginLeft: 2 } }, aiOpen ? '▾' : '▸'),
                        )
                      : h('span', { className: 'wt-badge', key: 'ai' }, h('span', { className: 'wt-dot' }), t('aiClean')),""",
    "ai-badge",
)

# 4) aiOpen 状态
sub(
    "      const [syncScroll, setSyncScroll] = useState(true)",
    "      const [syncScroll, setSyncScroll] = useState(true)\n      const [aiOpen, setAiOpen] = useState(false)",
    "ai-state",
)

# 5) AI 明细浮层
sub(
    """        h(
          'div',
          { className: 'wt-foot' },""",
    """        aiOpen && aiIssues.length
          ? h(
              'div',
              { className: 'wt-ai-pop' },
              h('div', { className: 'wt-ai-pop-title' }, t('aiTitle')),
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
          { className: 'wt-foot' },""",
    "ai-popover",
)

# 6) 字典（10 空格缩进）
sub(
    "        elementsLib: '元素库',",
    "        elementsLib: '元素库',\n        locate: '定位',",
    "dict-zh",
)
sub(
    "        elementsLib: 'Elements',",
    "        elementsLib: 'Elements',\n        locate: 'Locate',",
    "dict-en",
)

# 7) 样式
sub(
    ".wt-pane-head svg{color:var(--wt-muted);flex:none}",
    ".wt-pane-head svg{color:var(--wt-muted);flex:none}\n"
    ".wt-badge-btn{border:0;background:transparent;padding:0;font:inherit;color:inherit;cursor:pointer;display:inline-flex;align-items:center;gap:5px}\n"
    ".wt-badge-btn:hover{color:var(--wt-ink)}\n"
    ".wt-ai-pop{position:absolute;left:14px;bottom:34px;z-index:6;width:min(560px,calc(100% - 28px));background:var(--wt-surface);\n"
    "border:1px solid var(--wt-line);border-radius:12px;box-shadow:0 14px 36px -16px rgba(0,0,0,.3);padding:10px 12px}\n"
    ".wt-ai-pop-title{font-size:12px;font-weight:650;color:var(--wt-ink);margin-bottom:6px}\n"
    ".wt-ai-row{display:flex;align-items:center;gap:8px;padding:4px 0;font-size:12px;line-height:1.5;border-top:1px solid var(--wt-border)}\n"
    ".wt-ai-row:first-of-type{border-top:0}\n"
    ".wt-ai-label{flex:none;color:var(--dsw-alias-state-warning,#f79009);font-weight:600}\n"
    ".wt-ai-sample{flex:none;color:var(--wt-ink);max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".wt-ai-hint{flex:1;min-width:0;color:var(--wt-muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".wt-ai-locate{flex:none;height:22px;padding:0 8px;border-radius:6px;border:1px solid var(--wt-line);background:transparent;\n"
    "color:var(--wt-ink);font-size:11.5px;cursor:pointer}\n"
    ".wt-ai-locate:hover{border-color:var(--wt-accent);color:var(--wt-accent)}",
    "ai-css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
