# -*- coding: utf-8 -*-
"""审计修复：预览清洗、备份含文风档案。"""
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


# 1) 清洗函数 + 渲染时套用
sub(
    "    function renderArticle(markdown, theme) {",
    """    /** 预览前的最小清洗：去掉脚本、内联网页、事件属性与 javascript: 链接。 */
    function sanitizeHtml(html) {
      let out = String(html || '')
      out = out.replace(/<script[\\s\\S]*?<\\/script>/gi, '')
      out = out.replace(/<iframe[\\s\\S]*?<\\/iframe>/gi, '')
      out = out.replace(/<foreignObject[\\s\\S]*?<\\/foreignObject>/gi, '')
      out = out.replace(/\\son[a-z]+\\s*=\\s*("[^"]*"|'[^']*'|[^\\s>]+)/gi, '')
      out = out.replace(/(href|src)\\s*=\\s*(["'])\\s*javascript:[^"']*\\2/gi, '$1="#"')
      return out
    }

    function renderArticle(markdown, theme) {""",
    "sanitize-fn",
)

sub(
    "        return { html, issues, error: '' }",
    "        return { html: sanitizeHtml(html), issues, error: '' }",
    "sanitize-use",
)

# 2) 备份带上文风档案
sub(
    "          doc: { markdown },\n          customDecorations: safeCustomList(),",
    "          doc: { markdown },\n          customDecorations: safeCustomList(),\n          styleProfiles: styles,",
    "backup-export",
)

sub(
    """            if (Array.isArray(data.customDecorations)) {""",
    """            if (Array.isArray(data.styleProfiles)) {
              const restored = data.styleProfiles.filter((item) => item && item.id && item.stats).slice(0, 12)
              setStyles(restored)
              saveStyles(restored)
            }
            if (Array.isArray(data.customDecorations)) {""",
    "backup-import",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
