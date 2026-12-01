# -*- coding: utf-8 -*-
"""文风面板改为三行一列，按钮靠左。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()

start_marker = "              h(\n                'div',\n                { className: 'wt-style-actions' },"
end_marker = "              h('div', { className: 'wt-style-hint' }, t('styleHint')),"

a = s.index(start_marker)
b = s.index(end_marker)
assert a < b

NEW = '''              h(
                'div',
                { className: 'wt-style-actions' },
                h(
                  'div',
                  { className: 'wt-style-row' },
                  h('button', { type: 'button', className: 'wt-btn', onClick: learnFromDraft }, t('styleFromDraft')),
                ),
                h(
                  'div',
                  { className: 'wt-style-row' },
                  h('button', { type: 'button', className: 'wt-btn', onClick: () => styleInput.current?.click() }, t('styleLearn')),
                  h('span', { className: 'wt-style-tip' }, t('styleLearnHint')),
                ),
                h(
                  'div',
                  { className: 'wt-style-row' },
                  h('button', { type: 'button', className: 'wt-btn', onClick: fetchFromLink }, t('styleLinkRead')),
                  h('input', {
                    className: 'wt-input',
                    value: linkUrl,
                    placeholder: t('styleLinkHint'),
                    onChange: (event) => setLinkUrl(event.target.value),
                    onKeyDown: (event) => {
                      if (event.key === 'Enter') fetchFromLink()
                    },
                  }),
                ),
              ),
'''

s = s[:a] + NEW + s[b:]

# 样式：列布局
old_css = ".wt-btn-eq{flex:1;justify-content:center;text-align:center}"
assert s.count(old_css) == 1
s = s.replace(
    old_css,
    ".wt-style-actions{display:flex;flex-direction:column;align-items:stretch;gap:8px;margin-bottom:10px}\n"
    ".wt-style-row{display:flex;align-items:center;gap:8px;width:100%}\n"
    ".wt-style-row .wt-btn{flex:none;height:28px}\n"
    ".wt-style-row .wt-input{flex:1;min-width:0}\n"
    ".wt-style-tip{font-size:11.5px;color:var(--wt-muted);line-height:1.5}",
)

# 旧的 .wt-style-actions 规则（flex 行）要去掉，避免覆盖
old_rule = ".wt-style-actions{display:flex;gap:8px;margin-bottom:8px}\n"
if s.count(old_rule) == 1:
    s = s.replace(old_rule, "")
    print("old rule removed")

# 字典
old_zh = "        styleFromDraft: '用当前文稿',"
assert s.count(old_zh) == 1
s = s.replace(old_zh, old_zh + "\n        styleLearnHint: '点击上传样本文章附件',")
old_en = "        styleFromDraft: 'Use current draft',"
assert s.count(old_en) == 1
s = s.replace(old_en, old_en + "\n        styleLearnHint: 'Upload sample articles',")

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
