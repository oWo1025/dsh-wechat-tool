# -*- coding: utf-8 -*-
"""0.11.0：统一三选弹窗、剪贴板复用、档案改名、文风面板按钮对齐。"""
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


# ---------------------------------------------------------------- 1. 共享的三选弹窗
DIALOG = '''    /**
     * 共用的三选弹窗：替换原文 / 追加文本 / 取消，右上角 ×。
     * 消息按钮的导入、剪贴板导入都走同一个组件，样式与行为保持一致。
     */
    function DraftConflictDialog(props) {
      if (!props || !props.open) return null
      const zh = currentLang() === 'zh'
      const btnBase = { height: 30, padding: '0 13px', borderRadius: 8, fontSize: 12.5, cursor: 'pointer', fontFamily: 'inherit' }
      const primary = {
        ...btnBase,
        border: 0,
        background: 'var(--dsw-alias-brand-primary-new-color,var(--dsw-alias-brand-primary,#4d6bfe))',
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
            React.createElement('div', { style: { fontSize: 14, fontWeight: 650 } }, props.title || (zh ? '导入到公众号排版' : 'Import into WeChat typesetting')),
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
            { style: { color: 'var(--dsw-alias-label-secondary,#667085)', marginBottom: 14 } },
            zh
              ? `工作台里已有 ${props.existingChars} 字，这次导入 ${props.incomingChars} 字。`
              : `The workbench has ${props.existingChars} characters; this import has ${props.incomingChars}.`,
          ),
          React.createElement(
            'div',
            { style: { display: 'flex', gap: 8, justifyContent: 'flex-end' } },
            React.createElement('button', { type: 'button', onClick: () => props.onReplace && props.onReplace(), style: primary }, zh ? '替换原文' : 'Replace'),
            React.createElement('button', { type: 'button', onClick: () => props.onAppend && props.onAppend(), style: ghost }, zh ? '追加文本' : 'Append'),
            React.createElement('button', { type: 'button', onClick: () => props.onCancel && props.onCancel(), style: ghost }, zh ? '取消' : 'Cancel'),
          ),
          React.createElement(
            'div',
            { style: { marginTop: 10, fontSize: 11.5, color: 'var(--dsw-alias-label-caption,#98a2b3)' } },
            props.hint || (zh ? '「取消」不改内容只打开工作台；点 × 或空白处则不导入。' : 'Cancel keeps the draft; × or the backdrop cancels.'),
          ),
        ),
      )
    }

'''

sub(
    "    /** 仿宿主的深色圆角 tooltip：约 120ms 延迟，固定定位，移开即消。 */",
    DIALOG + "    /** 仿宿主的深色圆角 tooltip：约 120ms 延迟，固定定位，移开即消。 */",
    "dialog-component",
)

# ---------------------------------------------------------------- 2. 消息按钮复用该组件
start = s.index("      const dialogNode = dialog")
end = s.index("      return React.createElement(\n        React.Fragment,")
s = s[:start] + """      const dialogNode = dialog
        ? React.createElement(DraftConflictDialog, {
            open: true,
            title: zh ? '导入到公众号排版' : 'Import into WeChat typesetting',
            existingChars: dialog.existing.length,
            incomingChars: dialog.markdown.length,
            onReplace: () => choose('replace'),
            onAppend: () => choose('append'),
            onCancel: () => choose('cancel'),
            onClose: () => setDialog(null),
          })
        : null

""" + s[end:]
print("ok action-uses-dialog")

# ---------------------------------------------------------------- 3. 剪贴板走同一个弹窗
sub(
    """      const [profileView, setProfileView] = useState(null)""",
    """      const [profileView, setProfileView] = useState(null)
      const [clipConflict, setClipConflict] = useState(null)
      const [editingStyle, setEditingStyle] = useState('')""",
    "states",
)

sub(
    """          const text = await navigator.clipboard.readText()
          if (text && text.trim() && markdown.trim() && typeof window.confirm === 'function') {
            const zh = currentLang() === 'zh'
            const replace = window.confirm(
              zh
                ? `文稿已有 ${markdown.length} 字。\\n\\n确定 = 用剪贴板内容替换\\n取消 = 追加到末尾`
                : `Replace the draft with the clipboard content? Cancel appends it.`,
            )
            commit(replace ? text : `${markdown.trimEnd()}\\n\\n${text}`)
            setOnboarded(true)
            flash(currentLang() === 'zh' ? `已读入 ${text.length} 字` : `Imported ${text.length} chars`)
            return
          }""",
    """          const text = await navigator.clipboard.readText()
          if (text && text.trim() && markdown.trim()) {
            // 和「导入到公众号排版」用同一个弹窗，行为一致
            setClipConflict(text)
            return
          }""",
    "clipboard-dialog",
)

