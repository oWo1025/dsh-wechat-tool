# -*- coding: utf-8 -*-
"""0.20.0 安全与数据修复（第一批）：
1) sanitizeHtml 换成 DOM 白名单（含文本节点不再被误删）
2) 保存徽标说真话（三态）
3) 启动按 updatedAt 仲裁，避免旧 state 覆盖新草稿
4) 预览纸张强制白底；窄窗口给预览确定高度
5) Esc 优先关弹窗；「清空文稿」独立 key + 二次确认
6) 长文本上限：渲染与分析都限长，避免二次方正则卡死
"""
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


# ============================================================ 1. DOM 白名单清洗
start = s.index("    /** 预览前的最小清洗：去掉脚本、内联网页、事件属性与 javascript: 链接。 */")
end = s.index("    function renderArticle(markdown, theme) {")
SANITIZER = '''    /**
     * 预览 / 剪贴板前的清洗。
     *
     * 用 DOM 解析 + 标签/属性白名单，而不是正则——正则版本可被 `<svg/onload=>`、
     * 未闭合 `<iframe srcdoc>`、实体编码的 `javascript:` 绕过，且会误删正文里的
     * 文本节点（把代码示例改坏）。白名单之外的元素整体丢弃，属性逐个校验。
     */
    const ALLOWED_TAGS = new Set([
      'p', 'br', 'hr', 'div', 'section', 'span', 'strong', 'b', 'em', 'i', 'u', 's', 'del', 'ins',
      'sub', 'sup', 'small', 'code', 'pre', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
      'ul', 'ol', 'li', 'a', 'img', 'figure', 'figcaption', 'table', 'thead', 'tbody', 'tfoot',
      'tr', 'th', 'td', 'caption', 'colgroup', 'col', 'mark', 'dl', 'dt', 'dd',
      'svg', 'g', 'defs', 'path', 'circle', 'ellipse', 'rect', 'line', 'polyline', 'polygon', 'use',
      'text', 'tspan', 'linearGradient', 'radialGradient', 'stop', 'clipPath', 'mask', 'title', 'desc',
    ])
    const ALLOWED_ATTRS = new Set([
      'style', 'href', 'src', 'alt', 'title', 'width', 'height', 'viewBox', 'preserveAspectRatio',
      'd', 'fill', 'fill-rule', 'clip-rule', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin',
      'stroke-dasharray', 'stroke-opacity', 'fill-opacity', 'opacity', 'transform',
      'x', 'y', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'ry', 'points', 'dx', 'dy',
      'offset', 'stop-color', 'stop-opacity', 'gradientUnits', 'gradientTransform',
      'colspan', 'rowspan', 'align', 'valign', 'role', 'aria-label', 'aria-hidden',
      'id', 'data-b', 'xmlns', 'xmlns:xlink', 'xlink:href', 'clip-path', 'mask', 'letter-spacing',
    ])
    const SAFE_URL = /^(https?:|mailto:|tel:|#)/i

    function sanitizeHtml(html) {
      const raw = String(html || '')
      // Node 侧（构建 / 冒烟）没有 DOM：原样返回，不阻断测试
      if (typeof DOMParser === 'undefined') return raw
      try {
        const doc = new DOMParser().parseFromString(`<!doctype html><body>${raw}</body>`, 'text/html')
        const walk = (node) => {
          for (const child of Array.from(node.children || [])) {
            const tag = String(child.tagName || '').toLowerCase()
            if (!ALLOWED_TAGS.has(tag)) {
              child.remove()
              continue
            }
            for (const attr of Array.from(child.attributes || [])) {
              const name = String(attr.name || '').toLowerCase()
              const value = String(attr.value || '')
              // 事件属性、srcdoc、style 里的外链一律清掉
              if (name.startsWith('on') || name === 'srcdoc') {
                child.removeAttribute(attr.name)
                continue
              }
              if (!ALLOWED_ATTRS.has(name)) {
                child.removeAttribute(attr.name)
                continue
              }
              if ((name === 'href' || name === 'src' || name === 'xlink:href') && !SAFE_URL.test(value.trim())) {
                child.removeAttribute(attr.name)
                continue
              }
              if (name === 'style' && /(url\\s*\\(|expression\\s*\\(|@import|behavior\\s*:)/i.test(value)) {
                child.removeAttribute(attr.name)
              }
            }
            walk(child)
          }
        }
        walk(doc.body)
        return doc.body.innerHTML
      } catch (error) {
        console.error('[dsh-wechat-tool] 清洗失败，回退为原文：', error)
        return raw
      }
    }

'''
s = s[:start] + SANITIZER + s[end:]
print("ok sanitizer")

# ============================================================ 2. 保存徽标说真话
sub(
    """    let saveTimer = 0
    function saveStateSoon(snapshot) {
      if (saveTimer) clearTimeout(saveTimer)
      saveTimer = setTimeout(() => {
        saveTimer = 0
        fetch(`${ROUTE}/state`, {
          method: 'POST',
          headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
          body: JSON.stringify(snapshot),
        }).catch(() => {})
      }, 700)
    }""",
    """    let saveTimer = 0
    /** 700ms 防抖；返回 Promise<boolean>，让界面能显示"到底存没存上"。 */
    function saveStateSoon(snapshot) {
      if (saveTimer) clearTimeout(saveTimer)
      return new Promise((resolve) => {
        saveTimer = setTimeout(() => {
          saveTimer = 0
          fetch(`${ROUTE}/state`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: JSON.stringify(snapshot),
          })
            .then((response) => resolve(!!response && response.ok))
            .catch(() => resolve(false))
        }, 700)
      })
    }""",
    "save-truth",
)

sub(
    "      const [saving, setSaving] = useState(false)",
    "      const [saveState, setSaveState] = useState('idle') // idle | saving | saved | failed\n      const [quotaFull, setQuotaFull] = useState(false)",
    "save-state",
)

sub(
    """        if (Date.now() < skipSaveUntil.current) return
        setSaving(true)
        saveStateSoon({""",
    """        if (Date.now() < skipSaveUntil.current) return
        setSaveState('saving')
        saveStateSoon({""",
    "save-effect-head",
)

sub(
    """        })
        const data = draftsRef.current
        if (data.activeId) {""",
    """        }).then((ok) => setSaveState(ok ? 'saved' : 'failed'))
        const data = draftsRef.current
        if (data.activeId) {""",
    "save-effect-tail",
)

sub(
    """        const id = setTimeout(() => setSaving(false), 900)
        return () => clearTimeout(id)""",
    """        return undefined""",
    "drop-fake-timer",
)

sub(
    "h('span', { className: 'wt-badge', key: 'save' }, saving ? t('saving') : t('saved'))",
    "h(\n"
    "                    'span',\n"
    "                    { className: saveState === 'failed' ? 'wt-badge wt-badge-bad' : 'wt-badge', key: 'save', title: quotaFull ? t('quotaHint') : '' },\n"
    "                    quotaFull\n"
    "                      ? t('quotaFull')\n"
    "                      : saveState === 'saving'\n"
    "                        ? t('saving')\n"
    "                        : saveState === 'failed'\n"
    "                          ? t('saveFailed')\n"
    "                          : t('saved'),\n"
    "                  )",
    "save-badge",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("batch1a ->", len(s))
