# -*- coding: utf-8 -*-
"""0.9.0：吸收 guizang-voice 的设计——证据、负向清单、确定性、混排、Markdown 档案。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

STYLE = r"E:\dsh\wechat-typeset\src\style.js"
s = open(STYLE, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: expected 1 got {n}"
    s = s.replace(old, new)
    print("ok", label)


# 1) 更多维度：确定性、称呼、混排、数字、语气词、负向词表
sub(
    """  return {
    chars: src.length,""",
    """  // 确定程度：留余地 vs 直接下判断
  var hedges = countMatches(src, /(可能|也许|大概|或许|似乎|不一定|应该是|我觉得|我感觉)/g)
  var asserts = countMatches(src, /(就是|一定|必须|肯定|本质上|说白了就是|一定是)/g)

  // 中英混排：英文词数量，以及中文与英文之间是否留空格
  var latinWords = countMatches(src, /[A-Za-z][A-Za-z0-9+#.-]*/g)
  var mixedTight = countMatches(src, /[\\u4e00-\\u9fa5][A-Za-z]/g)
  var mixedSpaced = countMatches(src, /[\\u4e00-\\u9fa5] [A-Za-z]/g)

  // 数字写法：阿拉伯 vs 中文
  var arabicNumbers = countMatches(src, /\\d+/g)
  var chineseNumbers = countMatches(src, /[一二三四五六七八九十百千两]+/g)

  // 称呼读者
  var address = {
    你: countMatches(src, /你(?!们)/g),
    你们: countMatches(src, /你们/g),
    大家: countMatches(src, /大家/g),
    读者: countMatches(src, /读者/g),
  }

  // 语气与插话
  var rhetorical = countMatches(src, /(不是吗|对吧|难道|何必|怎么可能|是不是)/g)
  var particles = countMatches(src, /[啊呢吧嘛哦呀哈哎]/g)

  // 负向清单：样本里从未出现的 AI 高频词（只报"没出现"，不报"从不用"）
  var ABSENT_CANDIDATES = ['赋能', '抓手', '闭环', '底层逻辑', '护城河', '颗粒度', '深度融合', '打法']
  var absentWords = []
  for (var wi = 0; wi < ABSENT_CANDIDATES.length; wi += 1) {
    if (src.indexOf(ABSENT_CANDIDATES[wi]) === -1) absentWords.push(ABSENT_CANDIDATES[wi])
  }

  return {
    chars: src.length,
    certainty: { hedge: hedges, assert: asserts },
    mixing: { latin: latinWords, tight: mixedTight, spaced: mixedSpaced },
    numbers: { arabic: arabicNumbers, chinese: chineseNumbers },
    address: address,
    rhetorical: rhetorical,
    particles: particles,
    absentWords: absentWords,""",
    "metrics",
)

# 2) 样本截短到 150 字（对齐该 skill 的建议）
sub("    .map(function (p) { return p.slice(0, 220) })", "    .map(function (p) { return p.slice(0, 150) })", "sample-len")

# 3) 置信度
sub(
    "  return {\n    chars: src.length,",
    "  var confidence = src.length >= 3000 ? 'high' : src.length >= 1200 ? 'medium' : 'low'\n\n  return {\n    chars: src.length,\n    confidence: confidence,",
    "confidence",
)

# 4) prompt 里加入负向清单、确定性、混排约束
sub(
    """  rules.push('结尾：' + (s.ending && s.ending.action ? '落在一个具体动作上' : '收在一句判断上') + '。')
  return rules""",
    """  rules.push('结尾：' + (s.ending && s.ending.action ? '落在一个具体动作上' : '收在一句判断上') + '。')
  if (s.certainty) {
    var hedgeHeavy = s.certainty.hedge >= s.certainty.assert
    rules.push(
      '确定程度：' +
        (hedgeHeavy ? '多留余地（可能/大概/我觉得）' : '倾向直接下判断（就是/一定）') +
        '，样本里留余地 ' + s.certainty.hedge + ' 处、直接判断 ' + s.certainty.assert + ' 处。',
    )
  }
  if (s.mixing && s.mixing.latin > 0) {
    var spaced = s.mixing.spaced > s.mixing.tight
    rules.push('中英混排：保留英文术语，中文与英文之间' + (spaced ? '留空格' : '不留空格') + '。')
  }
  if (s.absentWords && s.absentWords.length) {
    rules.push('这些词在我的样本里一次都没出现，请避开：' + s.absentWords.join('、') + '。')
  }
  if (s.address) {
    var bits = []
    if (s.address['你'] > 0) bits.push('你')
    if (s.address['你们'] > 0) bits.push('你们')
    if (s.address['大家'] > 0) bits.push('大家')
    if (bits.length) rules.push('称呼读者：用「' + bits.join('/') + '」。')
  }
  return rules""",
    "rules",
)

# 5) Markdown 档案（可读、可复制），结构照该 skill
sub(
    "/** 组装改写 prompt：约束 + 样本 + 目标正文。 */",
    """/**
 * 生成人可读的 Markdown 档案。
 * 结构参考 guizang-voice 的做法：分小节、写证据、标样本量与置信度、末尾附原文参照。
 */
function buildStyleProfileMarkdown(profile) {
  var s = profile.stats || profile
  var name = profile.name || '未命名'
  var date = new Date().toISOString().slice(0, 10)
  var conf = s.confidence === 'high' ? '高' : s.confidence === 'medium' ? '中' : '低（样本少）'
  var out = []
  out.push('# 文风指纹：' + name)
  out.push('更新：' + date + ' · 样本 ' + (profile.samples || 1) + ' 篇 · ' + s.chars + ' 字 · 置信度：' + conf)
  out.push('')
  out.push('## 节奏与结构')
  out.push('- 平均句长 ' + s.avgSentence + ' 字；短句（≤15 字）' + s.shortRatio + '%，长句（≥45 字）' + s.longRatio + '%，句长标准差 ' + s.sentenceSd + '。')
  out.push('- 平均段长 ' + s.avgParagraph + ' 字，共 ' + s.paragraphs + ' 段。')
  out.push('- 开头：' + (s.opener && s.opener.question ? '提问开场' : s.opener && s.opener.number ? '数字/序号开场' : '直接给结论开场') + '。')
  out.push('- 结尾：' + (s.ending && s.ending.action ? '落在具体动作' : '收在一句判断') + '。')
  out.push('')
  out.push('## 人称与称呼')
  var addr = s.address || {}
  out.push('- 我 ×' + (s.pronounce && s.pronounce['我'] ? s.pronounce['我'] : 0) +
    '，你 ×' + (addr['你'] || 0) + '，你们 ×' + (addr['你们'] || 0) + '，大家 ×' + (addr['大家'] || 0) + '。')
  out.push('')
  out.push('## 常用词 / 不用的词')
  if (s.markers && s.markers.length) {
    out.push('- 常用：' + s.markers.slice(0, 8).map(function (m) { return m.word + ' ×' + m.count }).join('、') + '。')
  } else {
    out.push('- 常用：样本里没出现明显的口头禅。')
  }
  if (s.absentWords && s.absentWords.length) {
    out.push('- 样本里从未出现：' + s.absentWords.join('、') + '（不是"从不用"，只是这几篇没出现）。')
  }
  out.push('')
  out.push('## 判断与语气')
  if (s.certainty) {
    out.push('- 留余地 ' + s.certainty.hedge + ' 处，直接判断 ' + s.certainty.assert + ' 处。')
  }
  out.push('- 反问 ' + (s.rhetorical || 0) + ' 处；语气词 ' + (s.particles || 0) + ' 个；括号插话 ' + (s.punct ? s.punct.paren : 0) + ' 处。')
  out.push('')
  out.push('## 标点与混排')
  if (s.punct) {
    out.push('- 感叹号 ' + s.punct.exclaim + '、问号 ' + s.punct.question + '、破折号 ' + s.punct.dash + '、省略号 ' + s.punct.ellipsis + '。')
  }
  if (s.mixing) {
    out.push('- 英文词 ' + s.mixing.latin + ' 个；中文与英文之间留空格 ' + s.mixing.spaced + ' 处、不留 ' + s.mixing.tight + ' 处。')
  }
  if (s.numbers) {
    out.push('- 数字写法：阿拉伯数字 ' + s.numbers.arabic + ' 处，中文数字 ' + s.numbers.chinese + ' 处。')
  }
  out.push('')
  out.push('## 原文参照')
  ;(s.samples || []).forEach(function (sample, i) {
    out.push('')
    out.push('**样本 ' + (i + 1) + '**')
    out.push('')
    out.push(sample)
  })
  return out.join('\\n')
}

/** 组装改写 prompt：约束 + 样本 + 目标正文。 */""",
    "markdown-profile",
)

open(STYLE, "w", encoding="utf-8", newline="\n").write(s)
print("style.js ->", len(s), "chars")
