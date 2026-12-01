# -*- coding: utf-8 -*-
"""0.17.0 阶段B：多文稿存储、切换、重命名、删除。"""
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


# ---------------------------------------------------------------- 1. 草稿仓库（模块级）
sub(
    "    /** 自定义配色：存 localStorage，最多 6 个颜色。 */",
    """    /** 多文稿：存 localStorage，结构 { activeId, items: [{id,name,markdown,updatedAt}] }。 */
    const DRAFTS_KEY = 'dsh-wechat-typeset.drafts.v1'

    function loadDrafts() {
      try {
        const raw = window.localStorage ? window.localStorage.getItem(DRAFTS_KEY) : null
        const data = raw ? JSON.parse(raw) : null
        if (data && Array.isArray(data.items)) {
          const items = data.items
            .filter((item) => item && typeof item.id === 'string')
            .slice(0, 40)
            .map((item) => ({
              id: item.id,
              name: String(item.name || '文稿').slice(0, 40),
              markdown: typeof item.markdown === 'string' ? item.markdown.slice(0, 400000) : '',
              updatedAt: typeof item.updatedAt === 'number' ? item.updatedAt : Date.now(),
            }))
          const activeId = items.some((item) => item.id === data.activeId) ? data.activeId : items[0] && items[0].id
          return { activeId: activeId || '', items }
        }
      } catch {
        /* 坏数据当空处理 */
      }
      return { activeId: '', items: [] }
    }

    function saveDrafts(data) {
      try {
        if (window.localStorage) window.localStorage.setItem(DRAFTS_KEY, JSON.stringify(data))
      } catch {
        /* 写不下不影响编辑 */
      }
    }

    function newDraftId() {
      return `d${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`
    }

    /** 自定义配色：存 localStorage，最多 6 个颜色。 */""",
    "draft-store",
)

# ---------------------------------------------------------------- 2. 文稿下拉与选择器组件
sub(
    "    /** 轻量下拉：避免原生 select 的系统控件观感。 */",
    """    /** 导入时选择目标文稿（只在有多篇时出现）。 */
    function DraftPicker(props) {
      if (!props || !props.open) return null
      const zh = currentLang() === 'zh'
      const items = props.drafts && props.drafts.items ? props.drafts.items : []
      return React.createElement(
        'div',
        { onClick: () => props.onClose && props.onClose(), style: { position: 'fixed', inset: 0, zIndex: 9998, background: 'rgba(15,17,20,.32)', display: 'grid', placeItems: 'center' } },
        React.createElement(
          'div',
          {
            onClick: (event) => event.stopPropagation(),
            role: 'dialog',
            'aria-modal': 'true',
            style: {
              width: 400,
              maxHeight: '70vh',
              display: 'flex',
              flexDirection: 'column',
              background: 'var(--dsw-alias-bg-layer-2,#fff)',
              color: 'var(--dsw-alias-label-primary,#1f2328)',
              border: '1px solid var(--dsw-alias-border-l1,rgba(0,0,0,.08))',
              borderRadius: 'var(--dsw-radius-lg,16px)',
              boxShadow: 'var(--dsw-elevation-panel,0 18px 48px -20px rgba(0,0,0,.35))',
              padding: '16px 18px 14px',
              font: '13px/1.6 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif',
            },
          },
          React.createElement('div', { style: { fontSize: 14, fontWeight: 650, marginBottom: 4 } }, zh ? '导入到哪篇文稿？' : 'Which draft?'),
          React.createElement(
            'div',
            { style: { color: 'var(--dsw-alias-label-secondary,#667085)', marginBottom: 12 } },
            zh ? `这条消息 ${props.chars || 0} 字，选一篇文稿放进去。` : `${props.chars || 0} characters — pick a draft.`,
          ),
          React.createElement(
            'div',
            { style: { overflow: 'auto', display: 'flex', flexDirection: 'column', gap: 6 } },
            items.map((item) =>
              React.createElement(
                'button',
                {
                  key: item.id,
                  type: 'button',
                  onClick: () => props.onPick && props.onPick(item.id),
                  style: {
                    display: 'flex',
                    alignItems: 'center',
                    gap: 8,
                    textAlign: 'left',
                    padding: '8px 10px',
                    borderRadius: 9,
                    border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))',
                    background: 'transparent',
                    color: 'inherit',
                    cursor: 'pointer',
                    font: 'inherit',
                    fontSize: 12.5,
                  },
                },
                React.createElement('span', { style: { flex: 1, minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' } }, item.name),
                React.createElement(
                  'span',
                  { style: { flex: 'none', color: 'var(--dsw-alias-label-caption,#98a2b3)', fontSize: 11 } },
                  `${item.markdown.length} 字`,
                ),
              ),
            ),
          ),
          React.createElement(
            'div',
            { style: { display: 'flex', gap: 8, justifyContent: 'flex-end', marginTop: 12 } },
            React.createElement(
              'button',
              {
                type: 'button',
                onClick: () => props.onCreate && props.onCreate(),
                style: { height: 30, padding: '0 13px', borderRadius: 8, border: 0, background: 'var(--dsw-alias-brand-primary-new-color,#4d6bfe)', color: '#fff', fontSize: 12.5, fontWeight: 600, cursor: 'pointer', fontFamily: 'inherit' },
              },
              zh ? '新建文稿并导入' : 'New draft',
            ),
            React.createElement(
              'button',
              {
                type: 'button',
                onClick: () => props.onClose && props.onClose(),
                style: { height: 30, padding: '0 13px', borderRadius: 8, border: '1px solid var(--dsw-alias-border-l2,rgba(0,0,0,.12))', background: 'transparent', color: 'inherit', fontSize: 12.5, cursor: 'pointer', fontFamily: 'inherit' },
              },
              zh ? '取消' : 'Cancel',
            ),
          ),
        ),
      )
    }

    /** 轻量下拉：避免原生 select 的系统控件观感。 */""",
    "draft-picker",
)

