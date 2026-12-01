# -*- coding: utf-8 -*-
"""0.17.0 阶段B2：文稿管理浮层 + 导入时选择文稿。"""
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


# ---------------------------------------------------------------- 1. 动作按钮：写进指定文稿
a = s.index("      const readState = async () => {")
b = s.index("      const dialogNode = dialog", a)
NEW = '''      const readState = async () => {
        try {
          const response = await fetch(`${ROUTE}/state`)
          const body = await response.json()
          return body && body.ok ? body.value : null
        } catch {
          return null
        }
      }

      /** 把正文写进指定文稿：本地多文稿 + 宿主 state 双写，再通知面板。 */
      const writeIntoDraft = async (draftId, markdown) => {
        const data = loadDrafts()
        const items = data.items.slice()
        const index = items.findIndex((item) => item.id === draftId)
        const now = Date.now()
        if (index >= 0) items[index] = { ...items[index], markdown, updatedAt: now }
        else items.push({ id: draftId || newDraftId(), name: `${currentLang() === 'zh' ? '文稿' : 'Draft'} ${items.length + 1}`, markdown, updatedAt: now })
        const next = { activeId: index >= 0 ? draftId : items[items.length - 1].id, items }
        saveDrafts(next)
        const state = await readState()
        try {
          await fetch(`${ROUTE}/state`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: JSON.stringify({
              version: 1,
              prefs: (state && state.prefs) || {},
              doc: { title: '', markdown, updatedAt: now },
            }),
          })
        } catch (error) {
          console.error('[dsh-wechat-typeset] 写入失败：', error)
        }
        bus.emit({ markdown, draftId: next.activeId })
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
          setNotice(zh ? '这条消息里没有可导入的正文。' : 'No importable text in this message.')
          return
        }
        const data = loadDrafts()
        // 多篇文稿时先让用户选放哪一篇；只有一篇（或还没有）就直接导入
        if (data.items.length > 1) {
          setPicker({ markdown })
          return
        }
        const target = data.items[0]
        if (target && target.markdown.trim()) {
          setDialog({ markdown, existing: target.markdown, draftId: target.id })
          return
        }
        await writeIntoDraft(target ? target.id : newDraftId(), markdown)
        openPanel()
      }

      const choose = async (action) => {
        const current = dialog
        if (!current) return
        setBusy(true)
        try {
          if (action === 'replace') await writeIntoDraft(current.draftId, current.markdown)
          else if (action === 'append') await writeIntoDraft(current.draftId, `${current.existing.trimEnd()}\\n\\n${current.markdown}`)
          setDialog(null)
          openPanel()
        } finally {
          setBusy(false)
        }
      }

'''
s = s[:a] + NEW + s[b:]
print("ok action-rewrite")

# ---------------------------------------------------------------- 2. 选择器状态与渲染
sub(
    "      const [dialog, setDialog] = React.useState(null)\n      const [notice, setNotice] = React.useState('')",
    "      const [dialog, setDialog] = React.useState(null)\n      const [notice, setNotice] = React.useState('')\n      const [picker, setPicker] = React.useState(null)",
    "picker-state",
)

sub(
    """        React.createElement(ConfirmDialog, {
          open: !!notice,""",
    """        React.createElement(DraftPicker, {
          open: !!picker,
          drafts: picker ? loadDrafts() : null,
          chars: picker ? picker.markdown.length : 0,
          onPick: async (draftId) => {
            const data = loadDrafts()
            const item = data.items.find((entry) => entry.id === draftId)
            const markdown = picker ? picker.markdown : ''
            setPicker(null)
            if (item && item.markdown.trim()) {
              setDialog({ markdown, existing: item.markdown, draftId })
              return
            }
            await writeIntoDraft(draftId, markdown)
            openPanel()
          },
          onCreate: async () => {
            const markdown = picker ? picker.markdown : ''
            setPicker(null)
            await writeIntoDraft(newDraftId(), markdown)
            openPanel()
          },
          onClose: () => setPicker(null),
        }),
        React.createElement(ConfirmDialog, {
          open: !!notice,""",
    "picker-render",
)

