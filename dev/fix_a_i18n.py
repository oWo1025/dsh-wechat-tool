# -*- coding: utf-8 -*-
"""A 批次（一）：英文界面残留 + 深色 token 名纠正 + 遮罩/color-scheme。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: 期望 {count} 实际 {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. token 名纠正（宿主真实存在的名字）
sub("var(--dsw-alias-state-error,#f04438)", "var(--dsw-alias-state-error-primary,#f04438)", "token-error", 6)
sub("var(--dsw-alias-state-warning,#f79009)", "var(--dsw-alias-state-warn-primary,#f79009)", "token-warn")
sub(
    "var(--dsw-alias-brand-primary-new-color,var(--dsw-alias-brand-primary,#4d6bfe))",
    "var(--dsw-alias-brand-primary-new-colorprimary-new-color,var(--dsw-alias-brand-primary,#4d6bfe))",
    "token-brand",
)
sub("background:rgba(15,17,20,.32)", "background:var(--dsw-alias-bg-mask-1,rgba(15,17,20,.32))", "mask", 3)

# color-scheme：让原生控件（日期框）跟随深浅色
sub(
    "font-family:var(--dsw-font-family,-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif);",
    "font-family:var(--dsw-font-family,-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif);\n"
    "color-scheme:light dark;",
    "color-scheme",
)

# ---------------------------------------------------------------- 2. 英文映射表
sub(
    "    /** 元素库分组图标：展开时随 is-open 变成主题色胶囊。 */",
    """    /** 英文文案映射：只覆盖界面上反复出现的名词，没收录的退回中文。 */
    const EN_TEXT = {
      文本: 'Text',
      行内强调: 'Inline',
      行内美化: 'Inline style',
      序号标记: 'Numbers',
      结构: 'Structure',
      媒体: 'Media',
      'AI 高频词': 'AI clichés',
      '「不仅…更是」句式': '“not only… but also”',
      三段式排比: 'Rule of three',
      套话式总结: 'Stock conclusion',
      时代背景套话: 'Era-setting filler',
      '「希望本文…」': '“Hope this helps”',
      '英文 AI 词': 'English AI words',
      破折号过多: 'Too many dashes',
      感叹号过多: 'Too many exclamation marks',
      加粗过多: 'Too much bold',
      换成具体动作或数字: 'use a concrete action or number',
      拆成两句，或直接说后半句: 'split into two sentences',
      改成两点或四点，三连最像模型: 'use two or four points',
      结尾换成一句具体判断: 'end with one concrete judgement',
      从具体场景开头: 'open with a concrete scene',
      删掉，读者自己会判断: 'delete it — readers can judge',
      换成日常表达: 'use plain wording',
      超过 6 处，换逗号: 'over 6 — use commas',
      连续感叹号很像营销号: 'reads like a marketing account',
      重点超过 8 处等于没有重点: 'over 8 emphases means none',
    }

    /** 取显示文案：中文原样，英文查表，查不到退回中文。 */
    function pick(text) {
      const raw = String(text == null ? '' : text)
      if (currentLang() === 'zh') return raw
      return EN_TEXT[raw] || raw
    }

    /** 日历标题：中文「2026 年 12 月」，英文用 2026-12。 */
    function monthLabel(month) {
      const y = month.year
      const m = month.month + 1
      return currentLang() === 'zh' ? `${y} 年 ${m} 月` : `${y}-${String(m).padStart(2, '0')}`
    }

    /** 字数后缀：中文「2418 字」，英文「2418 chars」。 */
    function charCount(n) {
      return currentLang() === 'zh' ? `${n} 字` : `${n} chars`
    }

    /** 元素库分组图标：展开时随 is-open 变成主题色胶囊。 */""",
    "en-maps",
)

# ---------------------------------------------------------------- 3. 用到 pick/charCount/monthLabel 的地方
sub(
    "                      h('span', { className: 'wt-group-name' }, group.title",
    "                      h('span', { className: 'wt-group-name' }, pick(group.title)",
    "group-title",
)

sub(
    "h('span', { className: 'wt-cal-title' }, `${calMonth.year} 年 ${calMonth.month + 1} 月`),",
    "h('span', { className: 'wt-cal-title' }, monthLabel(calMonth)),",
    "cal-title",
)

sub(
    "                        h('span', { className: 'wt-draft-meta' }, `${item.markdown.length} 字`),",
    "                        h('span', { className: 'wt-draft-meta' }, charCount(item.markdown.length)),",
    "draft-meta",
)

sub(
    "                  `${item.markdown.length} 字`,",
    "                  charCount(item.markdown.length),",
    "picker-meta",
)

# AI 规则：label / hint 走 pick()
sub(
    "        found.push({\n          id: rule.id,\n          label: rule.label,\n          hint: rule.hint,",
    "        found.push({\n          id: rule.id,\n          label: pick(rule.label),\n          hint: pick(rule.hint),",
    "ai-label",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