# ---------------------------------------------------------------- 3. 工作台状态
sub(
    "      const [customPalette, setCustomPalette] = useState(() => loadCustomPalette())",
    "      const [customPalette, setCustomPalette] = useState(() => loadCustomPalette())\n"
    "      const [drafts, setDrafts] = useState(() => loadDrafts())\n"
    "      const draftsRef = useRef(drafts)\n"
    "      draftsRef.current = drafts\n"
    "      const [editingDraft, setEditingDraft] = useState('')",
    "draft-state",
)

sub(
    "      const templates = useMemo(() => templateList(), [])",
    "      const activeDraft = drafts.items.find((item) => item.id === drafts.activeId) || drafts.items[0] || null\n"
    "      const templates = useMemo(() => templateList(), [])",
    "active-draft",
)

# ---------------------------------------------------------------- 4. 草稿操作
sub(
    "      /** 改第 index 个自定义颜色（十六进制由调用方保证合法）。 */",
    """      /** 把当前正文写回当前文稿，然后切换。 */
      const switchDraft = (id) => {
        const data = draftsRef.current
        if (id === data.activeId) return
        const items = data.items.map((item) => (item.id === data.activeId ? { ...item, markdown, updatedAt: Date.now() } : item))
        const target = items.find((item) => item.id === id)
        if (!target) return
        const next = { activeId: id, items }
        setDrafts(next)
        saveDrafts(next)
        setMarkdown(target.markdown)
        setOnboarded(true)
      }

      /** 新建一篇空文稿（默认「文稿 N」）。 */
      const createDraft = () => {
        const data = draftsRef.current
        const items = data.items.map((item) => (item.id === data.activeId ? { ...item, markdown, updatedAt: Date.now() } : item))
        const index = items.length + 1
        const draft = { id: newDraftId(), name: `${t('draftWord')} ${index}`, markdown: '', updatedAt: Date.now() }
        const next = { activeId: draft.id, items: [...items, draft] }
        setDrafts(next)
        saveDrafts(next)
        setMarkdown('')
        setOnboarded(true)
      }

      const renameDraft = (id, name) => {
        const clean = String(name || '').trim().slice(0, 40)
        if (!clean) return
        const next = { ...draftsRef.current, items: draftsRef.current.items.map((item) => (item.id === id ? { ...item, name: clean } : item)) }
        setDrafts(next)
        saveDrafts(next)
      }

      const deleteDraft = (id) => {
        const data = draftsRef.current
        const items = data.items.filter((item) => item.id !== id)
        const next = { activeId: items.some((item) => item.id === data.activeId) ? data.activeId : items[0] ? items[0].id : '', items }
        setDrafts(next)
        saveDrafts(next)
        if (next.activeId) {
          const target = items.find((item) => item.id === next.activeId)
          setMarkdown(target ? target.markdown : '')
        } else {
          setMarkdown('')
        }
      }

      /** 改第 index 个自定义颜色（十六进制由调用方保证合法）。 */""",
    "draft-actions",
)

# ---------------------------------------------------------------- 5. 首次进入时确保有一篇
sub(
    "            setOnboarded(prefs.onboarded === true || (!prefs.template && !!tpl))",
    """            setOnboarded(prefs.onboarded === true || (!prefs.template && !!tpl))
            // 第一次用：把当前正文（或模板示例）落成第 1 篇文稿
            const data = loadDrafts()
            if (!data.items.length) {
              const seed = typeof state.doc?.markdown === 'string' && state.doc.markdown.trim() ? state.doc.markdown : ''
              const draft = { id: newDraftId(), name: `${t('draftWord')} 1`, markdown: seed, updatedAt: Date.now() }
              const next = { activeId: draft.id, items: [draft] }
              saveDrafts(next)
              setDrafts(next)
            } else {
              setDrafts(data)
            }""",
    "draft-ensure",
)

# ---------------------------------------------------------------- 6. 保存时同步草稿
sub(
    """        saveStateSoon({
          version: 1,
          prefs: { template: look ? look.id : '', size, palette: paletteId, onboarded },
          doc: { title: '', markdown, updatedAt: Date.now() },
        })""",
    """        saveStateSoon({
          version: 1,
          prefs: { template: look ? look.id : '', size, palette: paletteId, onboarded },
          doc: { title: '', markdown, updatedAt: Date.now() },
        })
        const data = draftsRef.current
        if (data.activeId) {
          const items = data.items.map((item) => (item.id === data.activeId ? { ...item, markdown, updatedAt: Date.now() } : item))
          const next = { ...data, items }
          setDrafts(next)
          saveDrafts(next)
        }""",
    "draft-sync",
)

# ---------------------------------------------------------------- 7. 顶部：文稿下拉
sub(
    """          h(
            'label',
            { className: 'wt-field' },
            t('template'),""",
    """          h(
            'label',
            { className: 'wt-field' },
            t('draft'),
            h(Select, {
              value: drafts.activeId,
              onChange: (value) => switchDraft(value),
              options: drafts.items.map((item) => ({ value: item.id, label: item.name })),
            }),
            h(
              'button',
              { type: 'button', className: 'wt-btn wt-btn-icon', onClick: createDraft, title: t('draftNew') },
              '＋',
            ),
            h(
              'button',
              { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => togglePop('drafts'), title: t('draftManage') },
              '⋯',
            ),
          ),
          h(
            'label',
            { className: 'wt-field' },
            t('template'),""",
    "draft-select",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stageB1 ->", len(s), "chars")
