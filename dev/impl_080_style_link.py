# -*- coding: utf-8 -*-
"""0.8.0：文风学习支持「当前文稿」+ Markdown 清洗；公众号链接抓取。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"
STYLE = ROOT + r"\src\style.js"
SHELL = ROOT + r"\src\shell.js"
HOST = ROOT + r"\index.js"

# ============================================================ style.js：清洗函数
st = open(STYLE, encoding="utf-8").read()

strip = r'''
/**
 * 去掉 Markdown 的格式符号，只留正文。
 * 样本里混着 `**`、`#`、`|`、`::: tip` 这些符号会污染句长和标点统计，
 * 所以分析前先洗一遍；抽出来的 few-shot 样本也用它。
 */
function stripMarkdown(text) {
  var s = String(text || '')
  // 代码块与行内代码：代码不是"文风"，整段剔除
  s = s.replace(/```[\s\S]*?```/g, ' ')
  s = s.replace(/`[^`\n]*`/g, ' ')
  // 图片整个去掉；链接只留文字
  s = s.replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')
  s = s.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
  // 自定义行内语法 :color[@1:文字]: / :kv[@1:标签|值]: → 取最后一个冒号后的内容
  s = s.replace(/:[a-zA-Z]+\[([^\]]*)\]:/g, function (_all, inner) {
    var parts = String(inner).split(':')
    return parts[parts.length - 1].replace(/\|/g, ' ')
  })
  // 容器标记（::: tip / ::: deco xxx / :::）
  s = s.replace(/^[ \t]*:::[^\n]*$/gm, ' ')
  // 标题井号、列表符号、引用符
  s = s.replace(/^[ \t]*#{1,6}[ \t]+/gm, '')
  s = s.replace(/^[ \t]*[-*+][ \t]+/gm, '')
  s = s.replace(/^[ \t]*\d+[.)][ \t]+/gm, '')
  s = s.replace(/^[ \t]*>[ \t]?/gm, '')
  // 表格：分隔行整行去掉，其余把竖线换成空格
  s = s.replace(/^[ \t]*\|?[\s:|-]{3,}\|?[ \t]*$/gm, ' ')
  s = s.replace(/\|/g, ' ')
  // 分割线
  s = s.replace(/^[ \t]*(-{3,}|\*{3,}|_{3,})[ \t]*$/gm, ' ')
  // 强调与高亮
  s = s.replace(/(\*\*|__)([\s\S]*?)\1/g, '$2')
  s = s.replace(/(\*|_)([\s\S]*?)\1/g, '$2')
  s = s.replace(/~~([\s\S]*?)~~/g, '$1')
  s = s.replace(/==([\s\S]*?)==/g, '$1')
  // 残余 HTML 标签
  s = s.replace(/<[^>]+>/g, ' ')
  // HTML 实体
  s = s.replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
  s = s.replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&')
  s = s.replace(/[ \t]+\n/g, '\n')
  s = s.replace(/\n{3,}/g, '\n\n')
  return s.trim()
}
'''

anchor = "/** 切句：中文句末标点 + 换行。 */"
assert st.count(anchor) == 1
st = st.replace(anchor, strip + "\n" + anchor)

# analyzeStyle 内部先清洗
old_an = "  var src = String(text || '')\n  var sentences = splitSentences(src)"
assert st.count(old_an) == 1
st = st.replace(old_an, "  var src = stripMarkdown(text)\n  var sentences = splitSentences(src)")

open(STYLE, "w", encoding="utf-8", newline="\n").write(st)
print("ok style.js")

# ============================================================ index.js：公众号抓取
h = open(HOST, encoding="utf-8").read()

route_anchor = """    if (pathname === `${ROUTE_PATH}/state`) {"""
assert h.count(route_anchor) == 1

fetch_route = r'''    // 抓公众号文章：只允许 mp.weixin.qq.com，避免变成任意 URL 的代理。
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
          headers: {
            'user-agent':
              'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
            accept: 'text/html,application/xhtml+xml',
          },
        }).finally(() => clearTimeout(timer))
        if (!response.ok) {
          sendJson(res, 502, { ok: false, error: 'fetch-failed', message: `HTTP ${response.status}` })
          return
        }
        const html = (await response.text()).slice(0, 3_000_000)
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

'''

helper = r'''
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

'''

h = h.replace(route_anchor, fetch_route + route_anchor)
append_anchor = "/** 写 JSON 响应。 */"
assert h.count(append_anchor) == 1
h = h.replace(append_anchor, helper + append_anchor)

open(HOST, "w", encoding="utf-8", newline="\n").write(h)
print("ok index.js")
