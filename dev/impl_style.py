# -*- coding: utf-8 -*-
"""接入文风指纹：分析内核注入 + 面板 UI（学习样本 / 生成改写 prompt）。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SHELL = r"E:\dsh\wechat-typeset\src\shell.js"
BUILD = r"E:\dsh\wechat-typeset\dev\build.py"

s = open(SHELL, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: expected 1 got {n}"
    s = s.replace(old, new)
    print("ok", label)


# 1) 注入标记
sub(
    "    const NS = 'dsh-wechat-typeset'",
    "    /* @@STYLE@@ */\n\n    const NS = 'dsh-wechat-typeset'",
    "marker",
)

# 2) 文风档案存取
sub(
    "    /** 消息按钮与工作台之间的内存事件总线（同页模块，不依赖宿主）。 */",
    """    /** 文风档案：存在 localStorage（和 vendor 的自定义装饰同一处），可随备份导出。 */
    const STYLE_KEY = 'dsh-wechat-typeset.styles.v1'

    function loadStyles() {
      try {
        const raw = window.localStorage ? window.localStorage.getItem(STYLE_KEY) : null
        const list = raw ? JSON.parse(raw) : []
        return Array.isArray(list) ? list : []
      } catch {
        return []
      }
    }

    function saveStyles(list) {
      try {
        if (window.localStorage) window.localStorage.setItem(STYLE_KEY, JSON.stringify(list.slice(0, 20)))
      } catch {
        /* 存不下就算了，不阻断 */
      }
    }

    /** 消息按钮与工作台之间的内存事件总线（同页模块，不依赖宿主）。 */""",
    "style-store",
)

# 3) 工作台状态
sub(
    "      const [aiOpen, setAiOpen] = useState(false)",
    "      const [aiOpen, setAiOpen] = useState(false)\n"
    "      const [styleOpen, setStyleOpen] = useState(false)\n"
    "      const [styles, setStyles] = useState(() => loadStyles())\n"
    "      const styleInput = useRef(null)",
    "style-state",
)

# 4) 学习与生成逻辑（放在 onCopy 之前）
sub(
    "      const onCopy = async () => {",
    """      /** 学一篇（或多篇）样本：合并分析，存成一份档案。 */
      const learnStyle = (files) => {
        const list = Array.from(files || [])
        if (!list.length) return
        let pending = list.length
        const texts = []
        list.forEach((file, index) => {
          const reader = new FileReader()
          reader.onload = () => {
            texts[index] = String(reader.result || '')
            pending -= 1
            if (pending > 0) return
            const joined = texts.filter(Boolean).join('\\n\\n')
            if (!joined.trim()) return
            const name = list[0].name.replace(/\\.(md|markdown|txt|html?)$/i, '').slice(0, 24) || '档案'
            const profile = {
              id: 's' + Date.now().toString(36),
              name,
              createdAt: Date.now(),
              samples: list.length,
              stats: analyzeStyle(joined),
            }
            const next = [profile, ...styles].slice(0, 12)
            setStyles(next)
            saveStyles(next)
            flash(currentLang() === 'zh' ? `已学习「${name}」` : `Learned “${name}”`)
          }
          reader.readAsText(file, 'utf-8')
        })
      }

      /** 用某份档案生成改写 prompt，复制到剪贴板（面板拿不到 composer，复制最稳）。 */
      const useStyle = async (profile) => {
        const prompt = buildStylePrompt(profile, markdown)
        try {
          if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(prompt)
          flash(currentLang() === 'zh' ? '改写指令已复制，粘到对话里让 Agent 改' : 'Prompt copied — paste it into the chat')
        } catch {
          flash(currentLang() === 'zh' ? '复制失败，请手动选中文稿' : 'Copy failed')
        }
      }

      const removeStyle = (id) => {
        const next = styles.filter((item) => item.id !== id)
        setStyles(next)
        saveStyles(next)
      }

      const onCopy = async () => {""",
    "style-logic",
)

# 5) 顶部「文风」按钮
sub(
    "          h('button', { type: 'button', className: 'wt-btn', onClick: () => setMenuOpen((v) => !v) }, t('more')),",
    "          h('button', { type: 'button', className: 'wt-btn', onClick: () => setStyleOpen((v) => !v) }, t('style')),\n"
    "          h('button', { type: 'button', className: 'wt-btn', onClick: () => setMenuOpen((v) => !v) }, t('more')),",
    "style-button",
)

# 6) 文风浮层
sub(
    "        menuOpen\n          ? h(",
    """        styleOpen
          ? h(
              'div',
              { className: 'wt-style-pop' },
              h(
                'div',
                { className: 'wt-style-head' },
                h('span', { className: 'wt-style-title' }, t('styleTitle')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => styleInput.current?.click() }, t('styleLearn')),
              ),
              h('div', { className: 'wt-style-hint' }, t('styleHint')),
              h('input', {
                ref: styleInput,
                type: 'file',
                multiple: true,
                accept: '.md,.markdown,.txt',
                className: 'wt-sr',
                onChange: (event) => learnStyle(event.target.files),
              }),
              styles.length
                ? styles.map((profile) =>
                    h(
                      'div',
                      { className: 'wt-style-row', key: profile.id },
                      h(
                        'div',
                        { className: 'wt-style-meta' },
                        h('b', null, profile.name),
                        h(
                          'span',
                          null,
                          `${profile.stats.sentences} ${t('styleSentences')} · ${t('styleAvg')} ${profile.stats.avgSentence} ${t('styleChars')}`,
                        ),
                      ),
                      h('button', { type: 'button', className: 'wt-style-use', onClick: () => useStyle(profile) }, t('styleUse')),
                      h('button', { type: 'button', className: 'wt-style-del', onClick: () => removeStyle(profile.id), title: t('remove') }, '×'),
                    ),
                  )
                : h('div', { className: 'wt-style-empty' }, t('styleEmpty')),
            )
          : null,

        menuOpen
          ? h(""",
    "style-popover",
)

# 7) 字典
sub(
    "        locate: '定位',",
    "        locate: '定位',\n"
    "        style: '文风',\n"
    "        styleTitle: '文风指纹',\n"
    "        styleLearn: '学一篇样本',\n"
    "        styleHint: '导入 1–5 篇你写过的文章（.md / .txt），只统计可解释的指标：句长、段长、人称、惯用词、标点密度、开头结尾习惯。生成改写指令后复制，粘到对话里让 Agent 按这个语气改。',\n"
    "        styleEmpty: '还没有档案。先导入一两篇你自己写的文章。',\n"
    "        styleUse: '生成改写指令',\n"
    "        styleSentences: '句',\n"
    "        styleAvg: '平均',\n"
    "        styleChars: '字/句',",
    "dict-zh",
)
sub(
    "        locate: 'Locate',",
    "        locate: 'Locate',\n"
    "        style: 'Voice',\n"
    "        styleTitle: 'Voice fingerprint',\n"
    "        styleLearn: 'Learn a sample',\n"
    "        styleHint: 'Import 1–5 articles you wrote (.md / .txt). Only explainable metrics are measured: sentence and paragraph length, pronouns, habitual words, punctuation density, opening and closing habits.',\n"
    "        styleEmpty: 'No profile yet. Import one or two of your own articles.',\n"
    "        styleUse: 'Build rewrite prompt',\n"
    "        styleSentences: 'sentences',\n"
    "        styleAvg: 'avg',\n"
    "        styleChars: 'chars/sentence',",
    "dict-en",
)

# 8) 样式
sub(
    ".wt-ai-locate:hover{border-color:var(--wt-accent);color:var(--wt-accent)}",
    ".wt-ai-locate:hover{border-color:var(--wt-accent);color:var(--wt-accent)}\n"
    ".wt-style-pop{position:absolute;right:12px;top:48px;z-index:7;width:min(560px,calc(100% - 24px));background:var(--wt-surface);\n"
    "border:1px solid var(--wt-line);border-radius:12px;box-shadow:0 16px 40px -18px rgba(0,0,0,.32);padding:12px 14px}\n"
    ".wt-style-head{display:flex;align-items:center;gap:8px;margin-bottom:4px}\n"
    ".wt-style-title{font-size:13px;font-weight:650}\n"
    ".wt-style-hint{font-size:11.5px;color:var(--wt-muted);line-height:1.65;margin-bottom:10px}\n"
    ".wt-style-row{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--wt-border);font-size:12.5px}\n"
    ".wt-style-row:first-of-type{border-top:0}\n"
    ".wt-style-meta{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}\n"
    ".wt-style-meta span{font-size:11px;color:var(--wt-muted)}\n"
    ".wt-style-use{flex:none;height:24px;padding:0 9px;border-radius:6px;border:1px solid var(--wt-line);background:transparent;\n"
    "color:var(--wt-ink);font-size:11.5px;cursor:pointer}\n"
    ".wt-style-use:hover{border-color:var(--wt-accent);color:var(--wt-accent)}\n"
    ".wt-style-del{flex:none;border:0;background:transparent;color:var(--wt-muted);cursor:pointer;font-size:13px;line-height:1;padding:2px 4px;border-radius:4px}\n"
    ".wt-style-del:hover{color:var(--dsw-alias-state-error,#f04438)}\n"
    ".wt-style-empty{font-size:12px;color:var(--wt-muted);padding:8px 0}",
    "style-css",
)

open(SHELL, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")

# 9) build.py：把 style.js 注入
b = open(BUILD, encoding="utf-8").read()
assert "STYLE" not in b or True
if "@@STYLE@@" not in b:
    b = b.replace(
        'MARKER = "      /* @@VENDOR@@ */"',
        'MARKER = "      /* @@VENDOR@@ */"\nSTYLE_MARKER = "    /* @@STYLE@@ */"',
    )
    b = b.replace(
        "    client = shell.replace(MARKER, \"\\n\".join(parts))",
        "    style_src = open(os.path.join(ROOT, \"src\", \"style.js\"), encoding=\"utf-8\").read()\n"
        "    shell = shell.replace(STYLE_MARKER, style_src)\n"
        "    client = shell.replace(MARKER, \"\\n\".join(parts))",
    )
    open(BUILD, "w", encoding="utf-8", newline="\n").write(b)
    print("build.py patched")
else:
    print("build.py 已含 STYLE 处理")
