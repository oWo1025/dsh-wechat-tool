# -*- coding: utf-8 -*-
"""最小验证：在消息按钮排注册一个临时按钮，点击后把诊断信息复制到剪贴板。"""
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


# 1) 抓一份 ctx 给探针用
sub(
    "    /** 宿主 layout 服务：用来把面板关掉、回到对话。 */\n    let layoutApi = null",
    "    /** 宿主 layout 服务：用来把面板关掉、回到对话。 */\n    let layoutApi = null\n\n"
    "    /** 验证用：保存 apply 时的 ctx，供消息按钮探针读取服务。 */\n"
    "    let spikeCtx = null",
    "spike-ctx",
)

# 2) 探针组件
sub(
    "    // ---------------------------------------------------------------- 注册",
    """    /** ------------------------------------------------------------------
     * 探针：只用于验证「消息按钮排能不能读到该条消息的正文」。
     * 点击后把能拿到的信息复制到剪贴板，由用户粘给 Agent。
     * 验证通过后这段会被替换成真正的「导入到公众号排版」。
     * ------------------------------------------------------------------ */
    function ActionProbe(props) {
      const [done, setDone] = React.useState(false)

      const probe = async () => {
        const report = { at: new Date().toISOString(), props: {}, services: {}, found: null, error: null }
        try {
          const keys = props ? Object.keys(props) : []
          report.props = { keys, messageId: props && props.messageId ? String(props.messageId).slice(0, 80) : null }

          const tryService = (name) => {
            try {
              if (!spikeCtx || typeof spikeCtx.get !== 'function') return 'no-ctx.get'
              const svc = spikeCtx.get(name)
              if (svc === undefined) return 'undefined'
              return { keys: Object.keys(svc).slice(0, 24) }
            } catch (error) {
              return 'ERR: ' + String((error && error.message) || error).slice(0, 120)
            }
          }
          for (const name of ['sessions', 'uiConversation', 'conversation', 'storage']) {
            report.services[name] = tryService(name)
          }

          // 尝试从 sessions 快照里按 messageId 找节点
          let snapshot = null
          try {
            const sessions = spikeCtx && spikeCtx.get ? spikeCtx.get('sessions') : undefined
            if (sessions && typeof sessions.getSnapshot === 'function') snapshot = sessions.getSnapshot()
          } catch (error) {
            report.error = 'getSnapshot: ' + String((error && error.message) || error).slice(0, 120)
          }
          if (snapshot) {
            report.services.snapshotKeys = Object.keys(snapshot).slice(0, 24)
            const id = report.props.messageId
            const walk = (value, depth, path) => {
              if (foundReport || depth > 6 || value === null || typeof value !== 'object') return
              if (Array.isArray(value)) {
                for (let i = 0; i < Math.min(value.length, 400); i += 1) walk(value[i], depth + 1, `${path}[${i}]`)
                return
              }
              if (typeof value.messageId === 'string' && id && value.messageId === id) {
                foundReport = {
                  path,
                  keys: Object.keys(value).slice(0, 24),
                  kind: value.kind || null,
                  seq: value.seq ?? null,
                  textSample: pickText(value),
                }
                return
              }
              for (const key of Object.keys(value).slice(0, 40)) walk(value[key], depth + 1, `${path}.${key}`)
            }
            let foundReport = null
            const pickText = (node) => {
              const candidates = []
              if (typeof node.text === 'string') candidates.push(node.text)
              if (Array.isArray(node.blocks)) {
                for (const block of node.blocks) if (block && typeof block.text === 'string') candidates.push(block.text)
              }
              if (node.data && Array.isArray(node.data.blocks)) {
                for (const block of node.data.blocks) if (block && typeof block.text === 'string') candidates.push(block.text)
              }
              const joined = candidates.join('\\n').trim()
              return joined ? { chars: joined.length, head: joined.slice(0, 160) } : null
            }
            walk(snapshot, 0, 'snapshot')
            report.found = foundReport
          }
        } catch (error) {
          report.error = String((error && error.message) || error).slice(0, 200)
        }

        const text = JSON.stringify(report, null, 2)
        try {
          if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(text)
        } catch {
          /* 复制失败就靠控制台 */
        }
        console.log('[dsh-wechat-typeset] probe =', report)
        setDone(true)
        setTimeout(() => setDone(false), 4000)
      }

      return React.createElement(
        'button',
        {
          type: 'button',
          onClick: probe,
          title: done ? '诊断信息已复制，粘给 Agent 即可' : '导入到公众号排版（验证版：点击复制诊断信息）',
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

    // ---------------------------------------------------------------- 注册""",
    "probe-component",
)

# 3) 注册到消息按钮排
sub(
    "        step('layout', () => {",
    """        step('assistant-actions', () =>
          ctx.effect(() =>
            ctx.slots.register(
              { name: 'conversation.chat.assistant-actions', id: 'wx-typeset', order: 40, locale: NS },
              ActionProbe,
            ),
          ),
        )

        step('layout', () => {""",
    "register-actions",
)

# 4) apply 里保存 ctx
sub(
    "        console.info('[dsh-wechat-typeset] apply', CLIENT_BUILD)",
    "        console.info('[dsh-wechat-typeset] apply', CLIENT_BUILD)\n        spikeCtx = ctx",
    "save-ctx",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
