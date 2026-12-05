# -*- coding: utf-8 -*-
"""移植「标题装饰」：vendor/heading.js + 解析 ::: hdeco / :h[id]: + 渲染接入 + 构建清单。"""
import io
import os
import re
import shutil
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
SRC = r"E:\WorkBuddy\公众号排版\assets\heading.js"
VENDOR = os.path.join(ROOT, "vendor")

# ---------------------------------------------------------------- 1. 复制 heading.js
shutil.copyfile(SRC, os.path.join(VENDOR, "heading.js"))
print("ok vendor/heading.js")

# ---------------------------------------------------------------- 2. markdown.js：hdeco 块 + :h[]
p = os.path.join(VENDOR, "markdown.js")
s = open(p, encoding="utf-8").read()

# 2.1 标记名表
old = "  var PLAIN_MARKS = { kv: 1 };"
new = ("  var PLAIN_MARKS = { kv: 1 };\n"
       "  // 标题装饰：:h[配方id]: 可写在任意标题行内，覆盖该段的全局配方\n"
       "  var HD_MARKS = { h: 1 };")
assert s.count(old) == 1
s = s.replace(old, new)

# 2.2 isMarkName 认识 h
old = "    return nm === 'no' || nm === 'deco' || !!(COLOR_MARKS[nm] || SIZE_MARKS[nm] || PLAIN_MARKS[nm]);"
new = "    return nm === 'no' || nm === 'deco' || !!HD_MARKS[nm] || !!(COLOR_MARKS[nm] || SIZE_MARKS[nm] || PLAIN_MARKS[nm]);"
assert s.count(old) == 1
s = s.replace(old, new)

# 2.3 行内分支：:h[id]: 只作标记
old = "          // ③ 行内美化 / 字号位置（内容再递归解析，所以能互相嵌套）"
new = """          // ②b 标题装饰覆盖 :h[配方id]: —— 只作标记，不产出文字
          if (HD_MARKS[nm]) {
            var hid = mk.body.trim();
            if (hid) { flush(); out.push({ t: 'hdecoI', id: hid }); i += mk.len; continue; }
          }

          // ③ 行内美化 / 字号位置（内容再递归解析，所以能互相嵌套）"""
assert s.count(old) == 1
s = s.replace(old, new)

# 2.4 块级：::: hdeco 配置块
old = """        } else if (decl.indexOf('motion') === 0) {"""
new = """        } else if (decl === 'hdeco') {
          var hdCfg = parseHdeco(body);
          blocks.push({ line: _ln, type: 'hdeco', cfg: hdCfg });
        } else if (decl.indexOf('motion') === 0) {"""
assert s.count(old) == 1
s = s.replace(old, new)

# 2.5 parseHdeco 函数
old = "  /* ---------- 块级解析 ---------- */"
new = """  /* ::: hdeco 配置块：优先整段 JSON；退化成 h2: 配方id 的逐行写法。 */
  function parseHdeco(body) {
    var txt = body.join('\\n').trim();
    if (!txt) return {};
    if (txt.charAt(0) === '{') {
      try {
        var o = JSON.parse(txt);
        return (o && typeof o === 'object') ? o : {};
      } catch (e) { /* 落到逐行写法 */ }
    }
    var out = { levels: {}, recipes: {} };
    txt.split('\\n').forEach(function (line) {
      var p = line.indexOf(':');
      if (p < 1) return;
      var k = line.slice(0, p).trim();
      var v = line.slice(p + 1).trim();
      if (/^h[1-6]$/.test(k)) out.levels[k] = v;
      else if (k === 'recipes') {
        try { out.recipes = JSON.parse(v); } catch (e) { /* 忽略非法配方 */ }
      } else out[k] = v;
    });
    return out;
  }

  /* ---------- 块级解析 ---------- */"""
assert s.count(old) == 1
s = s.replace(old, new)

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok markdown.js")

# ---------------------------------------------------------------- 3. render.js
p = os.path.join(VENDOR, "render.js")
s = open(p, encoding="utf-8").read()

