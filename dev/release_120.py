# -*- coding: utf-8 -*-
"""B-02：Word(.docx) 导入——宿主解析 + 客户端接线 + 文档 + 发版 1.2.0。"""
import io
import json
import os
import subprocess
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
            "import { createHash } from 'node:crypto'",
            "import { createHash } from 'node:crypto'\nimport { parseDocx } from './docx.js'",
        ),
        (
            "  // 已存图片列表（名称 / 大小 / 时间 / 访问地址）",
            """  // Word 导入：前端把 .docx 读成 base64 传上来，这里解压出 document.xml 再转 Markdown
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

  // 已存图片列表（名称 / 大小 / 时间 / 访问地址）""",
        ),
    ],
)

# ---------------------------------------------------------------- 客户端
patch(
    "src/shell.js",
    [
        (
            "      const readFile = (file) => {\n        if (!file) return\n        const reader = new FileReader()",
            """      const readFile = (file) => {
        if (!file) return
        // .docx 是二进制：走宿主解析，不走 readAsText
        if (/\\.docx$/i.test(file.name || '')) {
          const binReader = new FileReader()
          binReader.onload = async () => {
            try {
              const buffer = binReader.result
              const bytes = new Uint8Array(buffer)
              let binary = ''
              for (let i = 0; i < bytes.length; i += 1) binary += String.fromCharCode(bytes[i])
              const res = await fetch(`${ROUTE}/import-docx`, {
                method: 'POST',
                headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
                body: JSON.stringify({ base64: btoa(binary) }),
              })
              if (!res.ok) {
                flash(t('docxFailed'))
                return
              }
              const payload = await res.json()
              const value = (payload && payload.value) || {}
              if (!value.markdown) {
                flash(t('docxFailed'))
                return
              }
              commit(value.markdown)
              setOnboarded(true)
              flash(t('docxImported', value.headings || 0, value.paragraphs || 0))
            } catch {
              flash(t('docxFailed'))
            }
          }
          binReader.readAsArrayBuffer(file)
          return
        }
        const reader = new FileReader()""",
        ),
        (
            "accept: '.md,.markdown,.txt,.html,.htm,text/markdown,text/plain,text/h",
            "accept: '.md,.markdown,.txt,.html,.htm,.docx,text/markdown,text/plain,text/h",
        ),
        (
            "        importHtmlHint: 'HTML 只保留了文字结构：内联样式无法写回 Markdown。想保留排版，请用浏览器打开该 HTML，点「复制到公众号」再粘贴。',",
            "        importHtmlHint: 'HTML 只保留了文字结构：内联样式无法写回 Markdown。想保留排版，请用浏览器打开该 HTML，点「复制到公众号」再粘贴。',\n"
            "        docxFailed: 'Word 解析失败：请确认是 .docx（不是 .doc）',\n"
            "        docxImported: (h, p) => `已导入 Word：${h} 个标题、${p} 个段落`,",
        ),
        (
            "        importHtmlHint: 'HTML import keeps text structure only — inline styles cannot be expressed in Markdown. To keep the styling, open the HTML in a browser and use its copy button.',",
            "        importHtmlHint: 'HTML import keeps text structure only — inline styles cannot be expressed in Markdown. To keep the styling, open the HTML in a browser and use its copy button.',\n"
            "        docxFailed: 'Could not read that Word file — make sure it is .docx (not .doc)',\n"
            "        docxImported: (h, p) => `Word imported: ${h} heading(s), ${p} paragraph(s)`,"
        ),
    ],
)

# ---------------------------------------------------------------- 包清单 + README
pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
if "docx.js" not in pkg["files"]:
    pkg["files"].insert(pkg["files"].index("index.js") + 1, "docx.js")
pkg["version"] = "1.2.0"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("package.json: 版本 1.2.0，files 加 docx.js")

s = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.1.1'", "const VERSION = '1.2.0'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s)

rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()
if ".docx" not in r:
    r = r.replace(
        "导入支持 `.md` `.html` `.txt`，也能读剪贴板。",
        "导入支持 `.md` `.html` `.txt` **`.docx`**（Word 直接拖进来），也能读剪贴板。",
        1,
    )
    open(rd, "w", encoding="utf-8", newline="\n").write(r)
    print("README 已提 Word 导入")

# ---------------------------------------------------------------- CHANGELOG
lines = [
    "## 1.2.0 — Word(.docx) 直接导入",
    "",
    "- 导入支持 `.docx`：解析 `word/document.xml`，把标题、正文、加粗、斜体、列表转成 Markdown。",
    "  zip 解包与 inflate 都用 Node 内置模块（`node:zlib`），没有新增任何依赖。",
    "- 标题按 Word 的 `Heading1…6` 映射到 `##`–`######`（正文里 h1 会降级，避免和文章标题打架）；",
    "  列表项连续输出，不会被渲染成「每行之间空一行」的松散列表。",
    "- 解析统计会写进提示：`已导入 Word：3 个标题、18 个段落`。",
    "- 限制：只认 `.docx`（老式 `.doc` 是另一套二进制格式，不支持）；单文件上限 8 MB；",
    "  图片、脚注、批注、公式暂不提取。",
    "",
    "",
]
ch = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

# ---------------------------------------------------------------- 构建 + 测试
print("--- 构建")
subprocess.run([os.environ["DSH_NODE_EXECUTABLE"], os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 测试")
r = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
print("   exit:", r.returncode)
if r.returncode != 0:
    print((r.stdout or "")[-800:])
    raise SystemExit("测试失败")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.2.0: 支持 .docx 导入（零依赖解析 word/document.xml）"],
    cwd=ROOT,
    check=True,
)
subprocess.run(["git", "tag", "-f", "v1.2.0"], cwd=ROOT, check=True)
print("已提交并打 tag v1.2.0")
