# -*- coding: utf-8 -*-
"""B-01 第二期（宿主）：图片列表、删除、打开图片目录。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\index.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: {n}"
    s = s.replace(old, new)
    print("ok", label)


# 1) 引入 execFile 与 statSync/rmSync
sub(
    "import { createHash } from 'node:crypto'\nimport { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs'",
    "import { execFile } from 'node:child_process'\nimport { createHash } from 'node:crypto'\n"
    "import { existsSync, mkdirSync, readdirSync, readFileSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs'",
    "imports",
)

# 2) 在 /image 路由前插入列表/删除/打开目录三个端点
sub(
    "  if (pathname === `${ROUTE_PATH}/image` && req.method === 'POST') {",
    """  // 已存图片列表（名称 / 大小 / 时间 / 访问地址）
  if (pathname === `${ROUTE_PATH}/images` && (req.method === 'GET' || req.method === 'HEAD')) {
    const imgDir = join(dirname(file), 'images')
    let names = []
    try {
      names = readdirSync(imgDir).filter((n) => /^[a-f0-9]{16,64}\\.(png|jpg|gif|webp)$/i.test(n))
    } catch {
      names = []
    }
    const items = names
      .map((n) => {
        try {
          const st = statSync(join(imgDir, n))
          return { name: n, bytes: st.size, at: st.mtimeMs, url: `${ROUTE_PATH}/img/${n}` }
        } catch {
          return null
        }
      })
      .filter(Boolean)
      .sort((a, b) => b.at - a.at)
    sendJson(res, 200, { ok: true, value: { dir: imgDir, total: items.reduce((n, i) => n + i.bytes, 0), items } })
    return
  }

  // 删除一张已存图片
  if (pathname === `${ROUTE_PATH}/images/delete` && req.method === 'POST') {
    try {
      const text = await readBody(req, 64 * 1024)
      const payload = JSON.parse(text || '{}')
      const name = typeof payload?.name === 'string' ? payload.name : ''
      if (!/^[a-f0-9]{16,64}\\.(png|jpg|gif|webp)$/i.test(name)) {
        sendJson(res, 400, { ok: false, error: 'bad-name' })
        return
      }
      rmSync(join(dirname(file), 'images', name), { force: true })
      sendJson(res, 200, { ok: true })
    } catch (error) {
      sendJson(res, 500, { ok: false, error: 'delete-failed', detail: String(error?.message || error).slice(0, 120) })
    }
    return
  }

  // 在资源管理器里打开图片目录（只打开固定路径，不接受用户传入路径）
  if (pathname === `${ROUTE_PATH}/images/open` && req.method === 'POST') {
    const imgDir = join(dirname(file), 'images')
    try {
      mkdirSync(imgDir, { recursive: true })
      // Windows 用 explorer，macOS 用 open，Linux 用 xdg-open
      const cmd = process.platform === 'win32' ? 'explorer' : process.platform === 'darwin' ? 'open' : 'xdg-open'
      execFile(cmd, [imgDir], () => {})
      sendJson(res, 200, { ok: true, value: { dir: imgDir } })
    } catch (error) {
      sendJson(res, 500, { ok: false, error: 'open-failed', detail: String(error?.message || error).slice(0, 120) })
    }
    return
  }

  if (pathname === `${ROUTE_PATH}/image` && req.method === 'POST') {""",
    "image-routes",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("host ->", len(s))
