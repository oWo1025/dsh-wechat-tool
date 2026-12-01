/**
 * 文风分析内核（纯函数、零依赖）。
 *
 * 只做「可解释」的统计：句长、段长、人称、转折词、标点密度、开头结尾习惯。
 * 不调模型、不做语义判断——这些数字是给 Agent 的约束，不是"AI 评价你的文笔"。
 *
 * 由 dev/build.py 注入 client.js 的 /* @@STYLE@@ *\/ 标记处。
 */

/** 常用转折/口语连接词：命中说明作者的习惯用语。 */
var STYLE_MARKERS = [
  '但是', '不过', '其实', '所以', '因此', '然而', '而且', '并且',
  '说白了', '换句话说', '也就是说', '意思是', '本质上', '归根结底',
  '总之', '总的来说', '换句话说', '反过来', '另外', '顺便',
  '我觉着', '我觉得', '我认为', '你看', '你想', '你会发现',
  '先说结论', '先说结论', '举个例子', '比如', '例如', '像',
]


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
  s = s.replace(/!\[[^\]\n]{0,300}\]\([^)\n]{0,2000}\)/g, ' ')
  s = s.replace(/\[([^\]\n]{0,300})\]\([^)\n]{0,2000}\)/g, '$1')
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

/** 切句：中文句末标点 + 换行。 */
function splitSentences(text) {
  return String(text || '')
    .split(/\n+/)
    .flatMap(function (line) { return line.split(/(?<=[。！？!?；;…])/g) })
    .map(function (x) { return x.trim() })
    .filter(function (x) { return x.length > 1 })
}

function splitParagraphs(text) {
  return String(text || '')
    .split(/\n{2,}/)
    .map(function (x) { return x.trim() })
    .filter(function (x) { return x.length > 0 })
}

function countMatches(text, re) {
  var m = String(text || '').match(re)
  return m ? m.length : 0
}

function stddev(values) {
  if (!values.length) return 0
  var mean = values.reduce(function (a, b) { return a + b }, 0) / values.length
  var v = values.reduce(function (a, b) { return a + (b - mean) * (b - mean) }, 0) / values.length
  return Math.sqrt(v)
}

