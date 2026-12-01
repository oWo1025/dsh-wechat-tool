# -*- coding: utf-8 -*-
"""0.15.0 阶段一：通用弹窗 + 动作按钮 + 剪贴板 + 空正文提示。"""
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


# ---------------------------------------------------------------- 通用弹窗
start = s.index("    /**\n     * 共用的三选弹窗")
end = s.index("    /** 轻量下拉：避免原生 select 的系统控件观感。 */")
GENERIC = '''    /**
     * 通用弹窗：主操作 / 次操作（可选）/ 取消 / 右上角 ×。
     * 所有需要用户确认的地方都走它，避免系统原生 confirm 的复古观感。
     */
    function ConfirmDialog(props) {
      if (!props || !props.open) return null
      const zh = currentLang() === 'zh'
      const btnBase = { height: 30, padding: '0 13px', borderRadius: 8, fontSize: 12.5, cursor: 'pointer', fontFamily: 'inherit' }
      const primary = {
        ...btnBase,
        border: 0,
        background: props.danger
          ? 'var(--dsw-alias-state-error,#f04438)'
          : 'var(--dsw-alias-brand-primary-new-color,#4d6bfe)',
        color: '#fff',
        fontWeight: 600,
      }
      const ghost = { ...btnBase, border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))', background: 'transparent', color: 'inherit' }
      const close = () => (props.onClose ? props.onClose() : null)

      return React.createElement(
        'div',
        { onClick: close, style: { position: 'fixed', inset: 0, zIndex: 9998, background: 'rgba(15,17,20,.32)', display: 'grid', placeItems: 'center' } },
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

'''
s = s[:start] + GENERIC + s[end:]
print("ok generic-dialog")

# ---------------------------------------------------------------- 动作按钮的导入弹窗
start = s.index("      const dialogNode = dialog")
end = s.index("      return React.createElement(\n        React.Fragment,")
s = s[:start] + '''      const dialogNode = dialog
        ? React.createElement(ConfirmDialog, {
            open: true,
            title: zh ? '导入到公众号排版' : 'Import into WeChat typesetting',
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

''' + s[end:]
print("ok action-dialog")

# ---------------------------------------------------------------- 空正文 → 自绘通知
sub(
    "      const [dialog, setDialog] = React.useState(null)\n      const [busy, setBusy] = React.useState(false)",
    "      const [dialog, setDialog] = React.useState(null)\n      const [notice, setNotice] = React.useState('')\n      const [busy, setBusy] = React.useState(false)",
    "notice-state",
)

sub(
    "          if (typeof window.alert === 'function') window.alert(zh ? '这条消息里没有可导入的正文' : 'No importable text in this message')",
    "          setNotice(zh ? '这条消息里没有可导入的正文。' : 'No importable text in this message.')",
    "notice-set",
)

sub(
    """        dialogNode,
      )""",
    """        dialogNode,
        React.createElement(ConfirmDialog, {
          open: !!notice,
          title: zh ? '提示' : 'Notice',
          message: notice,
          primary: zh ? '知道了' : 'OK',
          cancel: false,
          onPrimary: () => setNotice(''),
          onClose: () => setNotice(''),
        }),
      )""",
    "notice-render",
)

# ---------------------------------------------------------------- 剪贴板弹窗
sub(
    """        h(DraftConflictDialog, {
          open: !!clipConflict,
          title: t('clipTitle'),
          existingChars: markdown.length,
          incomingChars: clipConflict ? clipConflict.length : 0,
          hint: t('clipHint'),
          onReplace: () => {
            commit(clipConflict || '')
            setOnboarded(true)
            setClipConflict(null)
            flash(t('clipDone'))
          },
          onAppend: () => {
            commit(`${markdown.trimEnd()}\\n\\n${clipConflict || ''}`)
            setOnboarded(true)
            setClipConflict(null)
            flash(t('clipDone'))
          },
          onCancel: () => setClipConflict(null),
          onClose: () => setClipConflict(null),
        }),""",
    """        h(ConfirmDialog, {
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
            commit(`${markdown.trimEnd()}\\n\\n${clipConflict || ''}`)
            setOnboarded(true)
            setClipConflict(null)
            flash(t('clipDone'))
          },
          onCancel: () => setClipConflict(null),
          onClose: () => setClipConflict(null),
        }),""",
    "clipboard-dialog",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stage1 ->", len(s), "chars")
