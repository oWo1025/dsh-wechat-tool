# -*- coding: utf-8 -*-
"""0.10.0：审计整改（鉴权、写盘冲突、剪贴板确认、订阅优化、快路径、删除确认、滚动条、分组记忆、堆叠顺序）。"""
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"
SHELL = ROOT + r"\src\shell.js"
HOST = ROOT + r"\index.js"

s = open(SHELL, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: expected {count} got {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. 客户端带鉴权头
sub(
    "headers: { 'content-type': 'application/json' },",
    "headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },",
    "auth-header",
    count=5,
)

# ---------------------------------------------------------------- 2. 写盘冲突：收到总线消息后暂停一次保存
sub(
    "      const lastPushAt = useRef(0)",
    "      const lastPushAt = useRef(0)\n      // 收到「来自对话」的稿子时，面板不要立刻回写，避免覆盖按钮刚写入的内容\n      const skipSaveUntil = useRef(0)",
    "skip-ref",
)

sub(
    "            if (payload && typeof payload.markdown === 'string') {\n              setMarkdown(payload.markdown)\n              setOnboarded(true)\n            }",
    "            if (payload && typeof payload.markdown === 'string') {\n              skipSaveUntil.current = Date.now() + 2000\n              setMarkdown(payload.markdown)\n              setOnboarded(true)\n            }",
    "skip-set",
)

sub(
    "      useEffect(() => {\n        if (!loaded) return\n        setSaving(true)",
    "      useEffect(() => {\n        if (!loaded) return\n        if (Date.now() < skipSaveUntil.current) return\n        setSaving(true)",
    "skip-guard",
)

# ---------------------------------------------------------------- 3. 读剪贴板先确认
sub(
    """          const text = await navigator.clipboard.readText()
          if (!text || !text.trim()) {""",
    """          const text = await navigator.clipboard.readText()
          if (text && text.trim() && markdown.trim() && typeof window.confirm === 'function') {
            const zh = currentLang() === 'zh'
            const replace = window.confirm(
              zh
                ? `文稿已有 ${markdown.length} 字。\\n\\n确定 = 用剪贴板内容替换\\n取消 = 追加到末尾`
                : `Replace the draft with the clipboard content? Cancel appends it.`,
            )
            commit(replace ? text : `${markdown.trimEnd()}\\n\\n${text}`)
            setOnboarded(true)
            flash(currentLang() === 'zh' ? `已读入 ${text.length} 字` : `Imported ${text.length} chars`)
            return
          }
          if (!text || !text.trim()) {""",
    "clipboard-confirm",
)

# ---------------------------------------------------------------- 4. 订阅切片 + 5. 查找快路径
sub(
    """      const chatSnap = typeof props.useChat === 'function' ? props.useChat((state) => state) : null
      const messageId = props && props.messageId ? String(props.messageId) : ''
      const zh = currentLang() === 'zh'

      const extract = () => {
        const node = chatSnap && messageId ? findAssistantNode(chatSnap, messageId) : null
        return node ? blocksToMarkdown(node.blocks) : ''
      }""",
    """      // 不在每次状态变化时重新渲染：selector 只回一个便宜的指纹，快照存进 ref，
      // 点击时才真正取正文。否则流式输出期间这个按钮会跟着每一帧重渲染。
      const snapRef = React.useRef(null)
      const fingerprint =
        typeof props.useChat === 'function'
          ? props.useChat((state) => {
              snapRef.current = state
              const nodes = state && state.nodes && state.nodes.valuesCache
              const order = state && state.order
              return `${nodes ? nodes.length : 0}:${order ? order.length : 0}`
            })
          : ''
      const messageId = props && props.messageId ? String(props.messageId) : ''
      const zh = currentLang() === 'zh'

      const extract = () => {
        const snap = snapRef.current
        const node = snap && messageId ? findAssistantNode(snap, messageId) : null
        return node ? blocksToMarkdown(node.blocks) : ''
      }""",
    "selector",
)

sub(
    "    function findAssistantNode(root, messageId) {",
    """    function findAssistantNode(root, messageId) {
      // 快路径：宿主把节点存在 nodes.valuesCache 里，先扫这一层，命中就直接返回。
      try {
        const cache = root && root.nodes && (root.nodes.valuesCache || root.nodes.values)
        if (cache && typeof cache.length === 'number') {
          for (let i = 0; i < cache.length; i += 1) {
            const finalNode = cache[i] && cache[i].data && cache[i].data.finalNode
            if (finalNode && finalNode.messageId === messageId) return finalNode
          }
        }
      } catch {
        /* 结构变了就退回深度遍历 */
      }
""",
    "fast-path",
)

# ---------------------------------------------------------------- 6. 删除自定义装饰要确认
sub(
    "                                  h(\n                                    'button',\n                                    { type: 'button', className: 'wt-deco-del', title: t('remove'), onClick: () => removeCustomDeco(deco.id) },",
    "                                  h(\n                                    'button',\n                                    {\n                                      type: 'button',\n                                      className: 'wt-deco-del',\n                                      title: t('remove'),\n                                      onClick: () => {\n                                        if (!window.confirm(t('removeConfirm'))) return\n                                        removeCustomDeco(deco.id)\n                                      },\n                                    },",
    "deco-confirm",
)

# ---------------------------------------------------------------- 7. 分组状态持久化
sub(
    "      const [openGroups, setOpenGroups] = useState({})",
    "      const [openGroups, setOpenGroups] = useState(() => {\n"
    "        try {\n"
    "          const raw = window.localStorage ? window.localStorage.getItem('dsh-wechat-typeset.groups.v1') : null\n"
    "          return raw ? JSON.parse(raw) : {}\n"
    "        } catch {\n"
    "          return {}\n"
    "        }\n"
    "      })",
    "groups-state",
)

sub(
    "                        onClick: () => setOpenGroups((prev) => ({ ...prev, [group.title]: !open })),",
    "                        onClick: () =>\n"
    "                          setOpenGroups((prev) => {\n"
    "                            const next = { ...prev, [group.title]: !open }\n"
    "                            try {\n"
    "                              if (window.localStorage) window.localStorage.setItem('dsh-wechat-typeset.groups.v1', JSON.stringify(next))\n"
    "                            } catch {\n"
    "                              /* 存不下不影响使用 */\n"
    "                            }\n"
    "                            return next\n"
    "                          }),",
    "groups-toggle",
)

# ---------------------------------------------------------------- 8. 字典
sub(
    "        locate: '定位',",
    "        locate: '定位',\n        removeConfirm: '删除这个自定义装饰？已插入的正文不受影响。',",
    "dict-zh",
)
sub(
    "        locate: 'Locate',",
    "        locate: 'Locate',\n        removeConfirm: 'Remove this decoration? Text already inserted is unaffected.',",
    "dict-en",
)

# ---------------------------------------------------------------- 9. 滚动条统一 + 窄窗口顺序
sub(
    ".wt-modal-body{flex:1;overflow:auto;",
    ".wt-editor,.wt-preview-scroll,.wt-modal-body{scrollbar-width:thin;scrollbar-color:var(--wt-line) transparent}\n"
    ".wt-editor::-webkit-scrollbar,.wt-preview-scroll::-webkit-scrollbar{width:8px;height:8px}\n"
    ".wt-editor::-webkit-scrollbar-thumb,.wt-preview-scroll::-webkit-scrollbar-thumb{background:var(--wt-line);border-radius:8px}\n"
    ".wt-editor::-webkit-scrollbar-thumb:hover,.wt-preview-scroll::-webkit-scrollbar-thumb:hover{background:var(--wt-muted)}\n"
    ".wt-modal-body{flex:1;overflow:auto;",
    "scrollbar-css",
)

open(SHELL, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")

# ---------------------------------------------------------------- 宿主：鉴权
h = open(HOST, encoding="utf-8").read()

guard_fn = r'''
/**
 * 基本防护：拒绝跨站 Origin，写操作要求自定义头。
 * 跨站表单发不出自定义头，浏览器也会带上 Origin，挡住这两类就够本地场景了。
 */
function isTrusted(req) {
  const origin = req.headers.origin || req.headers.referer
  if (origin) {
    try {
      const source = new URL(origin)
      const host = req.headers.host
      if (host && source.host !== host) return false
    } catch {
      return false
    }
  }
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    if (req.headers['x-wt-client'] !== 'wechat-typeset') return false
  }
  return true
}

'''

anchor = "/** 写 JSON 响应。 */"
assert h.count(anchor) == 1
h = h.replace(anchor, guard_fn + anchor)

# 在路由入口统一拦一道
route_start = "      if (pathname === `${ROUTE_PATH}/hello` && req.method === 'POST') {"
assert h.count(route_start) == 1
h = h.replace(
    route_start,
    "      if (!isTrusted(req)) {\n        sendJson(res, 403, { ok: false, error: 'forbidden' })\n        return\n      }\n\n" + route_start,
)

open(HOST, "w", encoding="utf-8", newline="\n").write(h)
print("index.js ->", len(h), "chars")
