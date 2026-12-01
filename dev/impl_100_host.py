# -*- coding: utf-8 -*-
"""宿主鉴权：跨站 Origin 拒绝 + 写操作要求自定义头。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\index.js"
h = open(P, encoding="utf-8").read()

GUARD = r'''
/**
 * 基本防护：拒绝跨站 Origin，写操作要求自定义头。
 * 跨站的普通表单发不出自定义头，浏览器又会带上 Origin，挡住这两类就够本地场景。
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
h = h.replace(anchor, GUARD + anchor)

old = "    if (pathname === `${ROUTE_PATH}/hello` && req.method === 'POST') {"
assert h.count(old) == 1
h = h.replace(
    old,
    "    if (!isTrusted(req)) {\n"
    "      sendJson(res, 403, { ok: false, error: 'forbidden' })\n"
    "      return\n"
    "    }\n\n" + old,
)

open(P, "w", encoding="utf-8", newline="\n").write(h)
print("index.js patched:", len(h), "chars")
