/**
 * 公众号排版 —— 宿主半区。
 *
 * 职责只有两件（P1）：
 *   1. 持有偏好与草稿（$DSH_HOME/wechat-typeset/state.json）；
 *   2. 用 ctx.webServer 注册 /dsh-wechat-tool/* 路由，给浏览器半区读、存。
 *
 * 排版本身全在浏览器半区：它只用字符串处理，不需要宿主参与。
 * 设计约束：本文件不 import 任何 @deepseek-ai/* 包，只用 Node 内置模块，
 * 这样宿主不会因为包解析不到而加载失败。
 */

import { execFile } from 'node:child_process'
import { createHash } from 'node:crypto'
import { parseDocx } from './docx.js'
import { existsSync, mkdirSync, readdirSync, readFileSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { dirname, join } from 'node:path'

/** 插件名（诊断日志里显示）。 */
export const name = 'dsh-wechat-tool'

/** 与 package.json 对齐，只用于 /health 自证。 */
const VERSION = '1.7.0'

const ROUTE_PATH = '/dsh-wechat-tool'
const BODY_LIMIT = 4 * 1024 * 1024

/** 取一个可用的日志对象；拿不到就退回 console。 */
function makeLogger(ctx) {
  try {
    const logger = typeof ctx.logger === 'function' ? ctx.logger('dsh-wechat-tool') : undefined
    if (logger && typeof logger.info === 'function') return logger
  } catch {
    /* 忽略：日志能力不该影响插件 */
  }
  return console
}

/** 状态文件：$DSH_HOME/wechat-typeset/state.json。 */
function stateFile(ctx) {
  const configured =
    ctx && ctx.config && typeof ctx.config.prefsFile === 'string' ? ctx.config.prefsFile.trim() : ''
  if (configured !== '') return configured
  const home = process.env.DSH_HOME || join(homedir(), '.dsh')
  return join(home, 'wechat-typeset', 'state.json')
}

/** 只保留认识的字段，避免浏览器把任意东西写进来。 */
function normalizeState(input) {
  const src = input && typeof input === 'object' ? input : {}
  const prefs = src.prefs && typeof src.prefs === 'object' ? src.prefs : {}
  const doc = src.doc && typeof src.doc === 'object' ? src.doc : {}
  return {
    version: 1,
    prefs: {
      theme: typeof prefs.theme === 'string' ? prefs.theme.slice(0, 40) : 'morandi',
      palette: typeof prefs.palette === 'string' ? prefs.palette.slice(0, 40) : 'fresh',
      size: typeof prefs.size === 'number' && prefs.size >= 12 && prefs.size <= 20 ? Math.round(prefs.size) : 15,
      template: typeof prefs.template === 'string' ? prefs.template.slice(0, 40) : '',
      onboarded: prefs.onboarded === true,
    },
    doc: {
      title: typeof doc.title === 'string' ? doc.title.slice(0, 200) : '',
      markdown: typeof doc.markdown === 'string' ? doc.markdown.slice(0, 400_000) : '',
      updatedAt: typeof doc.updatedAt === 'number' ? doc.updatedAt : 0,
    },
  }
}


/** 从公众号页面 HTML 里抽正文纯文本：取 js_content 区块，去标签、还原段落。 */
function extractWechatArticle(html) {
  const titleMatch = /<meta[^>]+property=["']og:title["'][^>]+content=["']([^"']*)["']/i.exec(html)
  const title = titleMatch ? decodeEntities(titleMatch[1]).trim() : ''

  const start = html.search(/id=["']js_content["']/i)
  if (start < 0) return { title, text: '', chars: 0 }
  // 从 js_content 起截一块，遇到明显的尾部标记就停
  let slice = html.slice(start, start + 1_200_000)
  const stop = slice.search(/<script|id=["']js_pc_qr_code["']|class=["']qr_code_pc/i)
  if (stop > 0) slice = slice.slice(0, stop)

  // 段落与换行标记先转成换行，再去标签
  slice = slice.replace(/<br\s*\/?>/gi, '\n')
  slice = slice.replace(/<\/(p|section|div|h[1-6]|li|blockquote)>/gi, '\n')
  slice = slice.replace(/<[^>]+>/g, '')
  let text = decodeEntities(slice)
  text = text.replace(/[ \t\u00a0]+/g, ' ')
  text = text.split('\n').map((line) => line.trim()).filter((line) => line.length > 0).join('\n\n')
  return { title, text, chars: text.length }
}

function decodeEntities(input) {
  return String(input || '')
    .replace(/&nbsp;/g, ' ')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&mdash;/g, '—')
    .replace(/&ldquo;|&rdquo;/g, '“')
    .replace(/&amp;/g, '&')
}


/**
 * 基本防护：拒绝跨站 Origin，写操作要求自定义头。
 * 跨站的普通表单发不出自定义头，浏览器又会带上 Origin，挡住这两类就够本地场景。
 */
function isTrusted(req) {
  // 只服务本机：Host 必须是回环地址，否则 DNS rebinding 就能绕过 Origin==Host 的比较
  const hostHeader = String(req.headers.host || '')
  if (!/^(127\.0\.0\.1|localhost|\[::1\])(:\d+)?$/i.test(hostHeader)) return false
  const origin = req.headers.origin || req.headers.referer
  if (origin) {
    try {
      const source = new URL(origin)
      const host = req.headers.host
      // 带了 Origin 却对不上（或压根没有 Host）都不可信
      if (!host || source.host !== host) return false
    } catch {
      return false
    }
  }
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    if (req.headers['x-wt-client'] !== 'wechat-typeset') return false
  }
  return true
}

/** 写 JSON 响应。 */
function sendJson(res, status, payload) {
  const body = JSON.stringify(payload)
  res.writeHead(status, {
    'content-type': 'application/json; charset=utf-8',
    'cache-control': 'no-store',
    'content-length': Buffer.byteLength(body),
  })
  res.end(body)
}

/** 读取请求体，带字节上限。 */
function readBody(req, limit = BODY_LIMIT) {
  return new Promise((resolve, reject) => {
    const chunks = []
    let size = 0
    req.on('data', (chunk) => {
      size += chunk.length
      if (size > limit) {
        reject(new Error('body-too-large'))
        req.destroy()
        return
      }
      chunks.push(chunk)
    })
    req.on('end', () => resolve(Buffer.concat(chunks).toString('utf8')))
    req.on('error', reject)
  })
}

/** 原子写：临时文件 + rename。 */
function writeState(file, state) {
  mkdirSync(dirname(file), { recursive: true })
  const tmp = `${file}.${process.pid}.tmp`
  writeFileSync(tmp, `${JSON.stringify(state, null, 2)}\n`, 'utf8')
  renameSync(tmp, file)
}

function readState(file) {
  try {
    return normalizeState(JSON.parse(readFileSync(file, 'utf8')))
  } catch {
    return null
  }
}

/**
 * 插件入口。
 * @param ctx - Cordis 上下文。
 * @param rawConfig - cordis.patch.yml 那一行的 config。
 */
export function apply(ctx, rawConfig) {
  const log = makeLogger(ctx)
  const file = stateFile({ config: rawConfig })
  let lastClient = null

  async function handleRequest(req, res) {
    let url
    try {
      url = new URL(req.url ?? '/', 'http://localhost')
    } catch {
      sendJson(res, 400, { ok: false, error: 'bad-url' })
      return
    }
    const pathname = url.pathname

    if (!isTrusted(req)) {
      sendJson(res, 403, { ok: false, error: 'forbidden' })
      return
    }

    if (pathname === `${ROUTE_PATH}/hello` && req.method === 'POST') {
      try {
        const text = await readBody(req)
        const payload = text === '' ? {} : JSON.parse(text)
        lastClient = {
          version: String(payload?.version ?? 'unknown').slice(0, 64),
          stage: String(payload?.stage ?? '').slice(0, 40),
          error: payload?.error ? String(payload.error).slice(0, 300) : null,
          at: Date.now(),
        }
      } catch {
        lastClient = { version: 'unknown', stage: '', error: 'bad-payload', at: Date.now() }
      }
      log.info?.(
        `[dsh-wechat-tool] 浏览器半区报到：${lastClient.version} stage=${lastClient.stage}` +
          (lastClient.error ? ` error=${lastClient.error}` : ''),
      )
      sendJson(res, 200, { ok: true, value: lastClient })
      return
    }

    if (pathname === `${ROUTE_PATH}/health` && (req.method === 'GET' || req.method === 'HEAD')) {
      const state = readState(file)
      sendJson(res, 200, {
        ok: true,
        value: {
          name,
          version: VERSION,
          file,
          exists: existsSync(file),
          markdownLength: state ? state.doc.markdown.length : 0,
          client: lastClient,
        },
      })
      return
    }

    // 抓公众号文章：只允许 mp.weixin.qq.com，避免变成任意 URL 的代理。
    if (pathname === `${ROUTE_PATH}/fetch` && req.method === 'POST') {
      let target = null
      try {
        const text = await readBody(req)
        const payload = text === '' ? {} : JSON.parse(text)
        target = new URL(String(payload?.url || ''))
      } catch {
        sendJson(res, 400, { ok: false, error: 'bad-url' })
        return
      }
      if (!/^https?:$/.test(target.protocol) || !/(^|\.)mp\.weixin\.qq\.com$/i.test(target.hostname)) {
        sendJson(res, 400, { ok: false, error: 'host-not-allowed', message: '只支持公众号文章链接（mp.weixin.qq.com）' })
        return
      }
      try {
        const controller = new AbortController()
        const timer = setTimeout(() => controller.abort(), 15000)
        const response = await fetch(target.toString(), {
          signal: controller.signal,
          redirect: 'manual',
          headers: {
            'user-agent':
              'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
            accept: 'text/html,application/xhtml+xml',
          },
        })
        if (response.status >= 300 && response.status < 400) {
          clearTimeout(timer)
          sendJson(res, 502, { ok: false, error: 'redirect-not-allowed', message: '链接跳到了别处，已拒绝继续抓取' })
          return
        }
        if (!response.ok) {
          clearTimeout(timer)
          sendJson(res, 502, { ok: false, error: 'fetch-failed', message: `HTTP ${response.status}` })
          return
        }
        // 读 body 也要有上限和超时：先整包 text() 再截断会被超大响应打爆宿主内存
        const buffer = await response.arrayBuffer()
        clearTimeout(timer)
        const html = new TextDecoder('utf-8').decode(buffer.slice(0, 3_000_000))
        const article = extractWechatArticle(html)
        if (!article.text) {
          sendJson(res, 422, { ok: false, error: 'empty-article', message: '没找到正文（可能需要在浏览器里先打开过）' })
          return
        }
        sendJson(res, 200, { ok: true, value: article })
      } catch (error) {
        sendJson(res, 502, {
          ok: false,
          error: 'fetch-failed',
          message: error instanceof Error ? error.message : String(error),
        })
      }
      return
    }

    // 本机图片托管：粘贴/拖入的图片存到 state 同级 images/，正文里用 /img/<hash>.<ext> 引用。
  // 只做「预览可见」，不代替公众号素材库——复制到公众号仍要用户自己上传。
  if (pathname.startsWith(`${ROUTE_PATH}/img/`) && (req.method === 'GET' || req.method === 'HEAD')) {
    const name = decodeURIComponent(pathname.slice(`${ROUTE_PATH}/img/`.length))
    if (!/^[a-f0-9]{16,64}\.(png|jpg|gif|webp)$/i.test(name)) {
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

  // Word 导入：前端把 .docx 读成 base64 传上来，这里解压出 document.xml 再转 Markdown
  if (pathname === `${ROUTE_PATH}/import-docx` && req.method === 'POST') {
    try {
      const text = await readBody(req, 12 * 1024 * 1024)
      const payload = JSON.parse(text || '{}')
      const base64 = typeof payload?.base64 === 'string' ? payload.base64 : ''
      if (!base64) {
        sendJson(res, 400, { ok: false, error: 'empty' })
        return
      }
      const buf = Buffer.from(base64, 'base64')
      if (buf.length === 0 || buf.length > 8 * 1024 * 1024) {
        sendJson(res, 413, { ok: false, error: 'too-large', limit: 8 * 1024 * 1024 })
        return
      }
      // docx 一定是 zip：头两字节必须是 PK
      if (buf[0] !== 0x50 || buf[1] !== 0x4b) {
        sendJson(res, 400, { ok: false, error: 'not-a-docx' })
        return
      }
      const result = parseDocx(buf)
      sendJson(res, 200, { ok: true, value: result })
    } catch (error) {
      sendJson(res, 400, { ok: false, error: 'parse-failed', detail: String(error?.message || error).slice(0, 160) })
    }
    return
  }

  // 已存图片列表（名称 / 大小 / 时间 / 访问地址）
  if (pathname === `${ROUTE_PATH}/images` && (req.method === 'GET' || req.method === 'HEAD')) {
    const imgDir = join(dirname(file), 'images')
    let names = []
    try {
      names = readdirSync(imgDir).filter((n) => /^[a-f0-9]{16,64}\.(png|jpg|gif|webp)$/i.test(n))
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
      if (!/^[a-f0-9]{16,64}\.(png|jpg|gif|webp)$/i.test(name)) {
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

  if (pathname === `${ROUTE_PATH}/image` && req.method === 'POST') {
    try {
      const text = await readBody(req, 8 * 1024 * 1024)
      const payload = JSON.parse(text || '{}')
      const dataUrl = typeof payload?.dataUrl === 'string' ? payload.dataUrl : ''
      const m = /^data:image\/(png|jpeg|jpg|gif|webp);base64,([A-Za-z0-9+/=]+)$/.exec(dataUrl)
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

  if (pathname === `${ROUTE_PATH}/state`) {
      if (req.method === 'GET') {
        const state = readState(file)
        sendJson(res, 200, { ok: true, value: state ?? normalizeState(null) })
        return
      }
      if (req.method === 'POST' || req.method === 'PUT') {
        try {
          const text = await readBody(req)
          const next = normalizeState(text === '' ? {} : JSON.parse(text))
          writeState(file, next)
          sendJson(res, 200, { ok: true, value: next })
        } catch (error) {
          sendJson(res, 400, {
            ok: false,
            error: 'write-failed',
            message: error instanceof Error ? error.message : String(error),
          })
        }
        return
      }
    }

    sendJson(res, 404, { ok: false, error: 'not-found', path: pathname })
  }

  // webServer 是可选的：没有它，页面存不了草稿，但排版本身照常可用。
  ctx.inject(['webServer'], (scoped) => {
    scoped.effect(
      () =>
        scoped.webServer.register({
          kind: 'prefix',
          path: ROUTE_PATH,
          handler: (req, res) =>
            handleRequest(req, res).catch((error) => {
              log.warn?.(
                '[dsh-wechat-tool] 请求处理失败：',
                error instanceof Error ? error.message : String(error),
              )
              try {
                sendJson(res, 500, { ok: false, error: 'internal' })
              } catch {
                /* 响应可能已经发出 */
              }
            }),
        }),
      'dsh-wechat-tool.route',
    )
  })

  log.info?.(`[dsh-wechat-tool] 状态文件：${file}`)
}
