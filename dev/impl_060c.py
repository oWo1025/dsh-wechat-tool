# -*- coding: utf-8 -*-
"""把导入按钮换成：三选弹窗（替换 / 追加 / 取消）+ 宿主风格 tooltip。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()

start = s.index("    function AssistantImportAction(props) {")
end = s.index("    // ---------------------------------------------------------------- 注册")

NEW = r'''    function AssistantImportAction(props) {
      const [dialog, setDialog] = React.useState(null)
      const [busy, setBusy] = React.useState(false)
      const chatSnap = typeof props.useChat === 'function' ? props.useChat((state) => state) : null
      const messageId = props && props.messageId ? String(props.messageId) : ''
      const zh = currentLang() === 'zh'

      const extract = () => {
        const node = chatSnap && messageId ? findAssistantNode(chatSnap, messageId) : null
        return node ? blocksToMarkdown(node.blocks) : ''
      }

      const readState = async () => {
        try {
          const response = await fetch(`${ROUTE}/state`)
          const body = await response.json()
          return body && body.ok ? body.value : null
        } catch {
          return null
        }
      }

      const writeDraft = async (markdown) => {
        const state = await readState()
        try {
          await fetch(`${ROUTE}/state`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({
              version: 1,
              prefs: (state && state.prefs) || {},
              doc: { title: '', markdown, updatedAt: Date.now() },
            }),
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

      const onClick = async () => {
        const markdown = extract()
        if (!markdown.trim()) {
          if (typeof window.alert === 'function') window.alert(zh ? '这条消息里没有可导入的正文' : 'No importable text in this message')
          return
        }
        const state = await readState()
        const existing = state && state.doc && typeof state.doc.markdown === 'string' ? state.doc.markdown : ''
        if (!existing.trim()) {
          await writeDraft(markdown)
          openPanel()
          return
        }
        setDialog({ markdown, existing })
      }

      const choose = async (action) => {
        const current = dialog
        if (!current) return
        setBusy(true)
        try {
          if (action === 'replace') await writeDraft(current.markdown)
          else if (action === 'append') await writeDraft(`${current.existing.trimEnd()}\n\n${current.markdown}`)
          setDialog(null)
          openPanel()
        } finally {
          setBusy(false)
        }
      }

      const btnBase = {
        height: 30,
        padding: '0 13px',
        borderRadius: 8,
        fontSize: 12.5,
        cursor: 'pointer',
        fontFamily: 'inherit',
      }
      const btnPrimary = {
        ...btnBase,
        border: 0,
        background: 'var(--dsw-alias-brand-primary-new-color,var(--dsw-alias-brand-primary,#4d6bfe))',
        color: '#fff',
        fontWeight: 600,
      }
      const btnGhost = {
        ...btnBase,
        border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))',
        background: 'transparent',
        color: 'inherit',
      }

      const dialogNode = dialog
        ? React.createElement(
            'div',
            {
              onClick: () => setDialog(null),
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
                role: 'dialog',
                'aria-modal': 'true',
                style: {
                  width: 380,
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
                React.createElement('div', { style: { fontSize: 14, fontWeight: 650 } }, zh ? '导入到公众号排版' : 'Import into WeChat typesetting'),
                React.createElement('div', { style: { flex: 1 } }),
                React.createElement(
                  'button',
                  {
                    type: 'button',
                    onClick: () => setDialog(null),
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
                { style: { color: 'var(--dsw-alias-label-secondary,#667085)', marginBottom: 14 } },
                zh
                  ? `工作台里已有 ${dialog.existing.length} 字，这条消息 ${dialog.markdown.length} 字。`
                  : `The workbench has ${dialog.existing.length} characters; this message has ${dialog.markdown.length}.`,
              ),
              React.createElement(
                'div',
                { style: { display: 'flex', gap: 8, justifyContent: 'flex-end' } },
                React.createElement('button', { type: 'button', disabled: busy, onClick: () => choose('replace'), style: btnPrimary }, zh ? '替换原文' : 'Replace'),
                React.createElement('button', { type: 'button', disabled: busy, onClick: () => choose('append'), style: btnGhost }, zh ? '追加文本' : 'Append'),
                React.createElement('button', { type: 'button', disabled: busy, onClick: () => choose('cancel'), style: btnGhost }, zh ? '取消' : 'Cancel'),
              ),
              React.createElement(
                'div',
                { style: { marginTop: 10, fontSize: 11.5, color: 'var(--dsw-alias-label-caption,#98a2b3)' } },
                zh
                  ? '「取消」不改内容，只打开工作台；点 × 或空白处则留在对话里。'
                  : 'Cancel keeps the draft and opens the workbench; × or the backdrop closes this dialog.',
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

s = s[:start] + NEW + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("action dialog written:", len(s), "chars")
