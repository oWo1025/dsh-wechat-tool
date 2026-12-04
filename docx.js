/*
 * docx.js —— 把 .docx 解析成 Markdown（零依赖，只用 node 内置 zlib）
 *
 * 思路：docx 本质是个 zip，正文在 word/document.xml。
 * 自己读 zip 中央目录 + inflateRaw 解压，再用正则从中抽段落。
 * 只处理公众号排版用得上的东西：标题、正文、加粗、斜体、列表、换行。
 */
import { inflateRawSync } from 'node:zlib'

/** 从 zip 里取出指定文件的内容（只支持 stored / deflate，够 docx 用） */
function readZipEntry(buf, wanted) {
  // 找 End of Central Directory（签名 0x06054b50），从尾部往回扫
  let eocd = -1
  for (let i = buf.length - 22; i >= 0 && i > buf.length - 66000; i -= 1) {
    if (buf.readUInt32LE(i) === 0x06054b50) {
      eocd = i
      break
    }
  }
  if (eocd < 0) return null
  const count = buf.readUInt16LE(eocd + 10)
  let pointer = buf.readUInt32LE(eocd + 16)

  for (let i = 0; i < count; i += 1) {
    if (pointer + 46 > buf.length || buf.readUInt32LE(pointer) !== 0x02014b50) return null
    const method = buf.readUInt16LE(pointer + 10)
    const compressedSize = buf.readUInt32LE(pointer + 20)
    const nameLen = buf.readUInt16LE(pointer + 28)
    const extraLen = buf.readUInt16LE(pointer + 30)
    const commentLen = buf.readUInt16LE(pointer + 32)
    const localOffset = buf.readUInt32LE(pointer + 42)
    const name = buf.slice(pointer + 46, pointer + 46 + nameLen).toString('utf8')

    if (name === wanted) {
      // 本地头的大小是变长的，得重新读一次
      if (buf.readUInt32LE(localOffset) !== 0x04034b50) return null
      const localNameLen = buf.readUInt16LE(localOffset + 26)
      const localExtraLen = buf.readUInt16LE(localOffset + 28)
      const start = localOffset + 30 + localNameLen + localExtraLen
      const raw = buf.slice(start, start + compressedSize)
      if (method === 0) return raw
      if (method === 8) return inflateRawSync(raw)
      return null
    }
    pointer += 46 + nameLen + extraLen + commentLen
  }
  return null
}

/** 解析 XML 里的一段段落运行，产出带标记的行内文本 */
function runsToInline(pXml) {
  const runs = []
  const runRe = /<w:r(?:\s[^>]*)?>([\s\S]*?)<\/w:r>/g
  let m
  while ((m = runRe.exec(pXml)) !== null) {
    const body = m[1]
    const textRe = /<w:t(?:\s[^>]*)?>([\s\S]*?)<\/w:t>/g
    let t
    let text = ''
    while ((t = textRe.exec(body)) !== null) text += t[1]
    if (!text) {
      if (/<w:br\s*\/?>/.test(body)) runs.push({ text: '\n', bold: false, italic: false })
      continue
    }
    const bold = /<w:b(?:\s[^>]*)?\/>/.test(body) && !/<w:b\s+w:val="(?:0|false)"/.test(body)
    const italic = /<w:i(?:\s[^>]*)?\/>/.test(body) && !/<w:i\s+w:val="(?:0|false)"/.test(body)
    runs.push({ text, bold, italic })
  }

  // 解码实体 + 合并同样式片段，避免 **a****b** 这种碎标记
  const decoded = runs.map((r) => ({
    ...r,
    text: r.text
      .replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>')
      .replace(/&quot;/g, '"')
      .replace(/&apos;/g, "'")
      .replace(/&amp;/g, '&'),
  }))

  const merged = []
  for (const r of decoded) {
    const last = merged[merged.length - 1]
    if (last && last.bold === r.bold && last.italic === r.italic) last.text += r.text
    else merged.push({ ...r })
  }

  return merged
    .map((r) => {
      const t = r.text.replace(/\s+/g, ' ')
      if (!t.trim()) return t
      if (r.bold && r.italic) return `***${t.trim()}***`
      if (r.bold) return `**${t.trim()}**`
      if (r.italic) return `*${t.trim()}*`
      return t
    })
    .join('')
    .trim()
}

/** 标题样式 → Markdown 级别 */
function headingLevel(styleId) {
  if (!styleId) return 0
  const m = /^Heading(\d)$/i.exec(styleId) || /^标题\s*(\d)$/.exec(styleId)
  if (m) return Math.min(6, Math.max(1, Number(m[1]) + 1)) // docx 的 Heading1 对应我们正文里的 ##
  return 0
}

/**
 * 主入口：Buffer → Markdown
 * @returns {{ markdown: string, paragraphs: number, headings: number, lists: number }}
 */
export function parseDocx(buf) {
  const xml = readZipEntry(buf, 'word/document.xml')
  if (!xml) throw new Error('not-a-docx')
  const doc = xml.toString('utf8')

  const pRe = /<w:p(?:\s[^>]*)?>([\s\S]*?)<\/w:p>|<w:p(?:\s[^>]*)?\/>/g
  const blocks = []
  let stats = { paragraphs: 0, headings: 0, lists: 0 }
  let m

  while ((m = pRe.exec(doc)) !== null) {
    const body = m[1] || ''
    const styleMatch = /<w:pStyle\s+w:val="([^"]+)"/.exec(body)
    const styleId = styleMatch ? styleMatch[1] : ''
    const styleLower = styleId.toLowerCase()
    // 列表有两处来源：段落的 numPr，或样式本身（Word 的 List Bullet / List Number）
    const orderedStyle = /^listnumber/.test(styleLower)
    const bulletStyle = /^listbullet/.test(styleLower)
    const isList = /<w:numPr>/.test(body) || orderedStyle || bulletStyle
    const inline = runsToInline(body)

    if (!inline.trim()) continue
    stats.paragraphs += 1

    const level = headingLevel(styleId)
    if (level > 0) {
      stats.headings += 1
      blocks.push({ kind: 'p', text: `${'#'.repeat(level)} ${inline}` })
    } else if (isList) {
      stats.lists += 1
      blocks.push({ kind: 'li', text: `${orderedStyle ? '1.' : '-'} ${inline}` })
    } else {
      blocks.push({ kind: 'p', text: inline })
    }
  }

  // 相邻列表项之间只用单换行，否则会被渲染成松散列表（每行之间空一行）
  let markdown = ''
  blocks.forEach((block, index) => {
    if (index === 0) {
      markdown = block.text
      return
    }
    const prev = blocks[index - 1]
    markdown += prev.kind === 'li' && block.kind === 'li' ? `\n${block.text}` : `\n\n${block.text}`
  })

  return { markdown: markdown.trim() + '\n', ...stats }
}
