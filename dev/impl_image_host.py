# -*- coding: utf-8 -*-
"""B-01 第一期：本机图片托管（宿主存图 + /img 路由 + 编辑器粘贴图片）。"""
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
        assert n == 1, f"{rel}: {old[:48]!r} 命中 {n}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# ---------------------------------------------------------------- 宿主：图片存储 + 路由
patch(
    "index.js",
    [
        (
            "import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs'",
            "import { createHash } from 'node:crypto'\n"
            "import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs'",
        ),
        (
            "  if (pathname === `${ROUTE_PATH}/state`) {",
            """  // 本机图片托管：粘贴/拖入的图片存到 state 同级 images/，正文里用 /img/<hash>.<ext> 引用。
  // 只做「预览可见」，不代替公众号素材库——复制到公众号仍要用户自己上传。
  if (pathname.startsWith(`${ROUTE_PATH}/img/`) && (req.method === 'GET' || req.method === 'HEAD')) {
    const name = decodeURIComponent(pathname.slice(`${ROUTE_PATH}/img/`.length))
    if (!/^[a-f0-9]{16,64}\\.(png|jpg|gif|webp)$/i.test(name)) {
      sendJson(res, 400, { ok: false, error: 'bad-name' })
      return
    }
    const imgDir = join(dirname(file), 'images')
    try {
      const buf = readFileSync(join(imgDir, name))
      const type =
        name.endsWith('.png') ? 'image/png'
        : name.endsWith('.gif') ? 'image/gif'
        : name.endsWith('.webp') ? 'image/webp'
        : 'image/jpeg'
      res.writeHead(200, {
        'content-type': type,
        'content-length': buf.length,
        'cache-control': 'public, max-age=31536000, immutable',
        'x-content-type-options': 'nosniff',
      })
      res.end(req.method === 'HEAD' ? undefined : buf)
    } catch {
      sendJson(res, 404, { ok: false, error: 'not-found' })
    }
    return
  }

  if (pathname === `${ROUTE_PATH}/image` && req.method === 'POST') {
    try {
      const text = await readBody(req, 8 * 1024 * 1024)
      const payload = JSON.parse(text || '{}')
      const dataUrl = typeof payload?.dataUrl === 'string' ? payload.dataUrl : ''
      const m = /^data:image\\/(png|jpeg|jpg|gif|webp);base64,([A-Za-z0-9+/=]+)$/.exec(dataUrl)
      if (!m) {
        sendJson(res, 400, { ok: false, error: 'bad-image' })
        return
      }
      const ext = m[1] === 'jpeg' ? 'jpg' : m[1]
      const buf = Buffer.from(m[2], 'base64')
      if (buf.length === 0 || buf.length > 3 * 1024 * 1024) {
        sendJson(res, 413, { ok: false, error: 'too-large', limit: 3 * 1024 * 1024 })
        return
      }
      // 头字节校验：不接受伪装成图片的其它内容
      const magic =
        ext === 'png' ? buf[0] === 0x89 && buf[1] === 0x50
        : ext === 'jpg' ? buf[0] === 0xff && buf[1] === 0xd8
        : ext === 'gif' ? buf.slice(0, 3).toString('ascii') === 'GIF'
        : buf.slice(8, 12).toString('ascii') === 'WEBP'
      if (!magic) {
        sendJson(res, 400, { ok: false, error: 'bad-image' })
        return
      }
      const imgDir = join(dirname(file), 'images')
      mkdirSync(imgDir, { recursive: true })
      const hash = createHash('sha256').update(buf).digest('hex').slice(0, 32)
      const filename = `${hash}.${ext}`
      const target = join(imgDir, filename)
      if (!existsSync(target)) writeFileSync(target, buf)
      sendJson(res, 200, { ok: true, value: { url: `${ROUTE_PATH}/img/${filename}`, bytes: buf.length } })
    } catch (error) {
      sendJson(res, 500, { ok: false, error: 'image-failed', detail: String(error?.message || error).slice(0, 120) })
    }
    return
  }

  if (pathname === `${ROUTE_PATH}/state`) {""",
        ),
    ],
)

# ---------------------------------------------------------------- 客户端：粘贴图片
p = os.path.join(ROOT, "src", "shell.js")
s = open(p, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: {n}"
    s = s.replace(old, new)
    print("ok", label)


sub(
    """              onChange: (event) => {
                commit(event.target.value)
                setOnboarded(true)
              },""",
    """              onPaste: handlePasteImage,
              onChange: (event) => {
                commit(event.target.value)
                setOnboarded(true)
              },""",
    "textarea-paste",
)

sub(
    "      const removeStyle = (id) => {",
    """      /** 粘贴图片：上传到宿主 images/，正文里插入本地地址（预览可见，发布前需上传素材库） */
      const handlePasteImage = (event) => {
        const items = event.clipboardData && event.clipboardData.items
        if (!items) return
        for (const item of items) {
          if (!item.type || item.type.indexOf('image/') !== 0) continue
          const blob = item.getAsFile()
          if (!blob) continue
          event.preventDefault()
          if (blob.size > 3 * 1024 * 1024) {
            flash(t('imageTooLarge'))
            return
          }
          const reader = new FileReader()
          reader.onload = async () => {
            try {
              const res = await fetch(`${ROUTE}/image`, {
                method: 'POST',
                headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
                body: JSON.stringify({ dataUrl: String(reader.result || '') }),
              })
              if (!res.ok) {
                flash(t('imageFailed'))
                return
              }
              const payload = await res.json()
              const url = payload && payload.value && payload.value.url
              if (!url) {
                flash(t('imageFailed'))
                return
              }
              const ta = taRef.current
              const at = ta ? ta.selectionStart : markdown.length
              insertSnippet({ md: `![](${url})`, caret: at })
              flash(t('imageStored'))
            } catch {
              flash(t('imageFailed'))
            }
          }
          reader.readAsDataURL(blob)
          return
        }
      }

      const removeStyle = (id) => {""",
    "paste-handler",
)

# 文案
sub(
    "        conflictWarn: '另一处已修改过，已用当前内容覆盖',",
    "        conflictWarn: '另一处已修改过，已用当前内容覆盖',\n"
    "        imageStored: '图片已存入本机（预览可见）；复制到公众号前仍需上传素材库',\n"
    "        imageTooLarge: '图片超过 3 MB，未存入',\n"
    "        imageFailed: '图片存入失败',",
)
sub(
    "        conflictWarn: 'Another window saved first — your current content overwrote it',",
    "        conflictWarn: 'Another window saved first — your current content overwrote it',\n"
    "        imageStored: 'Image saved locally (preview only); upload it to the WeChat media library before publishing',\n"
    "        imageTooLarge: 'Image is larger than 3 MB',\n"
    "        imageFailed: 'Failed to store the image',",
)

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
