# -*- coding: utf-8 -*-
"""A 批次（二）：/state 乐观并发（rev + 409），避免两个窗口静默互相覆盖。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, f"{rel}: {old[:50]!r} 命中 {n}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# ---------------------------------------------------------------- 宿主
patch(
    "index.js",
    [
        (
            """  return {
    version: 1,
    prefs: {""",
            """  return {
    version: 1,
    // 乐观并发版本号：每次写盘自增，客户端带 baseRev 回来比对
    rev: typeof src.rev === 'number' && Number.isFinite(src.rev) ? Math.max(0, Math.trunc(src.rev)) : 0,
    prefs: {""",
        ),
        (
            """      if (req.method === 'POST' || req.method === 'PUT') {
        const text = await readBody(req)""",
            """      if (req.method === 'POST' || req.method === 'PUT') {
        const current = readState(file)
        const text = await readBody(req)""",
        ),
    ],
)

# POST 分支：冲突检测 + rev 自增
p = os.path.join(ROOT, "index.js")
s = open(p, encoding="utf-8").read()
marker = "        const next = normalizeState(JSON.parse(text || '{}'))"
assert s.count(marker) == 1, s.count(marker)
s = s.replace(
    marker,
    """        let parsed
        try {
          parsed = JSON.parse(text || '{}')
        } catch {
          sendJson(res, 400, { ok: false, error: 'bad-json' })
          return
        }
        // 带了 baseRev 且与磁盘不一致 → 409，让客户端自己决定（重读或重试）
        if (current && typeof parsed?.baseRev === 'number' && parsed.baseRev !== current.rev) {
          sendJson(res, 409, { ok: false, error: 'conflict', value: current })
          return
        }
        const next = normalizeState(parsed)
        next.rev = (current && typeof current.rev === 'number' ? current.rev : 0) + 1""",
)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok index.js POST 分支")

# ---------------------------------------------------------------- 客户端
patch(
    "src/shell.js",
    [
        (
            """    let saveTimer = 0
    let pendingSnapshot = null
    let pendingSince = 0""",
            """    let saveTimer = 0
    let pendingSnapshot = null
    let pendingSince = 0
    /** 最近一次读到的服务端版本号，用于乐观并发（见 /state 的 baseRev） */
    let stateRev = null""",
        ),
        (
            """    function postState(snapshot, keepalive) {
      return fetch(`${ROUTE}/state`, {
        method: 'POST',
        headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
        body: JSON.stringify(snapshot),
        keepalive: !!keepalive,
      })
        .then((response) => !!response && response.ok)
        .catch(() => false)
    }""",
            """    function postState(snapshot, keepalive) {
      const body = stateRev === null ? snapshot : { ...snapshot, baseRev: stateRev }
      return fetch(`${ROUTE}/state`, {
        method: 'POST',
        headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
        body: JSON.stringify(body),
        keepalive: !!keepalive,
      })
        .then(async (response) => {
          if (response && response.status === 409) {
            const payload = await response.json().catch(() => null)
            const value = payload && payload.value
            if (value && typeof value.rev === 'number') stateRev = value.rev
            return { ok: false, conflict: true }
          }
          if (!response || !response.ok) return { ok: false }
          const payload = await response.json().catch(() => null)
          const value = payload && payload.value
          if (value && typeof value.rev === 'number') stateRev = value.rev
          return { ok: true }
        })
        .catch(() => ({ ok: false }))
    }""",
        ),
    ],
)

# saveStateSoon 的 resolve 值从 boolean 变成对象
p = os.path.join(ROOT, "src", "shell.js")
s = open(p, encoding="utf-8").read()
s = s.replace(
    """          if (!snap) {
            resolve(true)
            return
          }
          postState(snap, false).then(resolve)""",
    """          if (!snap) {
            resolve({ ok: true })
            return
          }
          postState(snap, false).then(resolve)""",
)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok saveStateSoon 返回值")

# 保存 effect：处理冲突 + 记录 rev
patch(
    "src/shell.js",
    [
        (
            """        setSaveState('saving')
        saveStateSoon({
          version: 1,
          prefs: { template: look ? look.id : '', size, palette: paletteId, onboarded },
          doc: { title: '', markdown, updatedAt: Date.now() },
        }).then((ok) => setSaveState(ok ? 'saved' : 'failed'))""",
            """        setSaveState('saving')
        const snapshot = {
          version: 1,
          prefs: { template: look ? look.id : '', size, palette: paletteId, onboarded },
          doc: { title: '', markdown, updatedAt: Date.now() },
        }
        saveStateSoon(snapshot).then((result) => {
          if (result && result.conflict) {
            // 另一处先写过：提示一句，然后用最新 rev 重试一次（以当前编辑内容为准）
            flash(t('conflictWarn'))
            saveStateSoon(snapshot).then((retry) => setSaveState(retry && retry.ok ? 'saved' : 'failed'))
            return
          }
          setSaveState(result && result.ok ? 'saved' : 'failed')
        })""",
        ),
    ],
)

# 读到 state 时记录 rev
patch(
    "src/shell.js",
    [
        (
            """          if (!state) return
          if (state) {
            const prefs = state.prefs || {}""",
            """          if (!state) return
          if (state) {
            if (typeof state.rev === 'number') stateRev = state.rev
            const prefs = state.prefs || {}""",
        ),
    ],
)

# 文案
patch(
    "src/shell.js",
    [
        (
            "        quotaFull: '存储已满，改动未保存',",
            "        quotaFull: '存储已满，改动未保存',\n        conflictWarn: '另一处已修改过，已用当前内容覆盖',",
        ),
        (
            "        quotaFull: 'Storage full — changes not saved',",
            "        quotaFull: 'Storage full — changes not saved',\n        conflictWarn: 'Another window saved first — your current content overwrote it',",
        ),
    ],
)
