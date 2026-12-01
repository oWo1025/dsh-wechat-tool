# -*- coding: utf-8 -*-
"""0.15.0 阶段二：把剩余原生 confirm 换成自绘弹窗；合并导入按钮；AI 腔加标注。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()


def replace_between(start_marker, end_marker, new, label):
    global s
    a = s.index(start_marker)
    b = s.index(end_marker, a)
    s = s[:a] + new + s[b:]
    print("ok", label)


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: expected {count} got {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- askConfirm 基础
sub(
    "      const [clipConflict, setClipConflict] = useState(null)",
    "      const [clipConflict, setClipConflict] = useState(null)\n"
    "      // 统一的确认弹窗：resolve(true/false/'secondary')\n"
    "      const [ask, setAsk] = useState(null)\n"
    "      const askConfirm = (options) => new Promise((resolve) => setAsk({ options, resolve }))",
    "ask-state",
)

sub(
    """        h(ConfirmDialog, {
          open: !!clipConflict,""",
    """        ask
          ? h(ConfirmDialog, {
              ...ask.options,
              open: true,
              onPrimary: () => {
                const resolve = ask.resolve
                setAsk(null)
                resolve(true)
              },
              onSecondary: ask.options.secondary
                ? () => {
                    const resolve = ask.resolve
                    setAsk(null)
                    resolve('secondary')
                  }
                : undefined,
              onCancel: () => {
                const resolve = ask.resolve
                setAsk(null)
                resolve(false)
              },
              onClose: () => {
                const resolve = ask.resolve
                setAsk(null)
                resolve(false)
              },
            })
          : null,

        h(ConfirmDialog, {
          open: !!clipConflict,""",
    "ask-render",
)

# ---------------------------------------------------------------- 载入模板
replace_between(
    "        if (!empty && typeof window.confirm === 'function') {",
    "        commit(templateMarkdown(tpl))",
    """        if (!empty) {
          const proceed = await askConfirm({
            title: t('templateConfirmTitle'),
            message: t('templateConfirmBody'),
            primary: t('replaceDraft'),
            hint: t('templateConfirmHint'),
          })
          if (!proceed) return
        }
""",
    "template-confirm",
)
sub("      const applyTemplate = (id) => {", "      const applyTemplate = async (id) => {", "template-async")

# ---------------------------------------------------------------- 删除装饰
sub(
    """                                      onClick: () => {
                                        if (!window.confirm(t('removeConfirm'))) return
                                        removeCustomDeco(deco.id)
                                      },""",
    """                                      onClick: async () => {
                                        const proceed = await askConfirm({
                                          title: t('remove'),
                                          message: t('removeConfirm'),
                                          primary: t('remove'),
                                          danger: true,
                                        })
                                        if (proceed) removeCustomDeco(deco.id)
                                      },""",
    "deco-confirm",
)

# ---------------------------------------------------------------- 复制体积警告
replace_between(
    "        if (volume.ratio >= 0.8 && typeof window.confirm === 'function') {",
    "        const ok = await copyRichText(",
    """        if (volume.ratio >= 0.8) {
          const zh = currentLang() === 'zh'
          const fmt = vendor.checker.formatBytes
          const biggest = (volume.top && volume.top[0]) || null
          const detail = biggest
            ? zh
              ? `最大一块 ${fmt(biggest.bytes)}，位于正文 ${Math.round((biggest.at || 0) * 100)}% 处。`
              : `Largest block ${fmt(biggest.bytes)} at ${Math.round((biggest.at || 0) * 100)}% of the body.`
            : ''
          const proceed = await askConfirm({
            title: t('copyRiskTitle'),
            message: zh
              ? `当前约 ${fmt(volume.bytes)}，上限约 ${fmt(volume.limit)}，粘贴后很可能提示超过 10 兆保存失败。\\n${detail}`
              : `About ${fmt(volume.bytes)} of a ${fmt(volume.limit)} limit — pasting may fail.\\n${detail}`,
            primary: zh ? '仍然复制' : 'Copy anyway',
            danger: true,
          })
          if (!proceed) return
        }
""",
    "copy-confirm",
)

# ---------------------------------------------------------------- 读链接时的冲突
replace_between(
    "          if (markdown.trim() && typeof window.confirm === 'function') {",
    "          setLinkUrl('')",
    """          if (markdown.trim()) {
            const proceed = await askConfirm({
              title: t('styleLinkConflictTitle'),
              message: `${t('styleLinkConflictBody')}${markdown.length} → ${text.length}`,
              primary: t('replaceDraft'),
              secondary: t('appendText'),
            })
            if (proceed === true) setMarkdown(text)
            else if (proceed === 'secondary') setMarkdown(`${markdown.trimEnd()}\\n\\n${text}`)
            else return
          } else {
            setMarkdown(text)
          }
""",
    "link-confirm",
)

# ---------------------------------------------------------------- 导入按钮合并
sub(
    """              h('button', { type: 'button', className: 'wt-btn', onClick: () => mdInput.current?.click() }, t('importMd')),
              h('button', { type: 'button', className: 'wt-btn', onClick: () => htmlInput.current?.click() }, t('importHtml')),""",
    """              h(
                'button',
                { type: 'button', className: 'wt-btn', onClick: () => fileInput.current?.click(), title: t('importHint') },
                t('importFile'),
              ),""",
    "merge-buttons",
)

sub(
    """            h('input', { ref: mdInput, type: 'file', accept: '.md,.markdown,.txt,text/markdown,text/plain', className: 'wt-sr', onChange: (event) => readFile(event.target.files?.[0], 'md') }),
            h('input', { ref: htmlInput, type: 'file', accept: '.html,.htm,text/html', className: 'wt-sr', onChange: (event) => readFile(event.target.files?.[0], 'html') }),""",
    """            h('input', {
              ref: fileInput,
              type: 'file',
              accept: '.md,.markdown,.txt,.html,.htm,text/markdown,text/plain,text/html',
              className: 'wt-sr',
              onChange: (event) => readFile(event.target.files?.[0]),
            }),""",
    "merge-inputs",
)

sub(
    "      const mdInput = useRef(null)\n      const htmlInput = useRef(null)",
    "      const fileInput = useRef(null)",
    "merge-refs",
)

# readFile 按扩展名判断
replace_between(
    "      const readFile = (file, mode) => {",
    "      /** 从剪贴板读纯文本",
    """      const readFile = (file) => {
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          const text = String(reader.result || '')
          const isHtml = /\\.html?$/i.test(file.name || '')
          if (isHtml) {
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

""",
    "readfile",
)

# ---------------------------------------------------------------- AI 腔标注
sub(
    "              h('div', { className: 'wt-ai-pop-title' }, t('aiTitle')),",
    "              h('div', { className: 'wt-ai-pop-title' }, t('aiTitle')),\n"
    "              h('div', { className: 'wt-ai-note' }, t('aiNote')),",
    "ai-note",
)

# ---------------------------------------------------------------- 字典
sub(
    "        aiTitle: '去 AI 味',",
    "        aiTitle: '去 AI 味',\n"
    "        aiNote: '以下为确定性规则匹配结果，仅供参考，不必全部照改。',\n"
    "        importFile: '导入',\n"
    "        importHint: '支持 .md / .html / .txt，按扩展名自动识别',\n"
    "        replaceDraft: '替换原文',\n"
    "        appendText: '追加文本',\n"
    "        templateConfirmTitle: '替换当前文稿？',\n"
    "        templateConfirmBody: '载入整篇模板会用模板自带的示例正文替换你现在的文稿。',\n"
    "        templateConfirmHint: '想保留现在的文稿，先导出备份再换模板。',\n"
    "        copyRiskTitle: '体积可能超限',\n"
    "        styleLinkConflictTitle: '文稿已有内容',\n"
    "        styleLinkConflictBody: '读取到的文章字数与现有文稿对比：',",
    "dict-zh",
)
sub(
    "        aiTitle: 'AI smell',",
    "        aiTitle: 'Remove AI tone',\n"
    "        aiNote: 'Deterministic rule matches — for reference only, no need to fix every one.',\n"
    "        importFile: 'Import',\n"
    "        importHint: 'Supports .md / .html / .txt; format is detected by extension',\n"
    "        replaceDraft: 'Replace',\n"
    "        appendText: 'Append',\n"
    "        templateConfirmTitle: 'Replace the draft?',\n"
    "        templateConfirmBody: 'Loading a whole-article template replaces your draft with its sample text.',\n"
    "        templateConfirmHint: 'Export a backup first if you want to keep the current draft.',\n"
    "        copyRiskTitle: 'Size may exceed the limit',\n"
    "        styleLinkConflictTitle: 'The draft is not empty',\n"
    "        styleLinkConflictBody: 'Characters in the fetched article vs. the draft: ',",
    "dict-en",
)

# CSS：AI 说明行
sub(
    ".wt-ai-pop-title{font-size:12px;font-weight:650;color:var(--wt-ink);margin-bottom:6px}",
    ".wt-ai-pop-title{font-size:12px;font-weight:650;color:var(--wt-ink);margin-bottom:2px}\n"
    ".wt-ai-note{font-size:11px;color:var(--wt-caption);margin-bottom:6px}",
    "ai-note-css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stage2 ->", len(s), "chars")
