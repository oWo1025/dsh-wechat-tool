// DOM 层测试：用 jsdom 给真 DOMParser，验证清洗器（Node 里跑不了的部分）
// 这些断言专门防「改 A 坏 B」——历史上踩过的坑：SVG 标签大小写、本机图片相对路径被删。
const fs = require('node:fs')
const path = require('node:path')
const { JSDOM } = require('jsdom')

const src = fs.readFileSync(path.join(__dirname, '..', 'client.js'), 'utf8')

// 把清洗器那段切出来：白名单常量（sanitizeHtml 之前）+ 函数本身（按缩进 4 的收尾大括号切）
const preStart = src.indexOf('const ALLOWED_TAGS = new Set([')
const fnStart = src.indexOf('function sanitizeHtml')
if (preStart < 0 || fnStart < 0) throw new Error('找不到清洗器代码')
const closeMatch = /^    \}$/m.exec(src.slice(fnStart))
if (!closeMatch) throw new Error('找不到 sanitizeHtml 的结束大括号')
const code = src.slice(fnStart, fnStart + closeMatch.index + closeMatch[0].length)

const dom = new JSDOM('<!doctype html><body></body>')
global.DOMParser = dom.window.DOMParser
global.window = dom.window
global.document = dom.window.document

const vm = require('node:vm')
const sandbox = vm.createContext({ DOMParser: dom.window.DOMParser, console })
vm.runInContext(
  src.slice(preStart, fnStart) + '\n' + code + '\n;globalThis.__san = sanitizeHtml;',
  sandbox,
  { filename: 'sanitize.js' },
)

let failed = 0
const ok = (label, pass, detail = '') => {
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}${detail ? ' — ' + detail : ''}`)
}
const san = sandbox.__san

// 1. 本机图片：同源相对路径必须保留（历史 bug：被当成非法地址删掉 src）
{
  const out = san('<p><img src="/dsh-wechat-tool/img/abc.png"></p>')
  ok('本机图片相对路径保留', out.includes('src="/dsh-wechat-tool/img/abc.png"'), out.slice(0, 80))
}

// 2. 协议相对地址必须删掉（//evil.com）
{
  const out = san('<p><img src="//evil.example/x.png"></p>')
  ok('协议相对地址被剥掉', !out.includes('evil.example'), out.slice(0, 80))
}

// 3. javascript: 伪协议
{
  const out = san('<p><a href="javascript:alert(1)">x</a></p>')
  ok('javascript: 链接被剥掉', !out.includes('javascript:'), out.slice(0, 80))
}

// 4. http(s) 外链图片保留
{
  const out = san('<p><img src="https://mmbiz.qpic.cn/a.png"></p>')
  ok('https 图片保留', out.includes('mmbiz.qpic.cn'), '')
}

// 5. 事件属性必须删
{
  const out = san('<p onclick="alert(1)">x</p><img src="https://a.com/x.png" onerror="alert(2)">')
  ok('on* 事件属性被剥掉', !out.includes('onclick') && !out.includes('onerror'), '')
}

// 6. script 标签整体删除
{
  const out = san('<p>a</p><script>alert(1)</script>')
  ok('<script> 被删除', !out.includes('<script') && !out.includes('alert(1)'), '')
}

// 7. SMIL：animate / animateTransform 必须保留（历史上被大小写问题整段删掉）
{
  const out = san('<svg width="10" height="10"><circle r="2"><animate attributeName="opacity" dur="1s"/><animateTransform attributeName="transform" type="scale" dur="1s"/></circle></svg>')
  ok('SMIL animate 保留', out.includes('<animate'), '')
  ok('SMIL animateTransform 保留（大小写）', /animatetransform/i.test(out), '')
}

// 8. 安全边界：set/animate 改 href 必须被移除
{
  const out = san('<svg><a><set attributeName="href" to="javascript:alert(1)"/></a></svg>')
  ok('set 改 href 被移除', !out.includes('javascript:'), out.slice(0, 80))
}

// 9. style 属性保留（内联样式是排版命脉）
{
  const out = san('<p style="font-size:16px;color:#333">x</p>')
  ok('style 属性保留', out.includes('font-size:16px'), '')
}

// 10. 未知标签删除
{
  const out = san('<p>a</p><marquee>b</marquee>')
  ok('未知标签被删除', !out.includes('marquee'), '')
}

console.log(`\n${failed === 0 ? 'ALL PASS' : failed + ' FAILED'}`)
process.exit(failed === 0 ? 0 : 1)
