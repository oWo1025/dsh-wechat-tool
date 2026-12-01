# -*- coding: utf-8 -*-
"""0.17.0 阶段A：配色弹窗纳入互斥、色块标 @1–@6、去掉示例文稿按钮。"""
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


# 1) paletteOpen 进入统一浮层状态
sub(
    "      const [paletteOpen, setPaletteOpen] = useState(false)",
    "      const paletteOpen = pop === 'palette'",
    "palette-pop-state",
)

sub(
    "                if (value === 'custom') setPaletteOpen(true)",
    "                if (value === 'custom') setPop('palette')",
    "palette-open",
)

sub(
    "h('button', { type: 'button', className: 'wt-btn', onClick: () => setPaletteOpen(false) }, t('close')),",
    "h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),",
    "palette-close",
)

# 2) 色块前标 @1 @2 …
sub(
    """                    { className: 'wt-palette-slot', key: `${index}-${color}` },
                    h('input', {""",
    """                    { className: 'wt-palette-slot', key: `${index}-${color}` },
                    h('span', { className: 'wt-palette-idx' }, `@${index + 1}`),
                    h('input', {""",
    "idx-label",
)

sub(
    ".wt-palette-slot{display:flex;align-items:center;gap:8px}",
    ".wt-palette-slot{display:flex;align-items:center;gap:8px}\n"
    ".wt-palette-idx{flex:none;width:22px;font-size:11px;font-weight:600;color:var(--wt-muted);font-variant-numeric:tabular-nums}",
    "idx-css",
)

# 3) 去掉「示例文稿」按钮
sub(
    "              h('button', { type: 'button', className: 'wt-btn', onClick: () => { commit(SAMPLE); setOnboarded(true) } }, t('sample')),\n",
    "",
    "remove-sample",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stageA ->", len(s), "chars")
