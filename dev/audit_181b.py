# -*- coding: utf-8 -*-
"""0.18.1：备份补全（多文稿 + 自定义配色）+ 发布文件清单。"""
import io
import json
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


# 1) 导出补 drafts + customPalette
sub(
    """          doc: { markdown },
          customDecorations: safeCustomList(),
          styleProfiles: styles,""",
    """          doc: { markdown },
          drafts: draftsRef.current,
          customPalette,
          customDecorations: safeCustomList(),
          styleProfiles: styles,""",
    "export",
)

# 2) 导入还原
sub(
    """            if (Array.isArray(data.styleProfiles)) {""",
    """            if (data.drafts && Array.isArray(data.drafts.items)) {
              const items = data.drafts.items
                .filter((item) => item && typeof item.id === 'string')
                .slice(0, 40)
                .map((item) => ({
                  id: item.id,
                  name: String(item.name || '文稿').slice(0, 40),
                  markdown: typeof item.markdown === 'string' ? item.markdown.slice(0, 400000) : '',
                  updatedAt: typeof item.updatedAt === 'number' ? item.updatedAt : Date.now(),
                  date: typeof item.date === 'string' && /^\\d{4}-\\d{2}-\\d{2}$/.test(item.date) ? item.date : '',
                }))
              const activeId = items.some((item) => item.id === data.drafts.activeId)
                ? data.drafts.activeId
                : items[0]
                  ? items[0].id
                  : ''
              const restored = { activeId, items }
              setDrafts(restored)
              saveDrafts(restored)
            }
            if (Array.isArray(data.customPalette) && data.customPalette.length) {
              const colors = data.customPalette.map((c) => parseColor(c)).filter(Boolean).slice(0, 6)
              if (colors.length) {
                setCustomPalette(colors)
                saveCustomPalette(colors)
              }
            }
            if (Array.isArray(data.styleProfiles)) {""",
    "import",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))

# 3) 发布文件清单补 CHANGELOG
p = r"E:\dsh\wechat-typeset\package.json"
d = json.load(open(p, encoding="utf-8"))
for extra in ("CHANGELOG.md",):
    if extra not in d["files"]:
        d["files"].append(extra)
d["version"] = "0.18.1"
with open(p, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("package.json files:", d["files"])

h = r"E:\dsh\wechat-typeset\index.js"
s2 = open(h, encoding="utf-8").read().replace("const VERSION = '0.18.0'", "const VERSION = '0.18.1'", 1)
open(h, "w", encoding="utf-8", newline="\n").write(s2)
print("version 0.18.1")