/** 抽 3 段最有代表性的原文（长度接近中位数、且不是标题行）。 */
function pickSamples(paragraphs) {
  var body = paragraphs.filter(function (p) { return !/^#{1,6}\s/.test(p) && p.length >= 40 })
  if (!body.length) body = paragraphs
  var lens = body.map(function (p) { return p.length }).sort(function (a, b) { return a - b })
  var median = lens[Math.floor(lens.length / 2)] || 0
  return body
    .slice()
    .sort(function (a, b) { return Math.abs(a.length - median) - Math.abs(b.length - median) })
    .slice(0, 3)
    .map(function (p) { return p.slice(0, 150) })
}

/**
 * @param {string} text 一篇或多篇样本的合并文本
 * @returns 可读的风格指纹
 */
function analyzeStyle(text) {
  // 文风分析只需要代表性样本，限长 2 万字，避免长文把界面卡住
  var src = stripMarkdown(String(text || '').slice(0, 20000))
  var sentences = splitSentences(src)
  var paragraphs = splitParagraphs(src)
  var local = { text: src, sentences: sentences, paragraphs: paragraphs }

  var sentLens = sentences.map(function (s) { return s.length })
  var paraLens = paragraphs.map(function (p) { return p.length })
  var avgSentence = sentLens.length ? sentLens.reduce(function (a, b) { return a + b }, 0) / sentLens.length : 0
  var avgParagraph = paraLens.length ? paraLens.reduce(function (a, b) { return a + b }, 0) / paraLens.length : 0

  var shortCount = sentLens.filter(function (n) { return n <= 15 }).length
  var longCount = sentLens.filter(function (n) { return n >= 45 }).length

  var pronouns = {}
  ;[['我', /我(?!们)/g], ['我们', /我们/g], ['你', /你(?!们)/g], ['你们', /你们/g], ['咱们', /咱们/g]].forEach(function (pair) {
    pronouns[pair[0]] = countMatches(src, pair[1])
  })

  var markers = []
  var seen = {}
  STYLE_MARKERS.forEach(function (word) {
    if (seen[word]) return
    seen[word] = true
    var n = countMatches(src, new RegExp(word, 'g'))
    if (n > 0) markers.push({ word: word, count: n })
  })
  markers.sort(function (a, b) { return b.count - a.count })

  var punct = {
    exclaim: countMatches(src, /[！!]/g),
    question: countMatches(src, /[？?]/g),
    dash: countMatches(src, /——|--/g),
    ellipsis: countMatches(src, /…{1,2}|\.{3}/g),
    paren: countMatches(src, /（[^）]*）|\([^)]*\)/g),
  }

  var firstPara = paragraphs[0] || ''
  var lastPara = paragraphs[paragraphs.length - 1] || ''
  var opener = {
    question: /[？?]/.test(firstPara),
    number: /^\d|[一二三四五六七八九十]、/.test(firstPara),
    quote: /^[>「“"]/.test(firstPara),
  }
  var ending = {
    action: /(试试|行动|下一步|今天|明天|立刻|现在就去|做一遍|练一下)/.test(lastPara),
    question: /[？?]/.test(lastPara),
  }

  // 确定程度：留余地 vs 直接下判断
  var hedges = countMatches(src, /(可能|也许|大概|或许|似乎|不一定|应该是|我觉得|我感觉)/g)
  var asserts = countMatches(src, /(就是|一定|必须|肯定|本质上|说白了就是|一定是)/g)

  // 中英混排：英文词数量，以及中文与英文之间是否留空格
  var latinWords = countMatches(src, /[A-Za-z][A-Za-z0-9+#.-]*/g)
  var mixedTight = countMatches(src, /[\u4e00-\u9fa5][A-Za-z]/g)
  var mixedSpaced = countMatches(src, /[\u4e00-\u9fa5] [A-Za-z]/g)

  // 数字写法：阿拉伯 vs 中文
  var arabicNumbers = countMatches(src, /\d+/g)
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

  var confidence = src.length >= 3000 ? 'high' : src.length >= 1200 ? 'medium' : 'low'

  return {
    chars: src.length,
    confidence: confidence,
    certainty: { hedge: hedges, assert: asserts },
    mixing: { latin: latinWords, tight: mixedTight, spaced: mixedSpaced },
    numbers: { arabic: arabicNumbers, chinese: chineseNumbers },
    address: address,
    rhetorical: rhetorical,
    particles: particles,
    absentWords: absentWords,
    sentences: sentences.length,
    paragraphs: paragraphs.length,
    avgSentence: Math.round(avgSentence * 10) / 10,
    avgParagraph: Math.round(avgParagraph),
    sentenceSd: Math.round(stddev(sentLens) * 10) / 10,
    shortRatio: sentLens.length ? Math.round((shortCount / sentLens.length) * 100) : 0,
    longRatio: sentLens.length ? Math.round((longCount / sentLens.length) * 100) : 0,
    pronounce: pronouns,
    markers: markers.slice(0, 10),
    punct: punct,
    opener: opener,
    ending: ending,
    samples: pickSamples(paragraphs),
  }
}

/** 把指纹翻译成给 Agent 的硬约束（人话，不是指标表）。 */
function styleRules(profile) {
  var s = profile.stats || profile
  var rules = []
  rules.push('句长：平均 ' + s.avgSentence + ' 字，短句（≤15 字）占 ' + s.shortRatio + '%，长句（≥45 字）占 ' + s.longRatio + '%——按这个比例写，别整篇都是长句。')
  rules.push('段落：平均 ' + s.avgParagraph + ' 字一段，段长要有起伏（当前样本标准差 ' + s.sentenceSd + '）。')
  var p = s.pronounce || {}
  var pronounBits = []
  ;['我', '我们', '你', '咱们'].forEach(function (k) {
    if (p[k] > 0) pronounBits.push(k + ' ×' + p[k])
  })
  if (pronounBits.length) rules.push('人称：' + pronounBits.join('、') + '（保持同样的说话对象）。')
  if (s.markers && s.markers.length) {
    rules.push('惯用连接词：' + s.markers.slice(0, 6).map(function (m) { return m.word }).join('、') + '——自然地用，别硬塞。')
  }
  if (s.punct) {
    rules.push('标点密度：感叹号 ' + s.punct.exclaim + ' 处 / 问号 ' + s.punct.question + ' 处 / 破折号 ' + s.punct.dash + ' 处——不要突然变得更激昂。')
  }
  rules.push('开头：' + (s.opener && s.opener.question ? '用提问开场' : s.opener && s.opener.number ? '用数字或序号开场' : '直接给结论开场') + '。')
  rules.push('结尾：' + (s.ending && s.ending.action ? '落在一个具体动作上' : '收在一句判断上') + '。')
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
  return rules
}

/**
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
  return out.join('\n')
}

/** 组装改写 prompt：约束 + 样本 + 目标正文。 */
function buildStylePrompt(profile, target) {
  var rules = styleRules(profile)
  var samples = (profile.stats && profile.stats.samples) || profile.samples || []
  var lines = []
  lines.push('下面这段是要改写的正文。请只改语气和节奏，事实、数据、结构、观点一律不动。')
  lines.push('')
  lines.push('## 必须遵守的写作习惯（来自我过去的文章统计）')
  rules.forEach(function (rule, i) { lines.push((i + 1) + '. ' + rule) })
  lines.push('')
  if (samples.length) {
    lines.push('## 我写过的原文（只学语气，不要照抄内容）')
    samples.forEach(function (sample, i) {
      lines.push('--- 样本 ' + (i + 1) + ' ---')
      lines.push(sample)
      lines.push('')
    })
  }
  lines.push('## 待改写的正文')
  lines.push(String(target || '').trim())
  lines.push('')
  lines.push('## 输出要求')
  lines.push('- 直接给改写后的全文，不要解释改了什么；')
  lines.push('- 保留原有的标题层级、列表、引用、代码块；')
  lines.push('- 不要新增事实，不要删除论点。')
  return lines.join('\n')
}
