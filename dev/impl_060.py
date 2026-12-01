# -*- coding: utf-8 -*-
"""0.6.0：AI 腔定位、导入三选弹窗、tooltip 对齐、弹窗视觉。"""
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


# ---------------------------------------------------------------- 1. aiSmell 记录位置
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

# ---------------------------------------------------------------- 2. Tip 组件（对齐宿主 tooltip）
sub(
    "    /** ---------------------------------------------------------------\n     * 每条助手消息底部的「导入到公众号排版」按钮。",
    """    /** 仿宿主的深色圆角 tooltip：约 120ms 延迟，固定定位，悬停即走即消。 */
    function Tip(props) {
      const [pos, setPos] = React.useState(null)
      const timer = React.useRef(0)
      const show = (event) => {
        const rect = event.currentTarget.getBoundingClientRect()
        window.clearTimeout(timer.current)
        timer.current = window.setTimeout(() => {
          setPos({ x: rect.left + rect.width / 2, y: rect.top })
        }, 120)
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

# ---------------------------------------------------------------- 3. 导入按钮：三选弹窗
start = s.index("    function AssistantImportAction(props) {")
end = s.index("    // ---------------------------------------------------------------- 注册")
new_action = '''    function AssistantImportAction(props) {
      const [dialog, setDialog] = React.useState(null)
      const [busy, setBusy] = React.useState(false)
      const chatSnap = typeof props.useChat === 'function' ? props.useChat((state) => state) : null
      const messageId = props && props.messageId ? String(props.messageId) : ''

      const extract = () => {
        const node = chatSnap && messageId ? findAssistantNode(chatSnap, messageId) : null
        return node ? blocksToMarkdown(node.blocks) : ''
      }

      const onClick = async () => {
        const zh = currentLang() === 'zh'
        const markdown = extract()
        if (!markdown.trim()) {
          if (typeof window.alert === 'function') window.alert(zh ? '这条消息里没有可导入的正文' : 'No importable text in this message')
          return
        }
        let existing = ''
        try {
          const response = await fetch(`${ROUTE}/state`)
          const body = await response.json()
          existing = body && body.ok && body.value?.doc?.markdown ? body.value.doc.markdown : ''
        } catch {
          existing = ''
        }
        if (!existing.trim()) {
          await writeDraft(markdown)
          openPanel()
          return
        }
        setDialog({ markdown, existing })
      }

      const writeDraft = async (markdown) => {
        let prefs = {}
        try {
          const response = await fetch(`${ROUTE}/state`)
          const body = await response.json()
          prefs = (body && body.ok && body.value?.prefs) || {}
        } catch {
          prefs = {}
        }
        try {
          await fetch(`${ROUTE}/state`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ version: 1, prefs, doc: { title: '', markdown, updatedAt: Date.now() } }),
          })
        } catch (error) {
          console.error('[dsh-wechat-typeset] 写入失败：', error)
        }
        bus.emit({ markdown })
      }

      const openPanel = () => {
        try {
          if (layoutApi && typeof layoutApi.selectPanel === 'function') layoutApi.selectPanel(PANEL_ID)
        } catch (error) {
          console.error('[dsh-wechat-typeset] 打开工作台失败：', error)
        }
      }

      const choose = async (action) => {
        const zh = currentLang() === 'zh'
        const current = dialog
        if (!current) return
        setBusy(true)
        try {
          if (action === 'replace') await writeDraft(current.markdown)
          else if (action === 'append') await writeDraft(`${current.existing.trimEnd()}\\n\\n${current.markdown}`)
          // cancel：不写内容，只切过去
          setDialog(null)
          openPanel()
        } finally {
          setBusy(false)
        }
      }

      const closeDialog = () => setDialog(null)

      const zh = currentLang() === 'zh'

      const dialogNode = dialog
        ? React.createElement(
            'div',
            {
              onClick: closeDialog,
              style: {
                position: 'fixed',
                inset: 0,
                zIndex: 9998,
                background: 'rgba(15,17,20,.32)',
                display: 'grid',
                placeItems: 'center',
              },
            },
            React.createElement(
              'div',
              {
                onClick: (event) => event.stopPropagation(),
                style: {
                  width: 372,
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
                { style: { display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 } },
                React.createElement('div', { style: { fontSize: 14, fontWeight: 650 } }, zh ? '导入到公众号排版' : 'Import into WeChat typesetting'),
                React.createElement('div', { style: { flex: 1 } }),
                React.createElement(
                  'button',
                  {
                    type: 'button',
                    onClick: closeDialog,
                    'aria-label': zh ? '关闭' : 'Close',
                    style: {
                      width: 22,
                      height: 22,
                      border: 0,
                      background: 'transparent',
                      color: 'var(--dsw-alias-label-secondary,#667085)',
                      cursor: 'pointer',
                      borderRadius: 6,
                      fontSize: 14,
                      lineHeight: 1,
                    },
                  },
                  '×',
                ),
              ),
              React.createElement(
                'div',
                { style: { color: 'var(--dsw-alias-label-secondary,#667085)', marginBottom: 14 } },
                zh
                  ? `工作台里已有 ${dialog.existing.length} 字，这条消息 ${dialog.markdown.length} 字。`
                  : `The workbench already has ${dialog.existing.length} characters; this message has ${dialog.markdown.length}.`,
              ),
              React.createElement(
                'div',
                { style: { display: 'flex', gap: 8, justifyContent: 'flex-end' } },
                React.createElement(
                  'button',
                  {
                    type: 'button',
                    disabled: busy,
                    onClick: () => choose('replace'),
                    style: {
                      height: 30,
                      padding: '0 12px',
                      borderRadius: 8,
                      border: 0,
                      background: 'var(--dsw-alias-brand-primary-new-color,var(--dsw-alias-brand-primary,#4d6bfe))',
                      color: '#fff',
                      fontSize: 12.5,
                      fontWeight: 600,
                      cursor: 'pointer',
                    },
                  },
                  zh ? '替换原文' : 'Replace',
                ),
                React.createElement(
                  'button',
                  {
                    type: 'button',
                    disabled: busy,
                    onClick: () => choose('append'),
                    style: {
                      height: 30,
                      padding: '0 12px',
                      borderRadius: 8,
                      border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))',
                      background: 'transparent',
                      color: 'inherit',
                      fontSize: 12.5,
                      cursor: 'pointer',
                    },
                  },
                  zh ? '追加文本' : 'Append',
                ),
                React.createElement(
                  'button',
                  {
                    type: 'button',
                    disabled: busy,
                    onClick: () => choose('cancel'),
                    style: {
                      height: 30,
                      padding: '0 12px',
                      borderRadius: 8,
                      border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))',
                      background: 'transparent',
                      color: 'inherit',
                      fontSize: 12.5,
                      cursor: 'pointer',
                    },
                  },
                  zh ? '取消' : 'Cancel',
                ),
              ),
              React.createElement(
                'div',
                { style: { marginTop: 10, fontSize: 11.5, color: 'var(--dsw-alias-label-caption,#98a2b3)' } },
                zh ? '「取消」不修改内容，只打开工作台；点右上 × 或空白处则留在对话里。' : 'Cancel keeps the draft and just opens the workbench; × or the backdrop stays here.',
              ),
            ),
          )
        : null

      return React.createElement(
        React.Fragment,
        null,
        React.createElement(
          Tip,
          { label: zh ? '导入到公众号排版' : 'Import into WeChat typesetting' },
          React.createElement(
            'button',
            {
              type: 'button',
              onClick,
              'aria-label': zh ? '导入到公众号排版' : 'Import into WeChat typesetting',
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
      )
    }

'''
s = s[:start] + new_action + s[end:]

# ---------------------------------------------------------------- 4. 底栏 AI 腔可点开 + 定位
sub(
    "      const [syncScroll, setSyncScroll] = useState(true)",
    "      const [syncScroll, setSyncScroll] = useState(true)\n      const [aiOpen, setAiOpen] = useState(false)",
    "ai-state",
)

sub(
    """                h(
                  'span',
                  { className: 'wt-badge', key: 'ai', title: aiIssues.map((i) => i.label).join(' · ') },
                  h('span', { className: aiIssues.length ? 'wt-dot wt-dot-warn' : 'wt-dot' }),
                  aiIssues.length ? t('aiCount', aiIssues.length) : t('aiClean'),
                ),""",
    """                aiIssues.length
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
                  : h(
                      'span',
                      { className: 'wt-badge', key: 'ai' },
                      h('span', { className: 'wt-dot' }),
                      t('aiClean'),
                    ),""",
    "ai-badge-button",
)

# AI 面板（放在 foot 之前）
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

# 字典
sub(
    "        elementsLib: '元素库',\n",
    "        elementsLib: '元素库',\n        locate: '定位',\n",
    "dict-locate-zh",
)
sub(
    "        elementsLib: 'Elements',\n",
    "        elementsLib: 'Elements',\n        locate: 'Locate',\n",
    "dict-locate-en",
)

# 样式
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
