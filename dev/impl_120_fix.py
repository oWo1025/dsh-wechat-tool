# -*- coding: utf-8 -*-
"""0.12.0：修复冷启动丢侧边栏（inject 等待 + 看门狗）；文风行距 2px。"""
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


# ---------------------------------------------------------------- 1. 行距 2px
sub(
    ".wt-style-actions{display:flex;flex-direction:column;align-items:stretch;gap:4px;margin-bottom:8px}",
    ".wt-style-actions{display:flex;flex-direction:column;align-items:stretch;gap:2px;margin-bottom:8px}",
    "gap-2px",
)

# ---------------------------------------------------------------- 2. 注册改为 inject 等待
sub(
    """        step('sidebar', () =>
          ctx.effect(() =>
            ctx.slots.register(
              { name: 'sidebar.panellist', id: PANEL_ID, order: 6, label: () => '公众号排版', locale: NS },
              (owner) => h(PanelIcon, { size: (owner && owner.size) || 16 }),
            ),
          ),
        )

        step('panel', () =>
          ctx.effect(() => ctx.slots.register({ name: 'main', key: PANEL_ID, locale: NS }, Workbench)),
        )

        step('assistant-actions', () =>
          ctx.effect(() =>
            ctx.slots.register(
              { name: 'conversation.chat.assistant-actions', id: 'wx-typeset', order: 40, locale: NS },
              AssistantImportAction,
            ),
          ),
        )""",
    """        // 冷启动时宿主的插槽可能还没声明，直接 register 会抛错且不再重试。
        // slots.inject(name, cb) 会等该插槽就绪后再执行 cb —— dsh-context 也是这么写的。
        const registerInto = (name, options, component) =>
          ctx.effect(() =>
            ctx.slots.inject(name, () => {
              try {
                return ctx.slots.register(options, component)
              } catch (error) {
                console.error(`[dsh-wechat-typeset] 注册 ${name} 失败：`, error)
                return () => {}
              }
            }),
          )

        step('sidebar', () =>
          registerInto(
            'sidebar.panellist',
            { name: 'sidebar.panellist', id: PANEL_ID, order: 6, label: () => '公众号排版', locale: NS },
            (owner) => h(PanelIcon, { size: (owner && owner.size) || 16 }),
          ),
        )

        step('panel', () =>
          registerInto('main', { name: 'main', key: PANEL_ID, locale: NS }, Workbench),
        )

        step('assistant-actions', () =>
          registerInto(
            'conversation.chat.assistant-actions',
            { name: 'conversation.chat.assistant-actions', id: 'wx-typeset', order: 40, locale: NS },
            AssistantImportAction,
          ),
        )""",
    "inject",
)

# ---------------------------------------------------------------- 3. 看门狗：注册没生效就补一次
sub(
    """        step('layout', () => {
          layoutApi = ctx.layout || null
        })""",
    """        step('layout', () => {
          layoutApi = ctx.layout || null
        })

        // 看门狗：冷启动时插槽可能晚于 apply 就绪，检查行是否真的挂上，没挂上就补注册。
        step('watchdog', () => {
          const hasEntry = (slotName, id) => {
            try {
              const list = ctx.slots.entries(slotName)
              if (!Array.isArray(list)) return true
              return list.some((entry) => {
                const options = (entry && entry.options) || entry
                return options && (options.id === id || options.key === id)
              })
            } catch {
              return true
            }
          }
          const check = (attempt) => {
            const ok = hasEntry('sidebar.panellist', PANEL_ID)
            if (!ok) {
              console.warn(`[dsh-wechat-typeset] 侧边栏行未挂上，第 ${attempt} 次补注册`)
              try {
                ctx.slots.register(
                  { name: 'sidebar.panellist', id: PANEL_ID, order: 6, label: () => '公众号排版', locale: NS },
                  (owner) => h(PanelIcon, { size: (owner && owner.size) || 16 }),
                )
              } catch (error) {
                console.error('[dsh-wechat-typeset] 补注册失败：', error)
              }
            }
            if (attempt < 3) setTimeout(() => check(attempt + 1), 1500)
          }
          setTimeout(() => check(1), 800)
        })""",
    "watchdog",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
