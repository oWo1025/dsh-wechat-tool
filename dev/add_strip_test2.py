# -*- coding: utf-8 -*-
"""给 smoke 增加 stripMarkdown 断言（用正则挂导出，避开转义坑）。"""
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\dev\smoke.cjs"
s = open(P, encoding="utf-8").read()

if "globalThis.__strip" not in s:
    s2, n = re.subn(
        r"globalThis\.__analyze = analyzeStyle;",
        "globalThis.__analyze = analyzeStyle; globalThis.__strip = stripMarkdown;",
        s,
    )
    assert n == 1, n
    s = s2
    print("ok export")

BLOCK = r'''
// Markdown 清洗：格式符号不能污染文风统计
const rawMd = [
  '# 一级标题',
  '',
  '这里有**加粗**、*斜体*、~~删除~~、==高亮==，还有[链接文字](https://example.com)。',
  '',
  '::: tip',
  '容器里的提示文字',
  ':::',
  '',
  '| 列一 | 列二 |',
  '| --- | --- |',
  '| 值 | 值 |',
  '',
  '- 列表项',
  '',
  '> 引用一句话',
  '',
  ':color[@1:彩色文字]:',
].join('\n')
const stripped = styleCtx.__strip(rawMd)
ok('style: 去掉井号与强调符', !/[#*]/.test(stripped), JSON.stringify(stripped.slice(0, 40)))
ok('style: 链接只留文字', stripped.includes('链接文字') && !stripped.includes('https://'), '')
ok('style: 去掉容器标记与表格竖线', !stripped.includes(':::') && !stripped.includes('|'), '')
ok('style: 自定义语法解包', stripped.includes('彩色文字'), '')
ok('style: 保留正文', stripped.includes('加粗') && stripped.includes('列表项') && stripped.includes('引用一句话'), '')

'''

anchor = "console.log(`\\n${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)"
assert s.count(anchor) == 1, s.count(anchor)
if "style: 去掉井号与强调符" not in s:
    s = s.replace(anchor, BLOCK + anchor)
    print("ok block")

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("smoke updated")