# ---------------------------------------------------------------- 3. 文稿管理浮层
sub(
    "        paletteOpen\n          ? h(",
    """        pop === 'drafts'
          ? h(
              'div',
              { className: 'wt-drafts-pop' },
              h(
                'div',
                { className: 'wt-palette-head' },
                h('span', { className: 'wt-palette-title' }, t('draftManage')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: createDraft }, t('draftNew')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h('div', { className: 'wt-palette-hint' }, t('draftManageHint')),
              drafts.items.map((item) =>
                h(
                  'div',
                  { className: 'wt-draft-row', key: item.id },
                  editingDraft === item.id
                    ? h('input', {
                        className: 'wt-input',
                        autoFocus: true,
                        defaultValue: item.name,
                        onBlur: (event) => {
                          renameDraft(item.id, event.target.value)
                          setEditingDraft('')
                        },
                        onKeyDown: (event) => {
                          if (event.key === 'Enter') event.target.blur()
                          if (event.key === 'Escape') setEditingDraft('')
                        },
                      })
                    : h(
                        'button',
                        {
                          type: 'button',
                          className: drafts.activeId === item.id ? 'wt-draft-name is-on' : 'wt-draft-name',
                          onClick: () => switchDraft(item.id),
                          onDoubleClick: () => setEditingDraft(item.id),
                          title: t('draftRenameHint'),
                        },
                        item.name,
                        h('span', { className: 'wt-draft-meta' }, `${item.markdown.length} 字`),
                      ),
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-deco-del',
                      title: t('remove'),
                      onClick: async () => {
                        const proceed = await askConfirm({
                          title: t('remove'),
                          message: t('draftDeleteConfirm', item.name),
                          primary: t('remove'),
                          danger: true,
                        })
                        if (proceed) deleteDraft(item.id)
                      },
                    },
                    '×',
                  ),
                ),
              ),
            )
          : null,

        paletteOpen
          ? h(""",
    "drafts-pop",
)

# ---------------------------------------------------------------- 4. 字典
sub(
    "        locate: '定位',",
    "        locate: '定位',\n"
    "        draft: '文稿',\n"
    "        draftWord: '文稿',\n"
    "        draftNew: '新建文稿',\n"
    "        draftManage: '管理文稿',\n"
    "        draftManageHint: '双击名称改名；点名称切过去编辑；× 删除（删除后不可恢复）。',\n"
    "        draftRenameHint: '双击改名',\n"
    "        draftDeleteConfirm: (name) => `删除「${name}」？文稿内容会一起删掉，不可恢复。`,",
    "dict-zh",
)
sub(
    "        locate: 'Locate',",
    "        locate: 'Locate',\n"
    "        draft: 'Draft',\n"
    "        draftWord: 'Draft',\n"
    "        draftNew: 'New draft',\n"
    "        draftManage: 'Manage drafts',\n"
    "        draftManageHint: 'Double-click a name to rename; click to switch; × deletes it for good.',\n"
    "        draftRenameHint: 'Double-click to rename',\n"
    "        draftDeleteConfirm: (name) => `Delete “${name}”? Its content goes with it.`,",
    "dict-en",
)

# ---------------------------------------------------------------- 5. 样式
sub(
    ".wt-palette-pop{position:absolute;right:12px;top:48px;",
    ".wt-drafts-pop{position:absolute;right:12px;top:48px;z-index:8;width:min(380px,calc(100% - 24px));\n"
    "background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;\n"
    "box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}\n"
    ".wt-draft-row{display:flex;align-items:center;gap:8px;padding:2px 0}\n"
    ".wt-draft-row .wt-input{flex:1;min-width:0;height:26px}\n"
    ".wt-draft-name{flex:1;min-width:0;display:flex;align-items:center;gap:8px;height:28px;padding:0 8px;border-radius:7px;\n"
    "border:1px solid transparent;background:transparent;color:var(--wt-ink);font:inherit;font-size:12.5px;cursor:pointer;text-align:left}\n"
    ".wt-draft-name:hover{background:var(--wt-hover)}\n"
    ".wt-draft-name.is-on{background:color-mix(in srgb,var(--wt-accent) 12%,transparent);color:var(--wt-accent);font-weight:600}\n"
    ".wt-draft-meta{flex:none;font-size:11px;color:var(--wt-caption);font-weight:400}\n"
    ".wt-palette-pop{position:absolute;right:12px;top:48px;",
    "drafts-css",
)

# ---------------------------------------------------------------- 6. bus 载荷带 draftId：面板切稿
sub(
    "            if (payload && typeof payload.markdown === 'string') {\n              skipSaveUntil.current = Date.now() + 2000\n              setMarkdown(payload.markdown)\n              setOnboarded(true)\n            }",
    "            if (payload && typeof payload.markdown === 'string') {\n"
    "              skipSaveUntil.current = Date.now() + 2000\n"
    "              if (payload.draftId) {\n"
    "                const data = loadDrafts()\n"
    "                const items = data.items.map((item) =>\n"
    "                  item.id === payload.draftId ? { ...item, markdown: payload.markdown, updatedAt: Date.now() } : item,\n"
    "                )\n"
    "                const next = { activeId: payload.draftId, items }\n"
    "                setDrafts(next)\n"
    "                saveDrafts(next)\n"
    "              }\n"
    "              setMarkdown(payload.markdown)\n"
    "              setOnboarded(true)\n"
    "            }",
    "bus-draft",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stageB2 ->", len(s), "chars")
