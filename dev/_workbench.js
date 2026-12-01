    function Workbench(props) {
      const t = translator(props)
      const [markdown, setMarkdown] = useState('')
      // 外观：取消独立主题，改为「模板即外观」。look=null 时用默认的莫兰迪。
      const [look, setLook] = useState(null)
      const [size, setSize] = useState(15)
      const [paletteId, setPaletteId] = useState('fresh')
      const [copied, setCopied] = useState('')
      const [loaded, setLoaded] = useState(false)
      const [saving, setSaving] = useState(false)
      const [onboarded, setOnboarded] = useState(true)
      const [helpOpen, setHelpOpen] = useState(false)
      const [menuOpen, setMenuOpen] = useState(false)
      const [railOpen, setRailOpen] = useState(true)
      const [openGroups, setOpenGroups] = useState({ 文本: true })
      const [showCopyTip, setShowCopyTip] = useState(false)
      const [customDecos, setCustomDecos] = useState(() => safeCustomList())
      const [decoMode, setDecoMode] = useState('block')
      const [notice, setNotice] = useState('')
      const taRef = useRef(null)
      const mdInput = useRef(null)
      const htmlInput = useRef(null)
      const bakInput = useRef(null)
      const svgInput = useRef(null)
      // 撤回栈：past/future 存的是「上一次的 markdown」
      const past = useRef([])
      const future = useRef([])
      const lastPushAt = useRef(0)

      const templates = useMemo(() => templateList(), [])
      const palettes = useMemo(() => paletteList(), [])
      const decorations = useMemo(() => decorationList(), [])

      /** 记录一步历史（600ms 内的连续输入合并成一步）。 */
      const commit = (next) => {
        if (next === markdown) return
        const now = Date.now()
        if (now - lastPushAt.current < 600 && past.current.length > 0) {
          past.current[past.current.length - 1] = markdown
        } else {
          past.current.push(markdown)
          if (past.current.length > 120) past.current.shift()
        }
        lastPushAt.current = now
        future.current = []
        setMarkdown(next)
      }

      const undo = () => {
        if (!past.current.length) return
        const previous = past.current.pop()
        future.current.push(markdown)
        lastPushAt.current = 0
        setMarkdown(previous)
      }

      const redo = () => {
        if (!future.current.length) return
        const next = future.current.pop()
        past.current.push(markdown)
        lastPushAt.current = 0
        setMarkdown(next)
      }

      const flash = (message) => {
        setNotice(message)
        setTimeout(() => setNotice(''), 2200)
      }

      // Esc：先关浮层，再关面板；Ctrl+Z / Ctrl+Shift+Z 撤回重做
      useEffect(() => {
        const onKey = (event) => {
          if (event.key === 'Escape') {
            if (helpOpen) setHelpOpen(false)
            else if (menuOpen) setMenuOpen(false)
            else closePanel()
            return
          }
          const mod = event.ctrlKey || event.metaKey
          if (!mod) return
          const key = String(event.key || '').toLowerCase()
          if (key === 'z') {
            event.preventDefault()
            if (event.shiftKey) redo()
            else undo()
          } else if (key === 'y') {
            event.preventDefault()
            redo()
          }
        }
        document.addEventListener('keydown', onKey)
        return () => document.removeEventListener('keydown', onKey)
      }, [helpOpen, menuOpen, markdown])

      useEffect(() => {
        let alive = true
        loadState().then((state) => {
          if (!alive) return
          if (state) {
            const prefs = state.prefs || {}
            if (typeof state.doc?.markdown === 'string' && state.doc.markdown !== '') setMarkdown(state.doc.markdown)
            if (typeof prefs.size === 'number' && prefs.size >= 12 && prefs.size <= 20) setSize(prefs.size)
            if (typeof prefs.palette === 'string' && prefs.palette) setPaletteId(prefs.palette)
            if (typeof prefs.template === 'string' && prefs.template) {
              const tpl = templateList().find((item) => item.id === prefs.template)
              if (tpl) setLook(tpl)
            }
            setOnboarded(prefs.onboarded === true)
          }
          setLoaded(true)
        })
        return () => {
          alive = false
        }
      }, [])

      useEffect(() => {
        if (!loaded) return
        setSaving(true)
        saveStateSoon({
          version: 1,
          prefs: { template: look ? look.id : '', size, palette: paletteId, onboarded },
          doc: { title: '', markdown, updatedAt: Date.now() },
        })
        const id = setTimeout(() => setSaving(false), 900)
        return () => clearTimeout(id)
      }, [markdown, look, size, paletteId, onboarded, loaded])

      const themeObj = useMemo(
        () => buildTheme({ themeId: 'morandi', size, paletteId, template: look }),
        [size, paletteId, look],
      )

      const rendered = useMemo(() => renderArticle(markdown, themeObj), [markdown, themeObj])
      const volume = useMemo(() => measureOf(rendered.html), [rendered.html])
      const aiIssues = useMemo(() => aiSmell(markdown), [markdown])
      const images = useMemo(() => countImages(markdown), [markdown])
      const chars = markdown.length
      const empty = markdown.trim() === ''

      /** 在光标处插入；inline 元素会把选中文字包起来。 */
      const insertSnippet = (item) => {
        const el = taRef.current
        const source = markdown
        const start = el ? el.selectionStart : source.length
        const end = el ? el.selectionEnd : source.length
        const selected = source.slice(start, end)
        const zh = currentLang() === 'zh'
        const placeholder = item.ph || (zh ? '文字' : 'text')
        let text = item.md
        if (item.inline || text.includes('{{sel}}')) text = text.replace('{{sel}}', selected || placeholder)
        const next = source.slice(0, start) + text + source.slice(end)
        commit(next)
        setOnboarded(true)
        requestAnimationFrame(() => {
          if (!el) return
          el.focus()
          const anchor = selected ? start + text.length : start + Math.max(0, text.indexOf(placeholder)) + placeholder.length
          const pos = Math.max(start, Math.min(next.length, anchor))
          el.setSelectionRange(pos, pos)
        })
      }

      const applyTemplate = (id) => {
        if (!id) {
          setLook(null)
          return
        }
        const tpl = templates.find((item) => item.id === id)
        if (!tpl) return
        if (!empty && typeof window.confirm === 'function') {
          const zh = currentLang() === 'zh'
          if (!window.confirm(zh ? '载入模板会替换当前文稿，继续？' : 'Loading a template replaces the draft. Continue?')) return
        }
        commit(templateMarkdown(tpl))
        setLook(tpl)
        if (typeof tpl.size === 'number' && tpl.size >= 12 && tpl.size <= 20) setSize(tpl.size)
        setOnboarded(true)
      }

      const onCopy = async () => {
        if (!rendered.html) return
        const ok = await copyRichText(rendered.html, markdown)
        setCopied(ok ? 'copied' : 'copyFailed')
        if (ok) {
          setShowCopyTip(true)
          setTimeout(() => setShowCopyTip(false), 9000)
        }
        setTimeout(() => setCopied(''), 2400)
      }

      const readFile = (file, mode) => {
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          const text = String(reader.result || '')
          if (mode === 'html') {
            try {
              commit(vendor.markdown.htmlToMarkdown(text))
            } catch {
              commit(text)
            }
          } else {
            commit(text)
          }
          setOnboarded(true)
        }
        reader.readAsText(file, 'utf-8')
      }

      /** 从剪贴板读纯文本 —— 把对话里复制的内容一步搬进来。 */
      const readClipboard = async () => {
        try {
          if (!navigator.clipboard?.readText) {
            flash(currentLang() === 'zh' ? '当前环境不支持读剪贴板' : 'Clipboard read unsupported')
            return
          }
          const text = await navigator.clipboard.readText()
          if (!text || !text.trim()) {
            flash(currentLang() === 'zh' ? '剪贴板是空的' : 'Clipboard is empty')
            return
          }
          commit(text)
          setOnboarded(true)
          flash(currentLang() === 'zh' ? `已读入 ${text.length} 字` : `Imported ${text.length} chars`)
        } catch (error) {
          console.error('[dsh-wechat-typeset] 读剪贴板失败：', error)
          flash(currentLang() === 'zh' ? '读剪贴板被拒绝' : 'Clipboard read denied')
        }
      }

      /** 上传自定义 SVG：交给 vendor 归一化（剥 script、套尺寸），存进 localStorage。 */
      const addCustomDeco = (file) => {
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          const raw = String(reader.result || '')
          try {
            const custom = vendor.decorations?.custom
            if (!custom || typeof custom.add !== 'function') throw new Error('no custom api')
            const name = String(file.name || 'custom.svg').replace(/\.svg$/i, '').slice(0, 24)
            const problem = typeof custom.validate === 'function' ? custom.validate(raw) : null
            if (problem) {
              flash(String(problem))
              return
            }
            const id = custom.add(name, raw, {})
            setCustomDecos(safeCustomList())
            insertSnippet({ md: decoMode === 'inline' ? `:deco[${id}]:` : `\n::: deco ${id}\n:::\n`, inline: decoMode === 'inline' })
            flash(currentLang() === 'zh' ? `已添加「${name}」` : `Added “${name}”`)
          } catch (error) {
            console.error('[dsh-wechat-typeset] 自定义 SVG 失败：', error)
            flash(currentLang() === 'zh' ? '这个 SVG 处理失败' : 'Could not process this SVG')
          }
        }
        reader.readAsText(file, 'utf-8')
      }

      const removeCustomDeco = (id) => {
        try {
          vendor.decorations?.custom?.remove?.(id)
          setCustomDecos(safeCustomList())
        } catch (error) {
          console.error('[dsh-wechat-typeset] 删除自定义装饰失败：', error)
        }
      }

      const exportBackup = () => {
        const payload = {
          app: 'dsh-wechat-typeset',
          version: 1,
          exportedAt: new Date().toISOString(),
          prefs: { template: look ? look.id : '', size, palette: paletteId, onboarded },
          doc: { markdown },
          customDecorations: safeCustomList(),
        }
        try {
          const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' })
          const url = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = url
          a.download = `wechat-typeset-${new Date().toISOString().slice(0, 10)}.json`
          document.body.appendChild(a)
          a.click()
          a.remove()
          setTimeout(() => URL.revokeObjectURL(url), 4000)
        } catch (error) {
          console.error('[dsh-wechat-typeset] 导出失败：', error)
        }
        setMenuOpen(false)
      }

      const importBackup = (file) => {
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          try {
            const data = JSON.parse(String(reader.result || '{}'))
            const prefs = data.prefs || {}
            if (typeof data.doc?.markdown === 'string') commit(data.doc.markdown)
            if (typeof prefs.size === 'number' && prefs.size >= 12 && prefs.size <= 20) setSize(prefs.size)
            if (typeof prefs.palette === 'string') setPaletteId(prefs.palette)
            if (typeof prefs.template === 'string' && prefs.template) {
              const tpl = templateList().find((item) => item.id === prefs.template)
              if (tpl) setLook(tpl)
            }
            if (Array.isArray(data.customDecorations)) {
              try {
                vendor.decorations.custom.save(data.customDecorations)
                setCustomDecos(safeCustomList())
              } catch {
                /* 备份里的自定义装饰坏掉不影响正文导入 */
              }
            }
            setOnboarded(true)
          } catch (error) {
            console.error('[dsh-wechat-typeset] 导入失败：', error)
            flash(currentLang() === 'zh' ? '备份文件无法解析' : 'Backup file is not valid JSON')
          }
        }
        reader.readAsText(file, 'utf-8')
      }

      /** 导出成品 HTML：交给 wechat-publisher 之类的技能直发草稿箱。 */
      const exportHtml = () => {
        if (!rendered.html) return
        try {
          const doc = `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>公众号排版</title></head><body>${rendered.html}</body></html>`
          const blob = new Blob([doc], { type: 'text/html;charset=utf-8' })
          const url = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = url
          a.download = `wechat-typeset-${new Date().toISOString().slice(0, 10)}.html`
          document.body.appendChild(a)
          a.click()
          a.remove()
          setTimeout(() => URL.revokeObjectURL(url), 4000)
        } catch (error) {
          console.error('[dsh-wechat-typeset] 导出 HTML 失败：', error)
        }
        setMenuOpen(false)
      }

      const riskDot = volume.ratio >= 0.8 ? 'wt-dot wt-dot-bad' : volume.ratio >= 0.6 ? 'wt-dot wt-dot-warn' : 'wt-dot'
      const issueCount = rendered.issues.length

      const onboarding = !onboarded && empty
        ? h(
            'div',
            { className: 'wt-onboard' },
            h('h3', null, t('onboardTitle')),
            h('p', null, t('onboardTip')),
            h(
              'div',
              { className: 'wt-steps' },
              [t('onboardStep1'), t('onboardStep2'), t('onboardStep3')].map((line, index) =>
                h(
                  'div',
                  { className: 'wt-step', key: `s${index}` },
                  h('span', { className: 'wt-step-n' }, String(index + 1)),
                  h('span', null, line),
                ),
              ),
            ),
            h(
              'div',
              { className: 'wt-onboard-actions' },
              h('button', { type: 'button', className: 'wt-btn wt-btn-primary', onClick: () => { commit(SAMPLE); setOnboarded(true) } }, t('onboardStart')),
              h('button', { type: 'button', className: 'wt-btn', onClick: () => setOnboarded(true) }, t('onboardBlank')),
              h('button', { type: 'button', className: 'wt-btn', style: { border: 'none' }, onClick: () => setOnboarded(true) }, t('onboardDismiss')),
            ),
            h('p', { style: { marginBottom: 8 } }, t('onboardPick')),
            h(
              'div',
              { className: 'wt-tpl-list' },
              templates.map((tpl) =>
                h(
                  'button',
                  { type: 'button', className: 'wt-tpl', key: tpl.id, onClick: () => applyTemplate(tpl.id) },
                  h('b', null, tpl.name),
                  h('span', null, tpl.desc || ''),
                ),
              ),
            ),
          )
        : null

      const railGroups = [
        ...ELEMENTS.map((group, gi) => ({
          key: `e${gi}`,
          title: group.group,
          items: group.items.map((item) => ({ label: item.name, item })),
        })),
        { key: 'snips', title: t('snippets'), items: SNIPPETS.map((item) => ({ label: item.name, item })) },
        {
          key: 'decos',
          title: t('decos'),
          items: decorations.map((deco) => ({ label: deco.name, item: { md: `\n::: deco ${deco.id}\n:::\n` } })),
        },
      ]

      return h(
        'div',
        { className: 'wt-root' },
        h('style', null, CSS),

        h(
          'div',
          { className: 'wt-head' },
          h(PanelIcon, { size: 18 }),
          h(
            'div',
            null,
            h('div', { className: 'wt-name' }, t('title')),
            h('div', { className: 'wt-sub' }, look ? `${t('template')} · ${look.name}` : t('subtitle')),
          ),
          h('div', { className: 'wt-spacer' }),
          h(
            'label',
            { className: 'wt-field' },
            t('template'),
            h(
              'select',
              { className: 'wt-select', value: look ? look.id : '', onChange: (event) => applyTemplate(event.target.value) },
              h('option', { value: '' }, t('templateDefault')),
              templates.map((tpl) => h('option', { key: tpl.id, value: tpl.id }, tpl.name)),
            ),
          ),
          h(
            'label',
            { className: 'wt-field' },
            t('size'),
            h(
              'select',
              { className: 'wt-select', value: String(size), onChange: (event) => setSize(Number(event.target.value)) },
              SIZES.map((value) => h('option', { key: value, value: String(value) }, `${value}px`)),
            ),
          ),
          h(
            'label',
            { className: 'wt-field' },
            t('palette'),
            h(
              'select',
              { className: 'wt-select', value: paletteId, onChange: (event) => setPaletteId(event.target.value) },
              palettes.map((item) => h('option', { key: item.id, value: item.id }, item.name)),
            ),
          ),
          h(
            'button',
            { type: 'button', className: 'wt-btn', onClick: undo, disabled: past.current.length === 0, title: t('undoHint') },
            '↶',
          ),
          h(
            'button',
            { type: 'button', className: 'wt-btn', onClick: redo, disabled: future.current.length === 0, title: t('redoHint') },
            '↷',
          ),
          h(
            'button',
            { type: 'button', className: 'wt-btn wt-btn-primary', onClick: onCopy, disabled: !rendered.html },
            copied === 'copied' ? t('copied') : copied === 'copyFailed' ? t('copyFailed') : t('copy'),
          ),
          h('button', { type: 'button', className: 'wt-btn', onClick: () => setMenuOpen((v) => !v) }, t('more')),
          h('button', { type: 'button', className: 'wt-btn', onClick: () => setHelpOpen((v) => !v), title: t('help') }, '?'),
          h('button', { type: 'button', className: 'wt-btn', onClick: () => closePanel(), title: t('closeHint') }, t('close')),
        ),

        menuOpen
          ? h(
              'div',
              { className: 'wt-menu' },
              h('button', { type: 'button', onClick: exportBackup }, t('export')),
              h('button', { type: 'button', onClick: () => { bakInput.current?.click(); setMenuOpen(false) } }, t('import')),
              h('button', { type: 'button', onClick: exportHtml, disabled: !rendered.html }, t('exportHtml')),
              h('button', { type: 'button', onClick: () => { commit(''); setLook(null); setMenuOpen(false) } }, t('reset')),
            )
          : null,

        helpOpen
          ? h(
              'div',
              { className: 'wt-help' },
              h('h4', null, t('helpTitle')),
              h('ol', null, (DICT[currentLang()].helpTips || []).map((tip, index) => h('li', { key: `tip${index}` }, tip))),
            )
          : null,

        h(
          'div',
          { className: 'wt-body' },
          railOpen
            ? h(
                'div',
                { className: 'wt-pane wt-pane-rail' },
                railGroups.map((group) => {
                  const open = openGroups[group.title] === true
                  return h(
                    'div',
                    { className: 'wt-group', key: group.key },
                    h(
                      'button',
                      {
                        type: 'button',
                        className: 'wt-group-head',
                        onClick: () => setOpenGroups((prev) => ({ ...prev, [group.title]: !open })),
                      },
                      h('span', { className: 'wt-caret' }, open ? '▾' : '▸'),
                      h('span', null, group.title),
                      h('span', { className: 'wt-spacer' }),
                      h('span', { style: { color: 'var(--wt-muted)', fontWeight: 400 } }, String(group.items.length)),
                    ),
                    open
                      ? h(
                          'div',
                          { className: 'wt-group-body' },
                          group.items.map((entry, index) =>
                            h(
                              'button',
                              {
                                type: 'button',
                                className: group.key === 'decos' ? 'wt-deco' : 'wt-chip',
                                key: `${group.key}-${index}`,
                                onClick: () => insertSnippet(entry.item),
                                title: entry.label,
                              },
                              entry.label,
                            ),
                          ),
                        )
                      : null,
                  )
                }),
                // 自定义装饰：上传 SVG → 自动归一化 → 按模式插入
                h(
                  'div',
                  { className: 'wt-group' },
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-group-head',
                      onClick: () => setOpenGroups((prev) => ({ ...prev, [t('customDecos')]: !prev[t('customDecos')] })),
                    },
                    h('span', { className: 'wt-caret' }, openGroups[t('customDecos')] ? '▾' : '▸'),
                    h('span', null, t('customDecos')),
                    h('span', { className: 'wt-spacer' }),
                    h('span', { style: { color: 'var(--wt-muted)', fontWeight: 400 } }, String(customDecos.length)),
                  ),
                  openGroups[t('customDecos')]
                    ? h(
                        'div',
                        { className: 'wt-group-body', style: { flexDirection: 'column', alignItems: 'stretch' } },
                        h(
                          'div',
                          { style: { display: 'flex', gap: 6, alignItems: 'center' } },
                          h('button', { type: 'button', className: 'wt-btn', onClick: () => svgInput.current?.click() }, t('uploadSvg')),
                          h(
                            'select',
                            { className: 'wt-select', value: decoMode, onChange: (event) => setDecoMode(event.target.value) },
                            h('option', { value: 'block' }, t('decoBlock')),
                            h('option', { value: 'inline' }, t('decoInline')),
                          ),
                        ),
                        h('div', { style: { fontSize: 11, color: 'var(--wt-muted)', lineHeight: 1.6 } }, t('uploadSvgHint')),
                        customDecos.length
                          ? h(
                              'div',
                              { style: { display: 'flex', flexWrap: 'wrap', gap: 5 } },
                              customDecos.map((deco) =>
                                h(
                                  'span',
                                  { key: deco.id, className: 'wt-custom-deco' },
                                  h(
                                    'button',
                                    {
                                      type: 'button',
                                      className: 'wt-deco',
                                      title: deco.name,
                                      onClick: () => insertSnippet({ md: decoMode === 'inline' ? `:deco[${deco.id}]:` : `\n::: deco ${deco.id}\n:::\n` }),
                                    },
                                    deco.name,
                                  ),
                                  h(
                                    'button',
                                    { type: 'button', className: 'wt-deco-del', title: t('remove'), onClick: () => removeCustomDeco(deco.id) },
                                    '×',
                                  ),
                                ),
                              ),
                            )
                          : null,
                      )
                    : null,
                ),
              )
            : null,
          h(
            'div',
            { className: 'wt-pane wt-pane-editor' },
            h(
              'div',
              { className: 'wt-pane-head' },
              h('span', null, t('editor')),
              h('div', { className: 'wt-spacer' }),
              h('button', { type: 'button', className: 'wt-btn', onClick: () => setRailOpen((v) => !v) }, railOpen ? t('railHide') : t('rail')),
              h('button', { type: 'button', className: 'wt-btn', onClick: readClipboard, title: t('pasteHint') }, t('pasteClipboard')),
              h('button', { type: 'button', className: 'wt-btn', onClick: () => mdInput.current?.click() }, t('importMd')),
              h('button', { type: 'button', className: 'wt-btn', onClick: () => htmlInput.current?.click() }, t('importHtml')),
              h('button', { type: 'button', className: 'wt-btn', onClick: () => { commit(SAMPLE); setOnboarded(true) } }, t('sample')),
            ),
            h('input', { ref: mdInput, type: 'file', accept: '.md,.markdown,.txt,text/markdown,text/plain', className: 'wt-sr', onChange: (event) => readFile(event.target.files?.[0], 'md') }),
            h('input', { ref: htmlInput, type: 'file', accept: '.html,.htm,text/html', className: 'wt-sr', onChange: (event) => readFile(event.target.files?.[0], 'html') }),
            h('input', { ref: bakInput, type: 'file', accept: '.json,application/json', className: 'wt-sr', onChange: (event) => importBackup(event.target.files?.[0]) }),
            h('input', { ref: svgInput, type: 'file', accept: '.svg,image/svg+xml', className: 'wt-sr', onChange: (event) => addCustomDeco(event.target.files?.[0]) }),
            onboarding,
            h('textarea', {
              ref: taRef,
              className: 'wt-editor',
              style: onboarding ? { display: 'none' } : undefined,
              value: markdown,
              placeholder: t('placeholder'),
              spellCheck: false,
              onChange: (event) => {
                commit(event.target.value)
                setOnboarded(true)
              },
            }),
          ),
          h(
            'div',
            { className: 'wt-pane wt-pane-preview' },
            h('div', { className: 'wt-pane-head' }, h('span', null, t('preview'))),
            h(
              'div',
              { className: 'wt-preview-scroll' },
              rendered.error
                ? h('div', { className: 'wt-empty' }, rendered.error)
                : rendered.html
                  ? h('div', { className: 'wt-paper', dangerouslySetInnerHTML: { __html: rendered.html } })
                  : h('div', { className: 'wt-empty' }, t('empty')),
            ),
          ),
        ),

        h(
          'div',
          { className: 'wt-foot' },
          notice
            ? h('span', { className: 'wt-copy-tip' }, notice)
            : showCopyTip
              ? h('span', { className: 'wt-copy-tip' }, t('copyTip'))
              : [
                  h('span', { className: 'wt-badge', key: 'chars' }, `${chars} ${t('chars')}`),
                  h(
                    'span',
                    { className: 'wt-badge', key: 'bytes' },
                    h('span', { className: riskDot }),
                    `${t('bytes')} ${vendor.checker.formatBytes(volume.bytes)} / ${Math.round(volume.ratio * 100)}%`,
                  ),
                  h(
                    'span',
                    { className: 'wt-badge', key: 'issues' },
                    h('span', { className: issueCount ? 'wt-dot wt-dot-warn' : 'wt-dot' }),
                    issueCount ? t('issueCount', issueCount) : t('noIssues'),
                  ),
                  h(
                    'span',
                    { className: 'wt-badge', key: 'ai', title: aiIssues.map((i) => i.label).join(' · ') },
                    h('span', { className: aiIssues.length ? 'wt-dot wt-dot-warn' : 'wt-dot' }),
                    aiIssues.length ? t('aiCount', aiIssues.length) : t('aiClean'),
                  ),
                  images ? h('span', { className: 'wt-badge', key: 'img' }, h('span', { className: 'wt-dot wt-dot-warn' }), t('imgHint', images)) : null,
                  h('div', { className: 'wt-spacer', key: 'sp' }),
                  issueCount
                    ? h(
                        'div',
                        { className: 'wt-issues', key: 'list' },
                        rendered.issues.slice(0, 2).map((issue, index) =>
                          h('span', { className: 'wt-issue', key: `i${index}`, title: issue?.msg || '' }, issue?.msg || String(issue)),
                        ),
                      )
                    : aiIssues.length
                      ? h(
                          'div',
                          { className: 'wt-issues', key: 'ai-list' },
                          aiIssues.slice(0, 2).map((issue, index) =>
                            h('span', { className: 'wt-issue', key: `a${index}`, title: issue.hint }, `${issue.label} · ${issue.hint}`),
                          ),
                        )
                      : null,
                  h('span', { className: 'wt-badge', key: 'save' }, saving ? t('saving') : t('saved')),
                ],
        ),
      )
    }

    /** localStorage 里的自定义装饰（坏数据不影响界面）。 */
    function safeCustomList() {
      try {
        const list = vendor.decorations?.custom?.list?.()
        return Array.isArray(list) ? list : []
      } catch {
        return []
      }
    }
