/* ==========================================================
 * markdown.js —— 精简 Markdown 解析器（零依赖）
 * 输出一个 block 数组（AST），再由 render.js 套内联样式渲染
 * 只支持微信场景用得到的语法子集，不支持嵌套列表 / HTML 混排
 * ========================================================== */
(function (global) {
  'use strict';

  /* ---------- 行内解析 ---------- */

  // :no[样式@色:数字]: 支持的样式。@色 可省略，省略时用主题主色（向后兼容）。
  // 样式名写错时退回实心圆并把整串当数字，不静默吞掉。
  var BADGE_STYLES = ['circle', 'soft', 'outline', 'square', 'tag', 'plain'];

  // 行内美化标记：统一写法 :name[@色:内容]:
  //   @色 可省略（跟随主题主色），也可以用 @1 / @auto 取「序号配色方案」
  //   color 彩色文字 / bg 淡色底纹 / ul 彩色下划线 / tag 圆角标签
  //   kv 标签·值对（写成 :kv[标签|值]:）
  //   big 放大 / small 缩小 / sup 上标 / sub 下标
  var COLOR_MARKS = { color: 1, bg: 1, ul: 1, tag: 1, grad: 1 };
  var SIZE_MARKS = { big: 1, small: 1, sup: 1, sub: 1 };
  var PLAIN_MARKS = { kv: 1 };
  // 标题装饰：:h[配方id]: 可写在任意标题行内，覆盖该段的全局配方
  var HD_MARKS = { h: 1 };

  /* ---------- 行内标记的「括号配对」提取 ----------
   * 旧实现是 /:name\[([^\]]*)\]:/，内容里的 [^\]]* 撞到第一个 ] 就停，
   * 于是 :ul[@3::big[文字]:]: 外层只吃到「@3::big[文字」，内层标记被当字面量渲染。
   * 现在改成配对扫描，内容里能嵌套**任意**其它行内标记（层数不限）：
   *   :ul[@3::big[重点]:]:          放大 + 下划线
   *   :bg[@1::ul[@2:文字]:]:         底纹 + 下划线 + 彩色
   *   :big[:big[更大]:]:            连续两级 = 1.15²
   * 兼容性关键：**只有「已知标记名 + [」才被当成嵌套整段跳过**，
   * 内容里普通的方括号（:ul[数组 a[0]:]）不参与配对，旧写法不受影响。
   * 返回 { name, body, len }（len 含结尾的 ']:'），不是完整标记则返回 null 回落成普通文本。
   */
  function isMarkName(nm) {
    return nm === 'no' || nm === 'deco' || !!HD_MARKS[nm] || !!(COLOR_MARKS[nm] || SIZE_MARKS[nm] || PLAIN_MARKS[nm]);
  }

  // 在 s[start] === '[' 处找它配对的 ']'；找不到返回 -1
  function findClose(s, start) {
    var i = start + 1;
    while (i < s.length) {
      var ch = s.charAt(i);
      if (ch === '\\') { i += 2; continue; }        // 转义字符不参与配对
      if (ch === ']') return i;
      if (ch === ':') {                              // 内层标记：整段跳过，它的 ] 不算我的
        var inner = matchMark(s.slice(i));
        if (inner && isMarkName(inner.name.toLowerCase())) { i += inner.len; continue; }
      }
      i++;
    }
    return -1;
  }

  function matchMark(rest) {
    var m = /^:([a-zA-Z]+)\[/.exec(rest);
    if (!m) return null;
    var close = findClose(rest, m[0].length - 1);
    if (close < 0 || rest.charAt(close + 1) !== ':') return null;
    return { name: m[1], body: rest.slice(m[0].length, close), len: close + 2 };
  }

  // 找「最外层」的分隔符（:kv[标签|值]: 用，内层标记里的 | 不算）
  function topLevelIndex(str, sep) {
    var i = 0;
    while (i < str.length) {
      var ch = str.charAt(i);
      if (ch === '\\') { i += 2; continue; }
      if (ch === sep) return i;
      if (ch === ':') {
        var inner = matchMark(str.slice(i));
        if (inner && isMarkName(inner.name.toLowerCase())) { i += inner.len; continue; }
      }
      i++;
    }
    return -1;
  }

  function parseInline(src) {
    if (!src) return [];
    var out = [];
    var buf = '';
    var i = 0;

    function flush() {
      if (buf) { out.push({ t: 'text', v: buf }); buf = ''; }
    }

    while (i < src.length) {
      var c = src[i];
      var rest = src.slice(i);
      var m;

      // 转义
      if (c === '\\' && i + 1 < src.length) { buf += src[i + 1]; i += 2; continue; }

      // 行内标记统一入口（括号配对，支持任意嵌套）
      //   :deco[id]: 行内装饰 / :no[样式@色:文字]: 序号 / :color :bg :ul :tag :kv / :big :small :sup :sub
      if (c === ':') {
        var mk = matchMark(rest);
        if (mk) {
          var nm = mk.name.toLowerCase();

          // ① 行内装饰 :deco[id]: —— 可以放在标题 / 段首 / 列表项里的任意位置
          if (nm === 'deco') {
            var did = mk.body.trim();
            if (did) { flush(); out.push({ t: 'decoI', id: did }); i += mk.len; continue; }
          }

          // ② 行内序号 :no[circle:03]: —— 样式段可省略，省略时是实心圆
          if (nm === 'no') {
            var raw = mk.body.trim(), sty = 'circle', txt = raw, okBadge = true, col = '';
            var ci = raw.indexOf(':');
            if (ci > 0) {
              var head = raw.slice(0, ci).trim();
              txt = raw.slice(ci + 1).trim();
              // 「样式@颜色」：@ 后可以是方案第 n 色（1 起）、#hex，或 auto（块内自动轮转）
              var at = head.indexOf('@');
              var s2 = (at > -1 ? head.slice(0, at) : head).trim().toLowerCase();
              if (at > -1) col = head.slice(at + 1).trim();
              if (s2 === '') s2 = 'circle';   // :no[@2:01]: 只给颜色不给样式
              // 样式名认识才当标记处理；不认识就原样显示，方便用户发现写错
              if (BADGE_STYLES.indexOf(s2) > -1) sty = s2;
              else okBadge = false;
            }
            // txt 为空说明是 :no[]: / :no[cicle:]: 这类退化写法，回落成普通文本更好排查
            if (okBadge && txt) { flush(); out.push({ t: 'badge', style: sty, v: txt, color: col }); i += mk.len; continue; }
          }

          // ②b 标题装饰覆盖 :h[配方id]: —— 只作标记，不产出文字
          if (HD_MARKS[nm]) {
            var hid = mk.body.trim();
            if (hid) { flush(); out.push({ t: 'hdecoI', id: hid }); i += mk.len; continue; }
          }

          // ③ 行内美化 / 字号位置（内容再递归解析，所以能互相嵌套）
          if (COLOR_MARKS[nm] || SIZE_MARKS[nm] || PLAIN_MARKS[nm]) {
            var mCol = '', bodyArg = mk.body;
            var c2 = mk.body.indexOf(':');
            if (c2 > -1) {
              var head2 = mk.body.slice(0, c2).trim();
              // 只有 @ / # 开头才当颜色，避免把「:tag[提示: 注意]:」这种正常文字吃掉
              // @ 要去掉（render 里的 colorSpec 认的是 auto / 数字），# 要保留（认的是 #hex）
              if (head2.charAt(0) === '@') { mCol = head2.slice(1); bodyArg = mk.body.slice(c2 + 1); }
              else if (head2.charAt(0) === '#') { mCol = head2; bodyArg = mk.body.slice(c2 + 1); }
            }
            flush();
            if (PLAIN_MARKS[nm]) {
              var bar = topLevelIndex(bodyArg, '|');
              var lab = bar > -1 ? bodyArg.slice(0, bar) : bodyArg;
              var val = bar > -1 ? bodyArg.slice(bar + 1) : '';
              out.push({ t: 'kv', color: mCol, l: parseInline(lab.trim()), v: parseInline(val.trim()) });
            } else if (COLOR_MARKS[nm]) {
              out.push({ t: 'icss', kind: nm, color: mCol, c: parseInline(bodyArg.trim()) });
            } else {
              out.push({ t: 'sz', mode: nm, c: parseInline(bodyArg.trim()) });
            }
            i += mk.len; continue;
          }
        }
      }

      // 行内代码 `code`
      if (c === '`') {
        m = /^(`+)([\s\S]*?)\1/.exec(rest);
        if (m) { flush(); out.push({ t: 'code', v: m[2].replace(/^ | $/g, '') }); i += m[0].length; continue; }
      }

      // 图片 ![alt](src)
      if (src.indexOf('![', i) === i) {
        m = /^!\[([^\]\n]{0,300})\]\(\s*([^)\s]{0,2000})/.exec(rest);
        if (m) { flush(); out.push({ t: 'img', alt: m[1], src: m[2] }); i += m[0].length + (rest[m[0].length] === ')' ? 1 : 0); continue; }
      }

      // 链接 [text](href)
      if (c === '[') {
        m = /^\[([^\]\n]{0,300})\]\(\s*([^)\s]{0,2000})/.exec(rest);
        if (m) { flush(); out.push({ t: 'link', href: m[2], c: parseInline(m[1]) }); i += m[0].length + (rest[m[0].length] === ')' ? 1 : 0); continue; }
      }

      // 加粗 **x** / __x__
      if (rest.indexOf('**') === 0 || rest.indexOf('__') === 0) {
        var d = src.substr(i, 2);
        var end = src.indexOf(d, i + 2);
        if (end > i + 2) { flush(); out.push({ t: 'strong', c: parseInline(src.slice(i + 2, end)) }); i = end + 2; continue; }
      }

      // 删除线 ~~x~~
      if (rest.indexOf('~~') === 0) {
        var ed = src.indexOf('~~', i + 2);
        if (ed > i + 2) { flush(); out.push({ t: 'del', c: parseInline(src.slice(i + 2, ed)) }); i = ed + 2; continue; }
      }

      // 高亮 ==x==
      if (rest.indexOf('==') === 0) {
        var eh = src.indexOf('==', i + 2);
        if (eh > i + 2) { flush(); out.push({ t: 'mark', c: parseInline(src.slice(i + 2, eh)) }); i = eh + 2; continue; }
      }

      // 斜体 *x* / _x_
      if (c === '*' || c === '_') {
        var ee = src.indexOf(c, i + 1);
        if (ee > i + 1 && /\S/.test(src.slice(i + 1, ee))) {
          flush(); out.push({ t: 'em', c: parseInline(src.slice(i + 1, ee)) }); i = ee + 1; continue;
        }
      }

      // 手动换行（行尾反斜杠）
      if (c === '\\' && src[i + 1] === '\\') { flush(); out.push({ t: 'br' }); i += 2; continue; }

      buf += c; i++;
    }
    flush();
    return out;
  }

  /* ---------- 工具 ---------- */

  function splitRow(line) {
    var s = line.trim();
    if (s.charAt(0) === '|') s = s.slice(1);
    if (s.charAt(s.length - 1) === '|') s = s.slice(0, -1);
    return s.split('|').map(function (x) { return x.trim(); });
  }

  function isTableSep(line) {
    return /^\|?[\s:-]*-[\s:|-]*\|?$/.test(line.trim()) && line.indexOf('-') > -1;
  }

  /* ::: hdeco 配置块：优先整段 JSON；退化成 h2: 配方id 的逐行写法。 */
  function parseHdeco(body) {
    var txt = body.join('\n').trim();
    if (!txt) return {};
    if (txt.charAt(0) === '{') {
      try {
        var o = JSON.parse(txt);
        return (o && typeof o === 'object') ? o : {};
      } catch (e) { /* 落到逐行写法 */ }
    }
    var out = { levels: {}, recipes: {} };
    txt.split('\n').forEach(function (line) {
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

  /* ---------- 块级解析 ---------- */

  function parse(src) {
    var lines = String(src || '').replace(/\r\n?/g, '\n').split('\n');
    var blocks = [];
    var i = 0;

    while (i < lines.length) {
      var line = lines[i];
      var t = line.trim();

      if (!t) { i++; continue; }

      // 记录本块在源文中的起始行（0 基），供「体检定位」跳回源码用
      var _ln = i;

      // 自定义容器 ::: tip / ::: deco star / ::: card
      if (t.indexOf(':::') === 0) {
        var decl = t.replace(/^:::\s*/, '').trim();
        var body = [];
        i++;
        while (i < lines.length && lines[i].trim().indexOf(':::') !== 0) { body.push(lines[i]); i++; }
        i++; // 跳过结束 :::

        if (decl.indexOf('deco') === 0) {
          var dp = decl.split(/\s+/);
          // ::: deco star left  —— 第 3 段可选，控制块级对齐（默认居中）
          var dpAl = (dp[2] || '').toLowerCase();
          blocks.push({
            line: _ln, type: 'deco', id: dp[1] || 'star',
            align: ['left', 'right', 'center'].indexOf(dpAl) > -1 ? dpAl : 'center'
          });
        } else if (decl.indexOf('divider') === 0) {
          blocks.push({ line: _ln, type: 'divider', style: decl.split(/\s+/)[1] || 'line' });
        } else if (decl === 'hdeco') {
          var hdCfg = parseHdeco(body);
          blocks.push({ line: _ln, type: 'hdeco', cfg: hdCfg });
        } else if (decl.indexOf('motion') === 0) {
          // ::: motion <id>  —— 动态 SVG（由客户端按 id 查表，渲染成 section 包裹的内联 svg）
          var moId = decl.slice(6).trim().split(/\s+/)[0];
          if (moId) blocks.push({ line: _ln, type: 'motion', id: moId });
        } else if (decl.indexOf('chapter') === 0) {
          // ::: chapter 01 | PART 01 | 标题文字
          // 与原文一致：巨号数字 + 右上小标签 + 负上边距贴上去的标题 + 胶囊下划线
          var chParts = decl.slice(7).split('|');
          // 第 4 段可选：标题叠进数字的像素数（0–80，默认 20）
          var chOverlap = parseInt((chParts[3] || '').trim(), 10);
          if (!isFinite(chOverlap)) chOverlap = 20;
          chOverlap = Math.max(0, Math.min(80, chOverlap));
          blocks.push({
            line: _ln,
            type: 'chapter',
            value: (chParts[0] || '01').trim(),
            label: (chParts[1] || '').trim(),
            title: (chParts[2] || '').trim(),
            overlap: chOverlap
          });
        } else if (decl.indexOf('num') === 0) {
          // ::: num 01            —— 巨型序号（92px 斜体，仿爆款排版）
          // ::: num 01 ONE DESK   —— 数字后接一段说明会渲染成旁边的小标签
          var numRest = decl.slice(3).trim();
          var numSp = numRest.indexOf(' ');
          var numVal = numSp > -1 ? numRest.slice(0, numSp) : numRest;
          var numLabel = numSp > -1 ? numRest.slice(numSp + 1).trim() : '';
          blocks.push({ line: _ln, type: 'num', value: numVal || '01', label: numLabel });
        } else if (['tip', 'warn', 'danger', 'note', 'card', 'center'].indexOf(decl) > -1) {
          blocks.push({ line: _ln, type: 'box', kind: decl, blocks: parse(body.join('\n')) });
        } else {
          blocks.push({ line: _ln, type: 'box', kind: 'card', blocks: parse(body.join('\n')) });
        }
        continue;
      }

      // 代码围栏 ```
      if (t.indexOf('```') === 0) {
        var lang = t.slice(3).trim();
        var code = [];
        i++;
        while (i < lines.length && lines[i].trim().indexOf('```') !== 0) { code.push(lines[i]); i++; }
        i++;
        blocks.push({ line: _ln, type: 'code', lang: lang, text: code.join('\n') });
        continue;
      }

      // 标题 # xxx
      var mh = /^(#{1,6})\s+(.*)$/.exec(t);
      if (mh) { blocks.push({ line: _ln, type: 'h', level: mh[1].length, inline: parseInline(mh[2]) }); i++; continue; }

      // 分割线 --- *** ___
      if (/^(-{3,}|\*{3,}|_{3,})$/.test(t)) { blocks.push({ line: _ln, type: 'divider', style: 'line' }); i++; continue; }

      // 引用 > xxx
      if (t.charAt(0) === '>') {
        var q = [];
        while (i < lines.length && lines[i].trim().charAt(0) === '>') {
          q.push(lines[i].trim().replace(/^>\s?/, ''));
          i++;
        }
        blocks.push({ line: _ln, type: 'quote', blocks: parse(q.join('\n')) });
        continue;
      }

      // 表格
      if (t.charAt(0) === '|' && i + 1 < lines.length && isTableSep(lines[i + 1])) {
        var head = splitRow(lines[i]);
        i += 2;
        var rows = [];
        while (i < lines.length && lines[i].trim().charAt(0) === '|') { rows.push(splitRow(lines[i])); i++; }
        blocks.push({ line: _ln, type: 'table', head: head, rows: rows });
        continue;
      }

      // 列表
      var ml = /^([-*+]|\d+[.)])\s+(.*)$/.exec(t);
      if (ml) {
        var ordered = /\d/.test(ml[1]);
        var start = ordered ? parseInt(ml[1], 10) : 1;
        var items = [];
        while (i < lines.length) {
          var mm = /^([-*+]|\d+[.)])\s+(.*)$/.exec(lines[i].trim());
          if (!mm) break;
          var txt = mm[2];
          var task = null;
          var mt = /^\[( |x|X)\]\s*(.*)$/.exec(txt);
          if (mt) { task = mt[1].toLowerCase() === 'x'; txt = mt[2]; }
          items.push({ inline: parseInline(txt), task: task });
          i++;
        }
        blocks.push({ line: _ln, type: 'list', ordered: ordered, start: start, items: items });
        continue;
      }

      // 独占一行的图片
      var mi = /^!\[([^\]]*)\]\(\s*([^)\s]*)\s*\)?\s*$/.exec(t);
      if (mi) { blocks.push({ line: _ln, type: 'image', alt: mi[1], src: mi[2] }); i++; continue; }

      // 段落（连续非空行合并）
      var para = [];
      while (i < lines.length && lines[i].trim() &&
        !/^(#{1,6})\s/.test(lines[i].trim()) &&
        !/^([-*+]|\d+[.)])\s/.test(lines[i].trim()) &&
        !/^>/.test(lines[i].trim()) &&
        !/^```/.test(lines[i].trim()) &&
        !/^:::/.test(lines[i].trim()) &&
        !/^(-{3,}|\*{3,}|_{3,})$/.test(lines[i].trim())) {
        para.push(lines[i].trim());
        i++;
      }
      if (para.length) blocks.push({ line: _ln, type: 'p', inline: parseInline(para.join('\n')) });
    }

    return blocks;
  }

  /* ---------- HTML -> Markdown（粘贴富文本时降级转换） ---------- */

  function htmlToMarkdown(html) {
    var tpl = document.createElement('div');
    tpl.innerHTML = html;

    // 清理微信 / Word 噪声
    var kill = tpl.querySelectorAll('script,style,link,meta,noscript');
    for (var k = 0; k < kill.length; k++) kill[k].parentNode.removeChild(kill[k]);

    function inline(node) {
      var out = '';
      node.childNodes.forEach(function (n) {
        if (n.nodeType === 3) { out += n.nodeValue.replace(/\s+/g, ' '); return; }
        if (n.nodeType !== 1) return;
        var tag = n.tagName.toLowerCase();
        var txt = inline(n);
        if (tag === 'strong' || tag === 'b') out += '**' + txt + '**';
        else if (tag === 'em' || tag === 'i') out += '*' + txt + '*';
        else if (tag === 'del' || tag === 's') out += '~~' + txt + '~~';
        else if (tag === 'code') out += '`' + txt + '`';
        else if (tag === 'br') out += '\\\\\n';
        else if (tag === 'a') out += '[' + txt + '](' + (n.getAttribute('href') || '') + ')';
        else if (tag === 'img') out += '![' + (n.getAttribute('alt') || '') + '](' + (n.getAttribute('src') || '') + ')';
        else out += txt;
      });
      return out;
    }

    var md = '';
    Array.prototype.forEach.call(tpl.children, function (el) {
      var tag = el.tagName.toLowerCase();
      if (/^h[1-6]$/.test(tag)) {
        md += new Array(parseInt(tag[1], 10) + 1).join('#') + ' ' + inline(el).trim() + '\n\n';
      } else if (tag === 'p') {
        var p = inline(el).trim();
        if (p) md += p + '\n\n';
      } else if (tag === 'blockquote') {
        md += inline(el).trim().split('\n').map(function (l) { return '> ' + l; }).join('\n') + '\n\n';
      } else if (tag === 'pre') {
        var code = el.querySelector('code') || el;
        md += '```\n' + code.textContent + '\n```\n\n';
      } else if (tag === 'ul' || tag === 'ol') {
        var idx = 1;
        Array.prototype.forEach.call(el.children, function (li) {
          if (li.tagName.toLowerCase() !== 'li') return;
          var mark = tag === 'ul' ? '- ' : (idx++) + '. ';
          md += mark + inline(li).trim() + '\n';
        });
        md += '\n';
      } else if (tag === 'hr') {
        md += '---\n\n';
      } else if (tag === 'table') {
        Array.prototype.forEach.call(el.querySelectorAll('tr'), function (tr, ri) {
          var cells = [];
          Array.prototype.forEach.call(tr.children, function (td) { cells.push(inline(td).trim()); });
          md += '| ' + cells.join(' | ') + ' |\n';
          if (ri === 0) md += '| ' + cells.map(function () { return '---'; }).join(' | ') + ' |\n';
        });
        md += '\n';
      } else {
        var txt2 = inline(el).trim();
        if (txt2) md += txt2 + '\n\n';
      }
    });

    return md.replace(/\n{3,}/g, '\n\n').trim() + '\n';
  }

  global.WeMarkdown = { parse: parse, parseInline: parseInline, htmlToMarkdown: htmlToMarkdown };
})(window);
