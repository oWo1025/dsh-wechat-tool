# -*- coding: utf-8 -*-
"""0.12.1：导入整轮正文（按 turn 聚合所有步骤），而不是只取 finalNode。"""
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


# 1) 新增：收集同一轮所有 assistant 步骤
sub(
    "    /** 把正文送进工作台：先落盘，再通过总线通知面板，最后切到面板。 */",
    """    /**
     * 取「这一轮」的完整正文。
     * 一条回复可能由多个步骤拼成（中间夹着工具调用），finalNode 只是最后一步，
     * 所以按 turn 把所有 assistant 步骤按 seq 排序后拼起来，并去重。
     */
    function collectTurnMarkdown(snapshot, messageId) {
      const target = snapshot ? findAssistantNode(snapshot, messageId) : null
      if (!target) return ''
      const direct = blocksToMarkdown(target.blocks)
      if (typeof target.turn !== 'number') return direct

      const found = []
      const seen = new Set()
      const walk = (value, depth) => {
        if (value === null || typeof value !== 'object' || depth > 8) return
        if (seen.has(value)) return
        seen.add(value)
        if (Array.isArray(value)) {
          for (let i = 0; i < Math.min(value.length, 900); i += 1) walk(value[i], depth + 1)
          return
        }
        if (value.kind === 'assistant' && Array.isArray(value.blocks) && value.turn === target.turn) {
          found.push(value)
          return
        }
        const keys = Object.keys(value)
        for (let i = 0; i < Math.min(keys.length, 80); i += 1) walk(value[keys[i]], depth + 1)
      }
      walk(snapshot, 0)

      const unique = []
      const dedupe = new Set()
      for (const node of found) {
        const key = `${node.messageId || ''}:${node.seq ?? ''}:${node.step ?? ''}`
        if (dedupe.has(key)) continue
        dedupe.add(key)
        unique.push(node)
      }
      unique.sort((a, b) => (a.seq ?? 0) - (b.seq ?? 0))
      const parts = unique.map((node) => blocksToMarkdown(node.blocks)).filter((text) => text.trim())
      if (!parts.length) return direct
      return parts.join('\\n\\n').trim()
    }

    /** 把正文送进工作台：先落盘，再通过总线通知面板，最后切到面板。 */""",
    "collect-turn",
)

# 2) 导入按钮改用整轮聚合
sub(
    """      const extract = () => {
        const snap = snapRef.current
        const node = snap && messageId ? findAssistantNode(snap, messageId) : null
        return node ? blocksToMarkdown(node.blocks) : ''
      }""",
    """      const extract = () => collectTurnMarkdown(snapRef.current, messageId)""",
    "use-collect",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
