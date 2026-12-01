# -*- coding: utf-8 -*-
"""0.20.0 第三批（宿主半区）：回环地址校验 + /fetch 收口（禁重定向、body 超时、硬上限）。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\index.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    assert s.count(old) == 1, f"{label}: {s.count(old)}"
    s = s.replace(old, new)
    print("ok", label)


# 1) 只接受回环 Host（挡住 DNS rebinding 与外部代理访问）
sub(
    "function isTrusted(req) {\n  const origin = req.headers.origin || req.headers.referer",
    "function isTrusted(req) {\n"
    "  // 只服务本机：Host 必须是回环地址，否则 DNS rebinding 就能绕过 Origin==Host 的比较\n"
    "  const hostHeader = String(req.headers.host || '')\n"
    "  if (!/^(127\\.0\\.0\\.1|localhost|\\[::1\\])(:\\d+)?$/i.test(hostHeader)) return false\n"
    "  const origin = req.headers.origin || req.headers.referer",
    "loopback",
)

# 2) /fetch：禁跟随重定向 + body 也受超时保护
sub(
    "          signal: controller.signal,",
    "          signal: controller.signal,\n          redirect: 'manual',",
    "no-redirect",
)

sub(
    "        }).finally(() => clearTimeout(timer))\n        if (!response.ok) {",
    "        })\n"
    "        if (response.status >= 300 && response.status < 400) {\n"
    "          clearTimeout(timer)\n"
    "          sendJson(res, 502, { ok: false, error: 'redirect-not-allowed', message: '链接跳到了别处，已拒绝继续抓取' })\n"
    "          return\n"
    "        }\n"
    "        if (!response.ok) {",
    "redirect-check",
)

sub(
    "        const html = (await response.text()).slice(0, 3_000_000)",
    "        // 读 body 也要有上限和超时：先整包 text() 再截断会被超大响应打爆宿主内存\n"
    "        const buffer = await response.arrayBuffer()\n"
    "        clearTimeout(timer)\n"
    "        const html = new TextDecoder('utf-8').decode(buffer.slice(0, 3_000_000))",
    "body-cap",
)

sub(
    "        if (!response.ok) {\n          sendJson(res, 502, { ok: false, error: 'fetch-failed', message: `HTTP ${response.status}` })",
    "        if (!response.ok) {\n          clearTimeout(timer)\n          sendJson(res, 502, { ok: false, error: 'fetch-failed', message: `HTTP ${response.status}` })",
    "clear-on-error",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("index.js ->", len(s))
