# -*- coding: utf-8 -*-
"""修复：smoke 假 ctx 补 inject/entries；客户端在无 inject 时回退直接注册。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SHELL = r"E:\dsh\wechat-typeset\src\shell.js"
SMOKE = r"E:\dsh\wechat-typeset\dev\smoke.cjs"

# ---------- 1. 客户端：没有 inject 时回退
s = open(SHELL, encoding="utf-8").read()
old = """        const registerInto = (name, options, component) =>
          ctx.effect(() =>
            ctx.slots.inject(name, () => {
              try {
                return ctx.slots.register(options, component)
              } catch (error) {
                console.error(`[dsh-wechat-typeset] 注册 ${name} 失败：`, error)
                return () => {}
              }
            }),
          )"""
new = """        const registerInto = (name, options, component) => {
          const register = () => {
            try {
              return ctx.slots.register(options, component)
            } catch (error) {
              console.error(`[dsh-wechat-typeset] 注册 ${name} 失败：`, error)
              return () => {}
            }
          }
          return ctx.effect(() => {
            // inject 会等插槽就绪再执行；宿主没有这个 API 时退回直接注册
            if (typeof ctx.slots.inject === 'function') {
              try {
                return ctx.slots.inject(name, register)
              } catch {
                return register()
              }
            }
            return register()
          })
        }"""
assert s.count(old) == 1
s = s.replace(old, new)
open(SHELL, "w", encoding="utf-8", newline="\n").write(s)
print("ok shell fallback")

# ---------- 2. smoke：假 ctx 支持 inject / entries
t = open(SMOKE, encoding="utf-8").read()
old_ctx = "  slots: { register: (options, component) => (registrations.push({ options, component }), () => {}) },"
new_ctx = """  slots: {
    register: (options, component) => (registrations.push({ options, component }), () => {}),
    // 与宿主一致：插槽就绪后立刻执行回调
    inject: (_name, callback) => callback(),
    entries: (name) => registrations.filter((item) => item.options.name === name),
  },"""
assert t.count(old_ctx) == 1
t = t.replace(old_ctx, new_ctx)
open(SMOKE, "w", encoding="utf-8", newline="\n").write(t)
print("ok smoke ctx")
