# -*- coding: utf-8 -*-
"""0.16.0 阶段二（重写）：调色工具、paletteList 自定义、buildTheme 自定义。"""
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


# ---------------------------------------------------------------- 调色工具
if "function parseColor(" not in s:
    sub(
        "    /** 文风档案：存在 localStorage",
        """    /** 颜色解析：支持 #rgb / #rrggbb / rgb(r,g,b)，返回标准的 #rrggbb。 */
    function parseColor(input) {
      const value = String(input || '').trim()
      const hex = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(value)
      if (hex) {
        let body = hex[1]
        if (body.length === 3) body = body.split('').map((ch) => ch + ch).join('')
        return `#${body.toLowerCase()}`
      }
      const rgb = /^rgba?\\s*\\(?\\s*(\\d{1,3})\\s*[, ]\\s*(\\d{1,3})\\s*[, ]\\s*(\\d{1,3})/i.exec(value)
      if (rgb) {
        const parts = [rgb[1], rgb[2], rgb[3]].map((n) => Math.max(0, Math.min(255, Number(n))))
        return `#${parts.map((n) => n.toString(16).padStart(2, '0')).join('')}`
      }
      return null
    }

    /** 自定义配色：存 localStorage，最多 6 个颜色。 */
    const PALETTE_KEY = 'dsh-wechat-typeset.palette.v1'
    const PALETTE_DEFAULT = ['#f4917f', '#e8c86a', '#86c48f', '#7fb2dd']

    function loadCustomPalette() {
      try {
        const raw = window.localStorage ? window.localStorage.getItem(PALETTE_KEY) : null
        const list = raw ? JSON.parse(raw) : null
        if (Array.isArray(list) && list.length) {
          const clean = list.map((c) => parseColor(c)).filter(Boolean).slice(0, 6)
          if (clean.length) return clean
        }
      } catch {
        /* 落回默认 */
      }
      return PALETTE_DEFAULT.slice()
    }

    function saveCustomPalette(list) {
      try {
        if (window.localStorage) window.localStorage.setItem(PALETTE_KEY, JSON.stringify(list.slice(0, 6)))
      } catch {
        /* 存不下不影响使用 */
      }
    }

    /** 文风档案：存在 localStorage""",
        "color-utils",
    )

# ---------------------------------------------------------------- paletteList 整段替换
OLD_LIST = """    function paletteList() {
      try {
        const palettes = vendor.themes.palettes || {}
        const order = vendor.themes.paletteOrder || Object.keys(palettes)
        return order
          .map((id) => {
            const item = palettes[id]
            return item ? { id, name: item.name || id, colors: item.colors || [] } : null
          })
          .filter(Boolean)
      } catch {
        return []
      }
    }"""

NEW_LIST = """    function paletteList(custom) {
      try {
        const palettes = vendor.themes.palettes || {}
        const order = vendor.themes.paletteOrder || Object.keys(palettes)
        const list = order
          .map((id) => {
            const item = palettes[id]
            return item ? { id, name: item.name || id, colors: item.colors || [] } : null
          })
          .filter(Boolean)
        // 自定义配色排在最后，id 固定为 custom
        if (Array.isArray(custom) && custom.length) {
          list.push({ id: 'custom', name: currentLang() === 'zh' ? '自定义' : 'Custom', colors: custom.slice() })
        }
        return list
      } catch {
        return []
      }
    }"""

assert s.count(OLD_LIST) == 1
s = s.replace(OLD_LIST, NEW_LIST)
print("ok paletteList")

# ---------------------------------------------------------------- buildTheme
sub(
    "      const { themeId, size, paletteId, template } = options",
    "      const { themeId, size, paletteId, template, customPalette } = options",
    "buildtheme-sig",
)

sub(
    """      const palettes = paletteList()
      const palette = palettes.find((item) => item.id === paletteId) || palettes[0]""",
    """      const palettes = paletteList(customPalette)
      const palette =
        (paletteId === 'custom' && Array.isArray(customPalette) && customPalette.length
          ? { colors: customPalette }
          : null) ||
        palettes.find((item) => item.id === paletteId) ||
        palettes[0]""",
    "buildtheme-palette",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stage2 ->", len(s), "chars")
