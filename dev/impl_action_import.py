# -*- coding: utf-8 -*-
"""把探针换成正式的「导入到公众号排版」按钮。"""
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


# 1) 模块级总线：按钮写完 state 后通知面板（同页内存事件，不依赖宿主）
sub(
    "    /** 验证用：保存 apply 时的 ctx，供消息按钮探针读取服务。 */\n    let spikeCtx = null",
    "    /** 消息按钮与工作台之间的内存事件总线（同页模块，不依赖宿主）。 */\n"
    "    const bus = {\n"
    "      listeners: new Set(),\n"
    "      on(fn) {\n"
    "        this.listeners.add(fn)\n"
    "        return () => this.listeners.delete(fn)\n"
    "      },\n"
    "      emit(payload) {\n"
    "        for (const fn of this.listeners) {\n"
    "          try {\n"
    "            fn(payload)\n"
    "          } catch (error) {\n"
    "            console.error('[dsh-wechat-typeset] 总线回调失败：', error)\n"
    "          }\n"
    "        }\n"
    "      },\n"
    "    }",
    "bus",
)

# 2) 换掉探针组件
start = s.index("    /** ------------------------------------------------------------------")
end = s.index("    // ---------------------------------------------------------------- 注册")
new = '''    /** ---------------------------------------------------------------
     * 每条助手消息底部的「导入到公众号排版」按钮。
     * 插槽把 useChat 递进来了：按 messageId 找到该节点，把 blocks 拼回 Markdown。
     * --------------------------------------------------------------- */
    function blocksToMarkdown(blocks) {
      const out = []
      const walk = (list) => {
        if (!Array.isArray(list)) return
        for (const block of list) {
          if (!block || typeof block !== 'object') continue
          if (typeof block.text === 'string' && block.text.trim() && (block.kind === 'text' || block.kind === undefined)) {
            out.push(block.text.trim())
            continue
          }
          if (Array.isArray(block.blocks)) walk(block.blocks)
          else if (Array.isArray(block.items)) walk(block.items)
        }
      }
      walk(blocks)
      return out.join('\\n\\n').trim()
    }

    function findAssistantNode(root, messageId) {
      const seen = new Set()
      let hit = null
      const walk = (value, depth) => {
        if (hit || value === null || typeof value !== 'object' || depth > 7 || seen.has(value)) return
        seen.add(value)
        if (Array.isArray(value)) {
          for (let i = 0; i < Math.min(value.length, 800); i += 1) walk(value[i], depth + 1)
          return
        }
        if (typeof value.messageId === 'string' && value.messageId === messageId) {
          hit = value
          return
        }
        const keys = Object.keys(value)
        for (let i = 0; i < Math.min(keys.length, 80); i += 1) walk(value[keys[i]], depth + 1)
      }
      walk(root, 0)
      return hit
    }

    /** 把正文送进工作台：先落盘，再通过总线通知面板，最后切到面板。 */
    async function sendDraftToPanel(markdown) {
      const zh = currentLang() === 'zh'
      const text = String(markdown || '').trim()
      if (!text) {
        if (typeof window.alert === 'function') window.alert(zh ? '这条消息里没有可导入的正文' : 'No importable text in this message')
        return
      }
      let state = null
      try {
        const response = await fetch(`${ROUTE}/state`)
        const body = await response.json()
        state = body && body.ok ? body.value : null
      } catch {
        state = null
      }
      const existing = state && state.doc && typeof state.doc.markdown === 'string' ? state.doc.markdown : ''
      let next = text
      if (existing.trim() && typeof window.confirm === 'function') {
        const replace = window.confirm(
          zh
            ? `工作台里已有 ${existing.length} 字。\\n\\n确定 = 替换\\n取消 = 追加到末尾`
            : `The workbench already has ${existing.length} characters.\\n\\nOK = replace\\nCancel = append`,
        )
        next = replace ? text : `${existing.trimEnd()}\\n\\n${text}`
      }
      try {
        await fetch(`${ROUTE}/state`, {
          method: 'POST',
          headers: { 'content-type': 'application/json' },
          body: JSON.stringify({
            version: 1,
            prefs: (state && state.prefs) || {},
            doc: { title: '', markdown: next, updatedAt: Date.now() },
          }),
        })
      } catch (error) {
        console.error('[dsh-wechat-typeset] 写入失败：', error)
      }
      bus.emit({ markdown: next })
      try {
        if (layoutApi && typeof layoutApi.selectPanel === 'function') layoutApi.selectPanel(PANEL_ID)
      } catch (error) {
        console.error('[dsh-wechat-typeset] 打开工作台失败：', error)
      }
    }

    function AssistantImportAction(props) {
      const [done, setDone] = React.useState(false)
      const chatSnap = typeof props.useChat === 'function' ? props.useChat((state) => state) : null
      const messageId = props && props.messageId ? String(props.messageId) : ''

      const onClick = async () => {
        const node = chatSnap && messageId ? findAssistantNode(chatSnap, messageId) : null
        const markdown = node ? blocksToMarkdown(node.blocks) : ''
        await sendDraftToPanel(markdown)
        setDone(true)
        setTimeout(() => setDone(false), 2200)
      }

      return React.createElement(
        'button',
        {
          type: 'button',
          onClick,
          title: done ? '已送到公众号排版' : '导入到公众号排版',
          'aria-label': '导入到公众号排版',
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
            opacity: 0.75,
            cursor: 'pointer',
            borderRadius: 6,
          },
        },
        React.createElement(
          'svg',
          {
            width: 16,
            height: 16,
            viewBox: '0 0 24 24',
            fill: 'none',
            stroke: 'currentColor',
            strokeWidth: 1.7,
            strokeLinecap: 'round',
            strokeLinejoin: 'round',
            'aria-hidden': 'true',
          },
          React.createElement('rect', { x: 3.8, y: 2.8, width: 11.4, height: 18.4, rx: 2.4 }),
          React.createElement('path', { d: 'M6.6 7.4h5.4M6.6 10.6h5.4M6.6 13.8h3' }),
          React.createElement('path', { d: 'M17.2 9.2l2.3 2.3-4.7 4.7-2.5.4.4-2.5z' }),
        ),
      )
    }

'''
s = s[:start] + new + s[end:]

# 3) 注册名换成正式按钮
sub("              ActionProbe,", "              AssistantImportAction,", "register-component")

# 4) 删掉 spikeCtx 的赋值
sub("        console.info('[dsh-wechat-typeset] apply', CLIENT_BUILD)\n        spikeCtx = ctx",
    "        console.info('[dsh-wechat-typeset] apply', CLIENT_BUILD)", "drop-spike-ctx")

# 5) 工作台订阅总线
sub(
    "      useEffect(() => {\n        let alive = true\n        loadState().then((state) => {",
    "      // 来自消息按钮的稿子：按钮已经把内容写进宿主，这里只管切到内存\n"
    "      useEffect(\n"
    "        () =>\n"
    "          bus.on((payload) => {\n"
    "            if (payload && typeof payload.markdown === 'string') {\n"
    "              setMarkdown(payload.markdown)\n"
    "              setOnboarded(true)\n"
    "            }\n"
    "          }),\n"
    "        [],\n"
    "      )\n\n"
    "      useEffect(() => {\n        let alive = true\n        loadState().then((state) => {",
    "workbench-bus",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
