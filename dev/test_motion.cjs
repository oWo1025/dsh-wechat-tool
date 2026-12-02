// 动态 SVG 归一化与渲染的单测（不依赖 DOMParser）
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

const src = fs.readFileSync(path.join(__dirname, '..', 'client.js'), 'utf8')
const start = src.indexOf("    const MOTION_KEY = 'dsh-wechat-typeset.motion.v1'")
const end = src.indexOf('    /** 文风档案：存在 localStorage')
if (start < 0 || end < 0) throw new Error('找不到动效模块')

const ctx = vm.createContext({ window: { localStorage: null }, console })
vm.runInContext(
  src.slice(start, end) + '\n;globalThis.__norm = normalizeMotion; globalThis.__markup = motionMarkup; globalThis.__flat = flattenGradients;',
  ctx,
  { filename: 'motion.js' },
)

const SAMPLE = `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400">
  <defs><linearGradient id="g1"><stop offset="0" stop-color="#ff0000"/><stop offset="1" stop-color="#00ff00"/></linearGradient></defs>
  <style>.a{fill:#123456}</style>
  <g id="bubble" class="a" opacity="0">
    <circle cx="300" cy="200" r="40" fill="url(#g1)"/>
    <animate attributeName="opacity" from="0" to="1" dur="1s" begin="click"/>
    <animateTransform attributeName="transform" type="translate" values="0 20;0 0" dur="1s"/>
  </g>
  <script>alert(1)</script>
</svg>`

let failed = 0
const ok = (label, pass, detail = '') => {
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}${detail ? ' — ' + detail : ''}`)
}

// 1) 渐变降级 + 类样式内联 + 去脚本/defs
const auto = ctx.__norm(SAMPLE, 'auto')
ok('去掉 url(#…)', !auto.includes('url(#'), auto.includes('#ff0000') ? '用中间色标 #ff0000' : '')
ok('去掉 <defs>', !auto.includes('<defs'))
ok('内联 class 的 fill', auto.includes('fill="#123456"'))
ok('去掉 <style>', !auto.includes('<style'))
ok('去掉 <script>', !auto.includes('<script'))
ok('去掉 id', !/\sid="/.test(auto))

// 2) auto：begin 统一 0s，保留源循环设置
ok('auto: begin="0s"', auto.includes('begin="0s"'))
ok('auto: 未擅自加 repeatCount', !auto.includes('repeatCount="indefinite"'))

// 3) auto+loop：补 indefinite
const loop = ctx.__norm(SAMPLE, 'auto+loop')
ok('loop: 补 repeatCount', loop.includes('repeatCount="indefinite"'), '两处以上')
ok('loop: 仍保留 begin="0s"', loop.includes('begin="0s"'))

// 3.5) auto 必须覆盖源的循环设置（源文件常自带 indefinite）
const LOOPY = SAMPLE.replace('values="0 20;0 0" dur="1s"', 'values="0 20;0 0" dur="1s" repeatCount="indefinite"')
const autoOnce = ctx.__norm(LOOPY, 'auto')
ok('auto 覆盖源的 repeatCount', !/repeatCount/.test(autoOnce), autoOnce.match(/repeatCount[^ >]*/)?.[0] || '已清除')
const autoLoop = ctx.__norm(LOOPY, 'auto+loop')
ok('loop 补回 repeatCount', /repeatCount="indefinite"/.test(autoLoop))
ok('loop 不出现重复的属性', (autoLoop.match(/repeatCount=/g) || []).length === (autoLoop.match(/<animate/g) || []).length)

// 4) static：剥掉全部动画
const stat = ctx.__norm(SAMPLE, 'static')
ok('static: 无 animate', !/animate/i.test(stat) && !/<set\b/.test(stat))
ok('static: 图形还在', stat.includes('<circle'))

// 5) 尺寸自适应
ok('根标签带自适应样式', loop.includes('max-width:100%') && loop.includes('height:auto'))

// 6) 包裹结构
const markup = ctx.__markup({ id: 'm1', svg: loop })
ok('包裹两层 section', markup.startsWith('<section') && markup.split('<section').length === 3)
ok('动效在 section 内', markup.includes('<svg') && markup.indexOf('<section') < markup.indexOf('<svg'))

console.log(failed === 0 ? '\nALL PASS' : `\n${failed} FAILED`)
process.exit(failed === 0 ? 0 : 1)
