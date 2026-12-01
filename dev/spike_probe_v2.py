# -*- coding: utf-8 -*-
"""探针 v2：改用插槽传入的 useChat / useConversation 钩子读正文。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()

start = s.index("    function ActionProbe(props) {")
end = s.index("    // ---------------------------------------------------------------- 注册")
new = '''    function ActionProbe(props) {
      const [done, setDone] = React.useState(false)

      // 插槽把读会话数据的钩子直接传进来了；在组件顶层无条件调用，保证 hook 顺序稳定。
      const chatSnap = typeof props.useChat === 'function' ? props.useChat((state) => state) : null
      const convSnap = typeof props.useConversation === 'function' ? props.useConversation((state) => state) : null
      const projSnap = typeof props.useProjection === 'function' ? props.useProjection((state) => state) : null

      const pickText = (node) => {
        const parts = []
        const push = (value) => {
          if (typeof value === 'string' && value.trim()) parts.push(value)
        }
        push(node.text)
        if (Array.isArray(node.blocks)) for (const block of node.blocks) { if (block) { push(block.text); if (Array.isArray(block.items)) for (const it of block.items) push(it && it.text) } }
        if (node.data) {
          push(node.data.text)
          if (Array.isArray(node.data.blocks)) for (const block of node.data.blocks) { if (block) { push(block.text); if (Array.isArray(block.items)) for (const it of block.items) push(it && it.text) } }
          if (node.data.message) push(node.data.message.text)
          if (Array.isArray(node.data.message?.blocks)) for (const block of node.data.message.blocks) push(block && block.text)
        }
        const joined = parts.join('\\n').trim()
        return joined ? { chars: joined.length, head: joined.slice(0, 160) } : null
      }

      const findById = (root, id) => {
        const seen = new Set()
        let hit = null
        const walk = (value, depth, path) => {
          if (hit || value === null || typeof value !== 'object' || depth > 7 || seen.has(value)) return
          seen.add(value)
          if (Array.isArray(value)) {
            for (let i = 0; i < Math.min(value.length, 600); i += 1) walk(value[i], depth + 1, path + '[' + i + ']')
            return
          }
          if (typeof value.messageId === 'string' && value.messageId === id) {
            hit = { path, keys: Object.keys(value).slice(0, 30), kind: value.kind || null, seq: value.seq ?? null, text: pickText(value) }
            return
          }
          const keys = Object.keys(value)
          for (let i = 0; i < Math.min(keys.length, 60); i += 1) walk(value[keys[i]], depth + 1, path + '.' + keys[i])
        }
        walk(root, 0, 'root')
        return hit
      }

      const probe = async () => {
        const id = props && props.messageId ? String(props.messageId) : null
        const report = {
          at: new Date().toISOString(),
          messageId: id,
          shapes: {
            chat: chatSnap ? Object.keys(chatSnap).slice(0, 30) : null,
            conversation: convSnap ? Object.keys(convSnap).slice(0, 30) : null,
            projection: projSnap ? Object.keys(projSnap).slice(0, 30) : null,
          },
          found: { chat: null, conversation: null, projection: null },
          error: null,
        }
        try {
          if (id) {
            if (chatSnap) report.found.chat = findById(chatSnap, id)
            if (!report.found.chat && convSnap) report.found.conversation = findById(convSnap, id)
            if (!report.found.chat && !report.found.conversation && projSnap) report.found.projection = findById(projSnap, id)
          }
          // chat 快照里没直接命中时，把时间线的结构报回去，方便判断该怎么取
          if (chatSnap && !report.found.chat) {
            const pick = chatSnap.timeline ? Object.keys(chatSnap.timeline) : []
            report.timelineKeys = pick
            const nodes = chatSnap.timeline && (chatSnap.timeline.nodes || chatSnap.timeline.nodeOrder)
            report.timelineSample = Array.isArray(nodes) ? nodes.slice(0, 3).map((n) => (n && typeof n === 'object' ? Object.keys(n).slice(0, 20) : String(n))) : String(typeof nodes)
          }
        } catch (error) {
          report.error = String((error && error.message) || error).slice(0, 240)
        }

        const text = JSON.stringify(report, null, 2)
        try {
          if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(text)
        } catch {
          /* 复制失败就靠控制台 */
        }
        console.log('[dsh-wechat-typeset] probe v2 =', report)
        setDone(true)
        setTimeout(() => setDone(false), 4000)
      }

      return React.createElement(
        'button',
        {
          type: 'button',
          onClick: probe,
          title: done ? '诊断 v2 已复制，粘给 Agent' : '导入到公众号排版（验证 v2：点一下复制诊断）',
          style: {
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            width: 24,
            height: 24,
            padding: 0,
            border: 0,
            background: 'transparent',
            color: 'inherit',
            opacity: done ? 1 : 0.72,
            cursor: 'pointer',
            fontSize: 12,
            lineHeight: 1,
            borderRadius: 6,
          },
        },
        done ? '✓' : '排',
      )
    }

'''

s = s[:start] + new + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("probe v2 written:", len(s), "chars")
