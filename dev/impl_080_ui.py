# -*- coding: utf-8 -*-
"""文风面板加「用当前文稿」与「公众号链接读取」。"""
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


# 1) 状态：链接输入
sub(
    "      const [styles, setStyles] = useState(() => loadStyles())",
    "      const [styles, setStyles] = useState(() => loadStyles())\n      const [linkUrl, setLinkUrl] = useState('')",
    "link-state",
)

# 2) 逻辑：用当前文稿学 / 读链接
sub(
    "      /** 用某份档案生成改写 prompt，复制到剪贴板（面板拿不到 composer，复制最稳）。 */",
    """      /** 直接拿当前文稿当样本学一份（Markdown 符号在分析前会被洗掉）。 */
      const learnFromDraft = () => {
        const zh = currentLang() === 'zh'
        if (!markdown.trim()) {
          flash(zh ? '文稿是空的' : 'Draft is empty')
          return
        }
        const profile = {
          id: 's' + Date.now().toString(36),
          name: zh ? '当前文稿' : 'Current draft',
          createdAt: Date.now(),
          samples: 1,
          stats: analyzeStyle(markdown),
        }
        const next = [profile, ...styles].slice(0, 12)
        setStyles(next)
        saveStyles(next)
        flash(zh ? '已按当前文稿学习' : 'Learned from the current draft')
      }

      /** 读公众号链接：宿主侧抓取（浏览器端会被 CORS 挡住），失败给出原因。 */
      const fetchFromLink = async () => {
        const zh = currentLang() === 'zh'
        const url = String(linkUrl || '').trim()
        if (!/^https?:\\/\\//i.test(url)) {
          flash(zh ? '先填一个 http(s) 链接' : 'Enter an http(s) link first')
          return
        }
        flash(zh ? '正在读取…' : 'Fetching…')
        try {
          const response = await fetch(`${ROUTE}/fetch`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ url }),
          })
          const body = await response.json()
          if (!body || body.ok !== true) {
            flash(String(body?.message || body?.error || 'fetch-failed'))
            return
          }
          const text = String(body.value?.text || '')
          if (!text.trim()) {
            flash(zh ? '没取到正文' : 'No article text found')
            return
          }
          if (markdown.trim() && typeof window.confirm === 'function') {
            const replace = window.confirm(
              zh ? `文稿已有 ${markdown.length} 字。\\n\\n确定 = 替换\\n取消 = 追加到末尾` : 'Replace or append?',
            )
            setMarkdown(replace ? text : `${markdown.trimEnd()}\\n\\n${text}`)
          } else {
            setMarkdown(text)
          }
          setLinkUrl('')
          flash(zh ? `已读入 ${text.length} 字` : `Imported ${text.length} chars`)
        } catch (error) {
          console.error('[dsh-wechat-typeset] 读取链接失败：', error)
          flash(zh ? '读取失败' : 'Fetch failed')
        }
      }

      /** 用某份档案生成改写 prompt，复制到剪贴板（面板拿不到 composer，复制最稳）。 */""",
    "logic",
)

# 3) 面板顶部：当前文稿 + 链接
sub(
    """              h('div', { className: 'wt-style-hint' }, t('styleHint')),""",
    """              h(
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
              ),
              h('div', { className: 'wt-style-hint' }, t('styleHint')),""",
    "panel-actions",
)

# 4) 字典
sub(
    "        styleUse: '生成改写指令',",
    "        styleUse: '生成改写指令',\n"
    "        styleFromDraft: '用当前文稿',\n"
    "        styleLinkHint: '粘贴公众号文章链接（mp.weixin.qq.com）',\n"
    "        styleLinkRead: '读取',",
    "dict-zh",
)
sub(
    "        styleUse: 'Build rewrite prompt',",
    "        styleUse: 'Build rewrite prompt',\n"
    "        styleFromDraft: 'Use current draft',\n"
    "        styleLinkHint: 'Paste a WeChat article link (mp.weixin.qq.com)',\n"
    "        styleLinkRead: 'Fetch',",
    "dict-en",
)

# 5) 样式
sub(
    ".wt-style-empty{font-size:12px;color:var(--wt-muted);padding:8px 0}",
    ".wt-style-empty{font-size:12px;color:var(--wt-muted);padding:8px 0}\n"
    ".wt-style-actions{display:flex;gap:8px;margin-bottom:8px}\n"
    ".wt-style-link{display:flex;gap:8px;margin-bottom:8px}\n"
    ".wt-input{flex:1;min-width:0;height:28px;border-radius:8px;border:1px solid var(--wt-line);\n"
    "background:var(--wt-surface);color:var(--wt-ink);font-size:12.5px;padding:0 10px;outline:none;font-family:inherit}\n"
    ".wt-input:focus-visible{border-color:var(--wt-accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--wt-accent) 14%,transparent)}",
    "css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