# 弹窗挂在根节点（在 profileView 之前）
sub(
    """        profileView
          ? h(""",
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
        }),

        profileView
          ? h(""",
    "clipboard-render",
)

# ---------------------------------------------------------------- 4. 档案双击改名
sub(
    """                        h('b', null, profile.name),""",
    """                        editingStyle === profile.id
                          ? h('input', {
                              className: 'wt-input wt-style-rename',
                              autoFocus: true,
                              defaultValue: profile.name,
                              onBlur: (event) => {
                                const next = String(event.target.value || '').trim()
                                if (next && next !== profile.name) {
                                  const list = styles.map((item) => (item.id === profile.id ? { ...item, name: next } : item))
                                  setStyles(list)
                                  saveStyles(list)
                                }
                                setEditingStyle('')
                              },
                              onKeyDown: (event) => {
                                if (event.key === 'Enter') event.target.blur()
                                if (event.key === 'Escape') setEditingStyle('')
                              },
                            })
                          : h(
                              'b',
                              {
                                title: t('styleRenameHint'),
                                onDoubleClick: () => setEditingStyle(profile.id),
                              },
                              profile.name,
                            ),""",
    "rename",
)

# ---------------------------------------------------------------- 5. 文风面板按钮排成一行
sub(
    """              h(
                'div',
                { className: 'wt-style-head' },
                h('span', { className: 'wt-style-title' }, t('styleTitle')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => styleInput.current?.click() }, t('styleLearn')),
              ),
              h(
                'div',
                { className: 'wt-style-actions' },
                h('button', { type: 'button', className: 'wt-btn', onClick: learnFromDraft }, t('styleFromDraft')),
              ),
              h(
                'div',
                { className: 'wt-style-link' },
                h('input', {
                  className: 'wt-input',
                  value: linkUrl,
                  placeholder: t('styleLinkHint'),
                  onChange: (event) => setLinkUrl(event.target.value),
                  onKeyDown: (event) => {
                    if (event.key === 'Enter') fetchFromLink()
                  },
                }),
                h('button', { type: 'button', className: 'wt-btn', onClick: fetchFromLink }, t('styleLinkRead')),
              ),""",
    """              h(
                'div',
                { className: 'wt-style-head' },
                h('span', { className: 'wt-style-title' }, t('styleTitle')),
              ),
              h(
                'div',
                { className: 'wt-style-actions' },
                h('button', { type: 'button', className: 'wt-btn wt-btn-eq', onClick: () => styleInput.current?.click() }, t('styleLearn')),
                h('button', { type: 'button', className: 'wt-btn wt-btn-eq', onClick: learnFromDraft }, t('styleFromDraft')),
                h('button', { type: 'button', className: 'wt-btn wt-btn-eq', onClick: fetchFromLink }, t('styleLinkRead')),
              ),
              h(
                'div',
                { className: 'wt-style-link' },
                h('input', {
                  className: 'wt-input',
                  value: linkUrl,
                  placeholder: t('styleLinkHint'),
                  onChange: (event) => setLinkUrl(event.target.value),
                  onKeyDown: (event) => {
                    if (event.key === 'Enter') fetchFromLink()
                  },
                }),
              ),""",
    "toolbar",
)

# ---------------------------------------------------------------- 6. 字典
sub(
    "        styleCopied: '档案已复制',",
    "        styleCopied: '档案已复制',\n"
    "        styleRenameHint: '双击改名',\n"
    "        clipTitle: '从剪贴板导入',\n"
    "        clipHint: '「取消」不改内容；点 × 或空白处则不导入。',\n"
    "        clipDone: '已从剪贴板导入',",
    "dict-zh",
)
sub(
    "        styleCopied: 'Profile copied',",
    "        styleCopied: 'Profile copied',\n"
    "        styleRenameHint: 'Double-click to rename',\n"
    "        clipTitle: 'Import from clipboard',\n"
    "        clipHint: 'Cancel keeps the draft; × or the backdrop cancels the import.',\n"
    "        clipDone: 'Imported from clipboard',",
    "dict-en",
)

# ---------------------------------------------------------------- 7. 样式：按钮等宽
sub(
    ".wt-style-actions{display:flex;gap:8px;margin-bottom:8px}",
    ".wt-style-actions{display:flex;gap:8px;margin-bottom:8px}\n"
    ".wt-btn-eq{flex:1;justify-content:center;text-align:center}\n"
    ".wt-style-rename{height:24px;font-size:12.5px;padding:0 6px;max-width:180px}",
    "css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
