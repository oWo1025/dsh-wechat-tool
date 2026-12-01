# -*- coding: utf-8 -*-
"""0.13.0：借鉴 dsh-media-desk 的视觉做法（语义 token、宿主 elevation、胶囊、字体）。"""
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()

# ---------------------------------------------------------------- 1. 语义 token 映射
old_tokens = """.wt-root{--wt-border:var(--dsw-alias-border-l1,#0000000a);--wt-line:var(--dsw-alias-border-l2,#0000001a);
--wt-ink:var(--dsw-alias-label-primary,#1f2328);--wt-muted:var(--dsw-alias-label-secondary,#667085);
--wt-surface:var(--dsw-alias-bg-layer-2,#fff);--wt-canvas:var(--dsw-alias-bg-module-platform,#f7f8fa);
--wt-accent:var(--dsw-alias-brand-primary-new-color,var(--dsw-alias-brand-primary,#4d6bfe));"""
new_tokens = """/* 颜色全部走 DSH 语义 token，明暗主题由宿主负责；圆角与阴影沿用宿主规范。 */
.wt-root{--wt-border:var(--dsw-alias-border-l1,#0000000a);--wt-line:var(--dsw-alias-border-l2,#0000001a);
--wt-line-strong:var(--dsw-alias-border-l4,#0000001f);
--wt-ink:var(--dsw-alias-label-primary,#1f2328);--wt-muted:var(--dsw-alias-label-secondary,#667085);
--wt-faint:var(--dsw-alias-label-tertiary,#98a2b3);--wt-caption:var(--dsw-alias-label-caption,#98a2b3);
--wt-surface:var(--dsw-alias-bg-layer-2,#fff);--wt-canvas:var(--dsw-alias-bg-module-platform,#f7f8fa);
--wt-accent:var(--dsw-alias-brand-primary-new-color,var(--dsw-alias-brand-primary,#4d6bfe));
--wt-primary:var(--dsw-alias-button-primary-fill,var(--dsw-alias-brand-primary-new-color,#4d6bfe));
--wt-primary-hover:var(--dsw-alias-button-primary-hover,var(--dsw-alias-brand-primary-new-color,#3f5cf0));
--wt-on-primary:var(--dsw-alias-label-primary-inverted,#fff);
--wt-hover:var(--dsw-alias-interactive-bg-hover,rgba(0,0,0,.04));
--wt-active:var(--dsw-alias-interactive-bg-active,rgba(0,0,0,.07));
--wt-elev-soft:var(--dsw-elevation-soft,0 8px 24px -12px rgba(0,0,0,.22));
--wt-elev-prominent:var(--dsw-elevation-prominent,0 18px 48px -20px rgba(0,0,0,.35));
font-family:var(--dsw-font-family,-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif);"""
assert s.count(old_tokens) == 1
s = s.replace(old_tokens, new_tokens)
print("ok tokens")

# ---------------------------------------------------------------- 2. 自造阴影 → 宿主 elevation
before = len(re.findall(r"box-shadow:0 \d+px \d+px -?\d+px rgba\(0,0,0,\.\d+\)", s))
s = re.sub(r"box-shadow:0 \d+px \d+px -?\d+px rgba\(0,0,0,\.\d+\)", "box-shadow:var(--wt-elev-soft)", s)
print("ok shadows:", before)

# 浮层用 prominent
for rule in (".wt-modal{", ".wt-style-pop{", ".wt-ai-pop{"):
    i = s.index(rule)
    j = s.index("}", i)
    body = s[i:j]
    if "var(--wt-elev-soft)" in body:
        s = s[:i] + body.replace("var(--wt-elev-soft)", "var(--wt-elev-prominent)") + s[j:]
print("ok prominent")

# ---------------------------------------------------------------- 3. 交互态：hover / active
m = re.search(r"(\.wt-btn:hover\{[^}]*\})", s)
assert m
s = s[: m.end()] + "\n.wt-btn:active{background:var(--wt-active)}" + s[m.end():]
print("ok active")

# 主按钮用宿主 token
m = re.search(r"(\.wt-btn-primary\{[^}]*\})", s)
if m:
    body = m.group(1)
    body2 = re.sub(r"background:[^;]+;", "background:var(--wt-primary);", body)
    body2 = re.sub(r"color:[^;]+;", "color:var(--wt-on-primary);", body2)
    s = s[: m.start()] + body2 + s[m.end():]
    print("ok primary")
m = re.search(r"(\.wt-btn-primary:hover\{[^}]*\})", s)
if m:
    body = m.group(1)
    body2 = re.sub(r"background:[^;]+;", "background:var(--wt-primary-hover);", body)
    s = s[: m.start()] + body2 + s[m.end():]
    print("ok primary-hover")

# ---------------------------------------------------------------- 4. 徽标/胶囊
m = re.search(r"(\.wt-badge\{[^}]*?\})", s)
if m:
    body = m.group(1)
    if "border-radius" in body:
        body2 = re.sub(r"border-radius:[^;]+;", "border-radius:999px;", body)
    else:
        body2 = body[:-1] + ";border-radius:999px}"
    s = s[: m.start()] + body2 + s[m.end():]
    print("ok pill")

# ---------------------------------------------------------------- 5. 卡片圆角统一到 12
s = s.replace("border-radius:12px;box-shadow:var(--wt-elev-soft)", "border-radius:12px;box-shadow:var(--wt-elev-soft)")

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