# 3.1 curHdeco 变量
old = "  // 当前正在渲染的块的字号，供序号算 vertical-align（由 renderBlock 在每个分支前设置）"
new = ("  // 当前文档的标题装饰配置（由 renderDetailed 从 ::: hdeco 块汇总），同步渲染期间有效\n"
       "  var curHdeco = null;\n\n"
       "  // 当前正在渲染的块的字号，供序号算 vertical-align（由 renderBlock 在每个分支前设置）")
assert s.count(old) == 1
s = s.replace(old, new)

# 3.2 renderBlocks 跳过配置块
old = "      if (blocks[i].type === 'hdeco') continue;   // 配置块不产出预览节点"
if s.count(old) == 0:
    old2 = "    for (var i = 0; i < blocks.length; i++) {"
    new2 = ("    for (var i = 0; i < blocks.length; i++) {\n"
            "      if (blocks[i].type === 'hdeco') continue;   // 配置块不产出预览节点")
    assert s.count(old2) == 1, s.count(old2)
    s = s.replace(old2, new2)
print("ok render.js 跳过配置块")

# 3.3 标题分支接入 WeHeading
old = """      case 'h': {
        var lv = Math.min(Math.max(b.level, 1), 6);
        // 公众号编辑器标题区已占用 h1，正文内 h1 降级为 h2
        if (lv === 1) lv = 2;
        var st = th['h' + lv] || th.h4;
        curFs = fsOf(st);
        return '<h' + lv + ' style="' + st + '">' + renderInline(b.inline, th) + '</h' + lv + '>';
      }"""
new = """      case 'h': {
        var lv = Math.min(Math.max(b.level, 1), 6);
        // 公众号编辑器标题区已占用 h1，正文内 h1 降级为 h2
        if (lv === 1) lv = 2;
        var st = th['h' + lv] || th.h4;
        curFs = fsOf(st);
        var inner = renderInline(b.inline, th);
        // 单段覆盖：:h[配方id]: 只作用于当前标题
        var override = null;
        for (var hi = 0; hi < b.inline.length; hi++) {
          if (b.inline[hi].t === 'hdecoI') { override = b.inline[hi].id; break; }
        }
        if (typeof WeHeading !== 'undefined' && WeHeading && WeHeading.decorate) {
          return WeHeading.decorate(inner, th, lv, curHdeco, override);
        }
        return '<h' + lv + ' style="' + st + '">' + inner + '</h' + lv + '>';
      }"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
print("ok render.js 标题接入")

# 3.4 行内 hdecoI 不产出文字
old = "        // 行内美化：彩色文字 / 底纹 / 下划线 / 标签 / 渐变高亮"
new = ("        // 标题装饰覆盖标记 :h[id]: 在 renderBlock 里消费，不产出可见文字\n"
       "        case 'hdecoI': break;\n\n"
       "        // 行内美化：彩色文字 / 底纹 / 下划线 / 标签 / 渐变高亮")
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
print("ok render.js 行内标记")

# 3.5 renderDetailed 汇总配置
old = """  function renderDetailed(src, theme, opts) {
    theme = sanitizeTheme(theme);
    var blocks = WeMarkdown.parse(src);"""
new = """  function renderDetailed(src, theme, opts) {
    theme = sanitizeTheme(theme);
    var blocks = WeMarkdown.parse(src);
    curHdeco = null;
    for (var bi = 0; bi < blocks.length; bi++) {
      if (blocks[bi].type === 'hdeco' && typeof WeHeading !== 'undefined' && WeHeading) {
        curHdeco = WeHeading.merge(blocks[bi].cfg);
        break;
      }
    }"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
print("ok render.js 汇总配置")

open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------------------------------------------------------------- 4. build.mjs 清单
b = os.path.join(ROOT, "dev", "build.mjs")
bs = open(b, encoding="utf-8").read()
if "heading.js" not in bs:
    bs = bs.replace("'decorations.js',", "'heading.js',\n    'decorations.js',", 1)
    if "heading.js" not in bs:
        bs = bs.replace("'themes.js'", "'themes.js',\n    'heading.js'", 1)
    open(b, "w", encoding="utf-8", newline="\n").write(bs)
    print("ok build.mjs 加入 heading.js")
else:
    print("build.mjs 已有 heading.js")

print("移植完成")
