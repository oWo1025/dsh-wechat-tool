# -*- coding: utf-8 -*-
"""smoke：新增多维指标与 Markdown 档案的断言。"""
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\dev\smoke.cjs"
s = open(P, encoding="utf-8").read()

if "globalThis.__md" not in s:
    s2, n = re.subn(
        r"globalThis\.__strip = stripMarkdown;",
        "globalThis.__strip = stripMarkdown; globalThis.__md = buildStyleProfileMarkdown;",
        s,
    )
    assert n == 1, n
    s = s2
    print("ok exports")

BLOCK = r'''
// 多维指标 + Markdown 档案
const richText = [
  '说白了，排版这件事不难。但是很多人不愿意花时间。',
  '',
  '我试过三个工具，可能只有这个能一次贴进去，你觉得呢？',
  '',
  '这个插件用 React 写的，DOM 结构简单，大概 60 行就能改成我要的样子。',
  '',
  '今天就可以试试：找一篇旧文，重排一遍，对比阅读速度。',
].join('\n')
const rich = styleCtx.__analyze(richText)
ok('style: 确定性统计', rich.certainty.hedge >= 1 && typeof rich.certainty.assert === 'number', JSON.stringify(rich.certainty))
ok('style: 中英混排统计', rich.mixing.latin >= 2 && typeof rich.mixing.tight === 'number', JSON.stringify(rich.mixing))
ok('style: 称呼读者', rich.address['你'] >= 1, JSON.stringify(rich.address))
ok('style: 负向词表', Array.isArray(rich.absentWords) && rich.absentWords.includes('赋能'), String(rich.absentWords.length))
ok('style: 置信度分级', ['low', 'medium', 'high'].includes(rich.confidence), rich.confidence)
const md = styleCtx.__md({ name: '测试档案', samples: 3, stats: rich })
ok('style: 档案含七个小节', ['# 文风指纹', '## 节奏与结构', '## 人称与称呼', '## 常用词 / 不用的词', '## 判断与语气', '## 标点与混排', '## 原文参照'].every((h) => md.includes(h)), String(md.length))
ok('style: 档案标注置信度', md.includes('置信度'), '')
const prompt2 = styleCtx.__prompt({ name: 't', stats: rich }, '正文')
ok('style: prompt 带负向清单', prompt2.includes('一次都没出现'), '')
ok('style: prompt 带确定性约束', prompt2.includes('确定程度'), '')

'''

anchor = "console.log(`\\n${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)"
assert s.count(anchor) == 1
if "style: 确定性统计" not in s:
    s = s.replace(anchor, BLOCK + anchor)
    print("ok block")

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("smoke updated")
