# -*- coding: utf-8 -*-
"""给 smoke.cjs 追加文风内核的断言。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\dev\smoke.cjs"
s = open(P, encoding="utf-8").read()

BLOCK = r'''
// 文风内核：可解释统计 + 改写 prompt
const styleCtx = vm.createContext({ console })
vm.runInContext(
  fs.readFileSync(path.join(ROOT, 'src', 'style.js'), 'utf8') +
    '\n;globalThis.__analyze = analyzeStyle; globalThis.__prompt = buildStylePrompt;',
  styleCtx,
  { filename: 'style.js' },
)
const sampleText =
  '说白了，排版这件事不难。但是很多人不愿意花时间。\n\n' +
  '我试过三个工具，只有这个能一次贴进去。你觉得呢？\n\n' +
  '今天就可以试试：找一篇旧文，重排一遍，对比阅读速度。'
const stats = styleCtx.__analyze(sampleText)
ok('style: 句子/段落切分', stats.sentences >= 3 && stats.paragraphs >= 2, JSON.stringify({ s: stats.sentences, p: stats.paragraphs }))
ok('style: 平均句长有值', stats.avgSentence > 0, String(stats.avgSentence))
ok('style: 命中惯用词', Array.isArray(stats.markers) && stats.markers.length > 0, JSON.stringify(stats.markers.slice(0, 3)))
ok('style: 人称统计', stats.pronounce['我'] >= 1, JSON.stringify(stats.pronounce))
ok('style: 抽到样本', Array.isArray(stats.samples) && stats.samples.length > 0, String(stats.samples.length))
const stylePrompt = styleCtx.__prompt({ name: 't', stats }, '待改写正文')
ok('style: prompt 含约束与正文', stylePrompt.includes('必须遵守') && stylePrompt.includes('待改写正文'), String(stylePrompt.length))
ok('style: prompt 含样本', stylePrompt.includes('样本 1'), '')

'''

anchor = "console.log(`\\n${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)"
assert s.count(anchor) == 1, s.count(anchor)
s = s.replace(anchor, BLOCK + anchor)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("smoke extended")
