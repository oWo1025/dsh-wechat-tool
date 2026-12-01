# -*- coding: utf-8 -*-
"""文风档案视图：Markdown 可读、可复制。"""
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


# 1) 状态
sub(
    "      const [linkUrl, setLinkUrl] = useState('')",
    "      const [linkUrl, setLinkUrl] = useState('')\n      const [profileView, setProfileView] = useState(null)",
    "state",
)

# 2) 每行加「档案」按钮
sub(
    "                      h('button', { type: 'button', className: 'wt-style-use', onClick: () => useStyle(profile) }, t('styleUse')),",
    "                      h(\n"
    "                        'button',\n"
    "                        {\n"
    "                          type: 'button',\n"
    "                          className: 'wt-style-use',\n"
    "                          onClick: () => setProfileView(buildStyleProfileMarkdown(profile)),\n"
    "                        },\n"
    "                        t('styleProfile'),\n"
    "                      ),\n"
    "                      h('button', { type: 'button', className: 'wt-style-use', onClick: () => useStyle(profile) }, t('styleUse')),",
    "row-button",
)

# 3) 档案弹层
sub(
    "        styleOpen\n          ? h(",
    """        profileView
          ? h(
              'div',
              { className: 'wt-modal-backdrop', onClick: () => setProfileView(null) },
              h(
                'div',
                { className: 'wt-modal', onClick: (event) => event.stopPropagation() },
                h(
                  'div',
                  { className: 'wt-modal-head' },
                  h('span', { className: 'wt-modal-title' }, t('styleProfileTitle')),
                  h('div', { className: 'wt-spacer' }),
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-btn',
                      onClick: async () => {
                        try {
                          if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(profileView)
                          flash(t('styleCopied'))
                        } catch {
                          flash(t('copyFailed'))
                        }
                      },
                    },
                    t('copy'),
                  ),
                  h('button', { type: 'button', className: 'wt-btn', onClick: () => setProfileView(null) }, t('close')),
                ),
                h('pre', { className: 'wt-modal-body' }, profileView),
              ),
            )
          : null,

        styleOpen
          ? h(""",
    "modal",
)

# 4) 字典
sub(
    "        styleUse: '生成改写指令',",
    "        styleUse: '生成改写指令',\n        styleProfile: '档案',\n        styleProfileTitle: '文风档案（Markdown）',\n        styleCopied: '档案已复制',",
    "dict-zh",
)
sub(
    "        styleUse: 'Build rewrite prompt',",
    "        styleUse: 'Build rewrite prompt',\n        styleProfile: 'Profile',\n        styleProfileTitle: 'Voice profile (Markdown)',\n        styleCopied: 'Profile copied',",
    "dict-en",
)

# 5) 样式
sub(
    ".wt-style-actions{display:flex;gap:8px;margin-bottom:8px}",
    ".wt-style-actions{display:flex;gap:8px;margin-bottom:8px}\n"
    ".wt-modal-backdrop{position:fixed;inset:0;z-index:9997;background:rgba(15,17,20,.32);display:grid;place-items:center}\n"
    ".wt-modal{width:min(680px,86vw);max-height:78vh;display:flex;flex-direction:column;background:var(--wt-surface);\n"
    "border:1px solid var(--wt-line);border-radius:14px;box-shadow:0 22px 60px -24px rgba(0,0,0,.4)}\n"
    ".wt-modal-head{display:flex;align-items:center;gap:8px;padding:12px 14px;border-bottom:1px solid var(--wt-border)}\n"
    ".wt-modal-title{font-size:13px;font-weight:650}\n"
    ".wt-modal-body{flex:1;overflow:auto;margin:0;padding:14px 16px;font-size:12.5px;line-height:1.75;white-space:pre-wrap;\n"
    "font-family:ui-monospace,\"SF Mono\",\"Cascadia Code\",Menlo,Consolas,monospace;color:var(--wt-ink)}",
    "css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
