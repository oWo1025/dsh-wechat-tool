/* ==========================================================
 * render.js —— 把 AST 渲染成「全内联样式」的 HTML
 * 渲染结果就是最终要复制进公众号的内容，所以这里必须保证：
 *   - 每个元素都自带 style 属性（不依赖任何 class / 继承）
 *   - 不出现微信会过滤的属性
 * ========================================================== */
(function (global) {
  'use strict';

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  /* ---------- 极简代码高亮（只处理通用 token，零依赖） ---------- */
  var HL = {
    comment: '#7d8790', string: '#9ecf9e', keyword: '#e2a0ae',
    number: '#88b5d8', func: '#cfb2dd', punct: '#9aa4ae'
  };
  var KEYWORDS = /\b(var|let|const|function|return|if|else|for|while|do|switch|case|break|continue|new|class|extends|import|export|from|default|try|catch|finally|throw|typeof|instanceof|this|super|async|await|yield|void|delete|in|of|true|false|null|undefined|def|self|None|True|False|elif|lambda|pass|with|as|print|public|private|static|void|int|float|double|boolean|string|String|number|interface|type|enum|implements|readonly|namespace|declare)\b/g;

  // 占位符必须全用字母：用数字会被下面的「数字高亮」正则吃掉
  function encIdx(n) {
    var s = '';
    do { s = String.fromCharCode(97 + (n % 26)) + s; n = Math.floor(n / 26); } while (n > 0);
    return s;
  }
  function decIdx(s) {
    var n = 0;
    for (var i = 0; i < s.length; i++) n = n * 26 + (s.charCodeAt(i) - 97);
    return n;
  }

  function highlight(code) {
    var store = [];
    function stash(html) {
      var i = store.push(html) - 1;
      return '\u0001' + encIdx(i) + '\u0001';
    }

    var s = code;
    // 1. 先抽出注释与字符串（避免内部关键字被二次着色）
    s = s.replace(/(\/\*[\s\S]*?\*\/|\/\/[^\n]*|#[^\n]*|--[^\n]*)/g, function (m) {
      return stash('<span style="color:' + HL.comment + ';">' + m + '</span>');
    });
    s = s.replace(/("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)/g, function (m) {
      return stash('<span style="color:' + HL.string + ';">' + m + '</span>');
    });
    // 2. 转义（注意 ' -> &#39; 含数字，下面的数字正则必须避开实体）
    s = esc(s);
    // 3. 数字 / 关键字 / 函数名
    s = s.replace(/(^|[^\w#;])(\d+(?:\.\d+)?)(?![\w;])/g, function (m, p1, p2) {
      return p1 + '<span style="color:' + HL.number + ';">' + p2 + '</span>';
    });
    s = s.replace(KEYWORDS, function (m) { return '<span style="color:' + HL.keyword + ';">' + m + '</span>'; });
    s = s.replace(/\b([a-zA-Z_$][\w$]*)\s*(?=\()/g, '<span style="color:' + HL.func + ';">$1</span>');
    // 4. 还原占位符
    s = s.replace(/\u0001([a-z]+)\u0001/g, function (m, c) { return store[decIdx(c)]; });
    return s;
  }

  // 当前文档的标题装饰配置（由 renderDetailed 从 ::: hdeco 块汇总），同步渲染期间有效
  var curHdeco = null;

  // 当前正在渲染的块的字号，供序号算 vertical-align（由 renderBlock 在每个分支前设置）
  var curFs = 15;

  /* ---------- 颜色写法解析 ---------- */
  // auto 计数器：同一块内按出现顺序轮转，块与块之间重置（见 renderBlocks）。
  // 序号和行内美化（:color / :bg / :ul / :tag / :kv）共用同一套写法。
  var autoSeq = 0;
  function colorSpec(spec, th) {
    if (!spec) return null;
    var pal = th.palette || [];
    if (spec === 'auto') {
      if (!pal.length) return null;
      return pal[(autoSeq++) % pal.length];
    }
    if (/^\d+$/.test(spec)) {
      var n = parseInt(spec, 10);
      return (n >= 1 && n <= pal.length) ? pal[n - 1] : null;
    }
    if (/^#[0-9a-fA-F]{3}$/.test(spec) || /^#[0-9a-fA-F]{6}$/.test(spec)) return spec;
    return null;
  }

  /* ---------- 序号几何 ----------
   * 序号是「正方形盒子 + line-height 居中」，line-height 必须等于内容盒高度：
   *   - 实心圆 / 方块 / 淡色圆：无边框，内容盒 = side
   *   - 空心圆：border 1px + box-sizing:border-box，内容盒 = side - 2
   * 之前写死 line-height:side，空心圆的内容盒只有 side-2，
   * 文字因此比盒中心低 1px（实测 1.5px）—— 这就是「空心圆看着不在正中心」的原因。
   * 不要在 line-height 上再加「光学补偿」：把 22px 盒子放大 5 倍做的定标实验显示，
   * line-height = 内容盒高度时数字墨迹中心与盒中心偏差 0.05px，已经是对的；
   * 真实 12px 下量到的 ±0.5px 是字形被吸附到整像素造成的假象（见 tools/e2e-style.js）。
   */

  /* 序号盒是固定边长（20 / 22px），周围文字字号却随块变化（标题 18 / 正文 15 / 引用 14）。
   * vertical-align:middle 是按「基线 + 半个 x 高度」对齐，中文没有 x 高度概念，
   * 实测序号盒中心会比周围中文的墨迹中心低 1~2px，且字号越大偏低越多。
   * 所以改成一个按当前块字号算出来的 px 上移量，推导：
   *     上移量 = 中文墨迹中心(相对基线) − 序号盒中心(相对基线)
   *            = 墨迹高差 / 2 − 字体盒高差 / 2
   * 用 deviceScaleFactor=6 的截图逐像素标定（见 tools/e2e-style.js 的 B 组），
   * 14 / 15 / 16 / 18px 的实测零偏差点基本落在一条直线上，线性拟合得
   *     上移量 ≈ 0.36 × 字号 − 5.09
   * 14px 算出来是负的，夹到 0（引用、表格正文本来就矮，序号不用抬）。
   * 字号变大时上移量变大是符合直觉的：序号盒高度不变，文字墨迹变高，
   * 盒中心自然要往上挪才能和文字墨迹中心重合。
   */
  function badgeAv(fs) {
    var v = 0.36 * (fs || 15) - 5.09;
    if (v < 0) v = 0;
    if (v > 3) v = 3;
    return Math.round(v * 100) / 100;
  }

  // 从一段内联样式里取字号（序号算垂直对齐要用）
  function fsOf(style) {
    var m = /font-size:\s*([\d.]+)px/.exec(style || '');
    return m ? parseFloat(m[1]) : 15;
  }

  /* ---------- 行内 ---------- */
  function renderInline(tokens, th) {
    var out = '';
    for (var i = 0; i < tokens.length; i++) {
      var t = tokens[i];
      switch (t.t) {
        case 'text':
          out += esc(t.v).replace(/\n/g, '<br/>');
          break;
        case 'strong': out += '<strong style="' + th.strong + '">' + renderInline(t.c, th) + '</strong>'; break;
        case 'em': out += '<em style="' + th.em + '">' + renderInline(t.c, th) + '</em>'; break;
        case 'del': out += '<span style="' + th.del + '">' + renderInline(t.c, th) + '</span>'; break;
        case 'mark': out += '<span style="' + th.mark + '">' + renderInline(t.c, th) + '</span>'; break;
        case 'code': out += '<code style="' + th.codeInline + '">' + esc(t.v) + '</code>'; break;
        case 'br': out += '<br/>'; break;
        case 'link':
          out += '<a href="' + esc(t.href) + '" style="' + th.link + '">' + renderInline(t.c, th) + '</a>';
          break;
        case 'img':
          out += '<img src="' + esc(t.src) + '" alt="' + esc(t.alt) + '" style="' + th.img + 'display:inline-block;max-width:100%;"/>';
          break;
        case 'decoI': {
          var dfn = WeDecorations.getFn(t.id);
          if (dfn) out += '<span style="' + th.decoInline + '">' + dfn(th.colors.main, th.colors.line) + '</span>';
          break;
        }
        // 标题装饰覆盖标记 :h[id]: 在 renderBlock 里消费，不产出可见文字
        case 'hdecoI': break;

        // 行内美化：彩色文字 / 底纹 / 下划线 / 标签 / 渐变高亮
        case 'icss': {
          var ihex = colorSpec(t.color, th) || th.colors.main;
          if (t.kind === 'grad') {
            // 支持双色：:grad[@1>@3:文字]: 从 @1 渐变到 @3；只有一个颜色时退化为同色深浅
            var gSpec = String(t.color || '')
            var gFrom = ihex
            var gTo = ihex
            if (gSpec.indexOf('>') > -1) {
              var gParts = gSpec.split('>')
              // 解析器只剥掉了第一个 @，第二段可能还带着 @，这里统一去掉
              var gA = gParts[0].trim().replace(/^@/, '')
              var gB = gParts[1].trim().replace(/^@/, '')
              gFrom = colorSpec(gA, th) || th.colors.main
              gTo = colorSpec(gB, th) || gFrom
            }
            var gbg = 'linear-gradient(100deg,' + rgbaOf(gFrom, 0.55) + ',' + rgbaOf(gTo, 0.28) + ')';
            out += '<span style="background:' + gbg + ';padding:1px 4px;border-radius:3px;color:#3f3f46;">' +
              renderInline(t.c, th) + '</span>';
          } else {
            out += '<span style="' + WeThemes.inlineStyle(t.kind, ihex) + '">' + renderInline(t.c, th) + '</span>';
          }
          break;
        }

        // 标签·值对：左淡右实，拼成一个整块
        case 'kv': {
          var khex = colorSpec(t.color, th) || th.colors.main;
          out += '<span style="' + WeThemes.inlineStyle('kvL', khex) + '">' + renderInline(t.l, th) + '</span>' +
            '<span style="' + WeThemes.inlineStyle('kvR', khex) + '">' + renderInline(t.v, th) + '</span>';
          break;
        }
        // 字号 / 上下标
        case 'sz': {
          var szs = (th.inlineSz && th.inlineSz[t.mode]) || '';
          out += szs ? '<span style="' + szs + '">' + renderInline(t.c, th) + '</span>' : renderInline(t.c, th);
          break;
        }
        case 'badge': {
          var bst = t.style || 'circle';
          var bhex = colorSpec(t.color, th);
          var bbase;
          if (bhex && WeThemes.badgeStyle) bbase = WeThemes.badgeStyle(bst, bhex);
          else {
            var bkey = 'badge' + bst.charAt(0).toUpperCase() + bst.slice(1);
            bbase = th[bkey] || th.badgeCircle;
          }
          var btxt = String(t.v == null ? '' : t.v);
          var bva = 'vertical-align:' + badgeAv(curFs) + 'px;';
          var bsize;
          if (bst === 'tag' || bst === 'plain') {
            bsize = bva + 'font-size:13px;';
          } else {
            // 圆形 / 方形：按字数算边长，保证是正圆而不是椭圆
            var side = Math.max(20, Math.ceil(btxt.length * 7) + 8);
            var bbw = (bst === 'outline') ? 1 : 0;   // 只有空心圆有边框
            var blh = side - bbw * 2;                // = 内容盒高度（见上方注释）
            bsize = bva + 'width:' + side + 'px;height:' + side + 'px;line-height:' + blh + 'px;font-size:' +
              (btxt.length > 2 ? 11 : 12) + 'px;';
          }
          out += '<span style="' + th.badge + bsize + bbase + '">' + esc(btxt) + '</span>';
          break;
        }
      }
    }
    return out;
  }

  /* ---------- 块级 ---------- */
  // 在每个顶层块的起始标签上注入 data-b="块索引"。
  // 仅用于「体检定位」把预览节点映射回 Markdown 行；
  // 复制到剪贴板前会被 previewHTML() 剥离，不会流出去。
  function tagBlock(html, idx) {
    if (!html) return html;
    var m = /^<([a-zA-Z][\w-]*)/.exec(html);
    if (!m) return html;
    return html.slice(0, m[0].length) + ' data-b="' + idx + '"' + html.slice(m[0].length);
  }

  // 块级装饰的「水平位置」不能只押在父级 text-align 上（2026-11-06 实测）：
  // section 带 text-align:center + 子级 svg 是 inline-block 时，一旦某个环节把
  // text-align 清掉，svg 会直接掉到最左边（左右间距 0 / 165px）——这正是
  // 「本地居中、线上靠左」的成因。这里让 svg 自己 display:block 并用 auto
  // 外边距落位，父级 text-align 保留作第二道保险（svg 的 style 万一被整体
  // 剥掉，它退回 inline，又能被 text-align 拽回中间）。
  function decoAlign(html, align) {
    if (!html) return html;
    var i = html.indexOf('<svg');
    if (i < 0) return html;
    var end = html.indexOf('>', i);
    if (end < 0) return html;
    var st = align === 'left' ? 'display:block;margin-left:0;margin-right:auto;'
      : align === 'right' ? 'display:block;margin-left:auto;margin-right:0;'
        : 'display:block;margin:0 auto;';
    var head = html.slice(i, end).replace(/\sstyle="[^"]*"/i, '');
    var selfClose = /\/\s*$/.test(head);
    if (selfClose) head = head.replace(/\/\s*$/, '').replace(/\s*$/, '');
    return html.slice(0, i) + head + ' style="' + st + '"' + (selfClose ? '/' : '') + html.slice(end);
  }

  function renderBlocks(blocks, th, opts) {
    opts = opts || {};
    var out = '';
    for (var i = 0; i < blocks.length; i++) {
      if (blocks[i].type === 'hdeco') continue;   // 配置块不产出预览节点
      var last = (i === blocks.length - 1);
      autoSeq = 0;   // 每块重置：同一段 / 同一条列表里 @auto 从第 1 色开始
      var h = renderBlock(blocks[i], th, { inBox: opts.inBox, last: last });
      out += opts.tag === false ? h : tagBlock(h, i);
    }
    return out;
  }

  // #rrggbb → rgba()：渐变高亮需要半透明色
  function rgbaOf(hex, alpha) {
    var h = String(hex || '').replace('#', '');
    if (h.length === 3) h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
    if (h.length !== 6) return hex;
    var r = parseInt(h.slice(0, 2), 16);
    var g = parseInt(h.slice(2, 4), 16);
    var b = parseInt(h.slice(4, 6), 16);
    if (isNaN(r) || isNaN(g) || isNaN(b)) return hex;
    return 'rgba(' + r + ',' + g + ',' + b + ',' + alpha + ')';
  }

  function renderBlock(b, th, ctx) {
    ctx = ctx || {};
    var pStyle = ctx.inBox ? (ctx.last ? 'margin:0;' : 'margin:0 0 10px;') + baseOf(th.p) : th.p;
    var boxColor = ctx.boxText || '';

    switch (b.type) {
      case 'h': {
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
      }

      case 'p':
        curFs = fsOf(th.p);
        return '<p style="' + pStyle + (boxColor || '') + '">' + renderInline(b.inline, th) + '</p>';
      // 动态 SVG：交给主题上的 motion(id) 解析器输出（客户端会把用户上传的动画挂上去）
      case 'motion': {
        if (typeof th.motion !== 'function') return '';
        var moHtml = th.motion(String(b.id || ''));
        return moHtml || '';
      }

      // 章节头：巨号数字 + PART 小标签 + 标题 + 胶囊下划线（照原文实测参数）
      case 'chapter': {
        var chBase = (th.palette && th.palette[3]) || th.colors.line || '#dab196';
        var chAccent = (th.palette && th.palette[0]) || th.colors.main || '#c9643e';
        // 不再用固定高度裁切：之前 70px + overflow:hidden 会把数字底部切掉，
        // 又能看到一截空白。现在数字完整显示，靠标题的负上边距压上去。
        var chOverlap = typeof b.overlap === 'number' ? b.overlap : 20;
        var chWrap = 'margin:48px 0 26px;';
        var chLine = 'margin:0;line-height:0.86;white-space:nowrap;overflow:visible;';
        var chBig = 'font-size:92px;line-height:0.82;font-weight:900;font-style:italic;letter-spacing:-3px;' +
          'color:' + chBase + ';font-family:Helvetica,Arial,sans-serif;';
        var chLabel = 'font-size:11px;font-weight:800;letter-spacing:3px;color:' + chAccent +
          ';margin-left:14px;vertical-align:30px;';
        var chTitleWrap = 'margin:' + (-chOverlap) + 'px 0 0 10px;';
        var chTitle = 'margin:0;font-size:23px;font-weight:900;color:' + (th.colors.title || th.colors.main) +
          ';line-height:1.4;';

        // 下划线：72×6 胶囊，底色 + 左侧圆头强调色 + 一排 1.5px 宽的 rect 做渐变过渡
        var w = 72, h = 6, step = 1.5, segs = '', total = 0;
        for (var x = 6; x < w - 6; x += step) {
          var op = Math.max(0.06, 0.99 - (x / w) * 1.35);
          segs += '<rect x="' + x + '" y="0" width="' + step + '" height="' + h + '" fill="' + chAccent +
            '" fill-opacity="' + op.toFixed(3) + '" shape-rendering="crispEdges"></rect>';
          total += 1;
        }
        var underline = '<section style="margin-top:12px;line-height:0;">' +
          '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 6" width="72" height="6" ' +
          'style="display:inline-block;overflow:visible;">' +
          '<rect x="0" y="0" width="72" height="6" rx="3" fill="' + chBase + '"></rect>' +
          '<rect x="0" y="0" width="6" height="6" rx="3" fill="' + chAccent + '"></rect>' +
          segs +
          '</svg></section>';

        return '<section style="' + chWrap + '"><p style="' + chLine + '">' +
          '<span style="' + chBig + '">' + esc(String(b.value || '01')) + '</span>' +
          (b.label ? '<span style="' + chLabel + '">' + esc(String(b.label)) + '</span>' : '') +
          '</p>' +
          '<section style="' + chTitleWrap + '">' +
          (b.title ? '<p style="' + chTitle + '">' + esc(String(b.title)) + '</p>' : '') +
          underline +
          '</section></section>';
      }

      // 巨型序号：92px 斜体 + 负字距，右侧可挂一行小标签（仿爆款排版）
      case 'num': {
        var numColor = (th.palette && th.palette[3]) || th.colors.line || th.colors.sub;
        // 单独使用时不再裁切：之前固定 height:70px + overflow:hidden 是为了和标题重叠，
        // 但那只有 ::: chapter 才需要；裸用 ::: num 会把数字底部切掉、还留一行空白。
        var numStyle = 'display:block;margin:44px 0 6px;';
        var lineStyle = 'margin:0 0 0 -3px;line-height:0.9;white-space:nowrap;overflow:visible;text-align:left;';
        var bigStyle = 'font-size:92px;line-height:0.82;font-weight:900;font-style:italic;letter-spacing:-3px;' +
          'color:' + numColor + ';font-family:Helvetica,Arial,sans-serif;';
        var labelStyle = 'margin-left:12px;font-size:11px;font-weight:800;letter-spacing:1.5px;' +
          'vertical-align:26px;color:' + th.colors.sub + ';';
        return '<section style="' + numStyle + '"><p style="' + lineStyle + '"><span style="' + bigStyle + '">' +
          esc(String(b.value || '01')) + '</span>' +
          (b.label ? '<span style="' + labelStyle + '">' + esc(String(b.label)) + '</span>' : '') +
          '</p></section>';
      }


      case 'quote': {
        var inner = '';
        curFs = fsOf(th.quoteP);
        for (var q = 0; q < b.blocks.length; q++) {
          var bb = b.blocks[q];
          if (bb.type === 'p') inner += '<p style="' + (q === b.blocks.length - 1 ? 'margin:0;' : 'margin:0 0 8px;') + baseOf(th.quoteP) + '">' + renderInline(bb.inline, th) + '</p>';
          else inner += renderBlock(bb, th, {});
        }
        return '<section style="' + th.quote + '">' + inner + '</section>';
      }

      case 'list': {
        var tag = b.ordered ? 'ol' : 'ul';
        var items = '';
        curFs = fsOf(th.li);
        for (var i = 0; i < b.items.length; i++) {
          var it = b.items[i];
          var prefix = '';
          if (it.task !== null && it.task !== undefined) {
            prefix = it.task
              ? '<span style="color:' + th.colors.main + ';margin-right:4px;">\u2611</span>'
              : '<span style="color:' + th.colors.sub + ';margin-right:4px;">\u2610</span>';
          }
          items += '<li style="' + th.li + (ctx.boxText || '') + '">' + prefix + renderInline(it.inline, th) + '</li>';
        }
        return '<' + tag + ' style="' + th.list + '">' + items + '</' + tag + '>';
      }

      case 'code': {
        var lang = b.lang ? '<span style="' + th.codeLang + '">' + esc(b.lang.toUpperCase()) + '</span>' : '';
        return '<pre style="' + th.codeBlock + '">' + lang + highlight(b.text) + '</pre>';
      }

      case 'table': {
        var h = '<tr>';
        curFs = fsOf(th.table);   // th/td 自己不带 font-size，字号在 table 上
        for (var c = 0; c < b.head.length; c++) h += '<th style="' + th.th + '">' + renderInline(WeMarkdown.parseInline(b.head[c]), th) + '</th>';
        h += '</tr>';
        var body = '';
        for (var r = 0; r < b.rows.length; r++) {
          body += '<tr>';
          for (var c2 = 0; c2 < b.rows[r].length; c2++) {
            body += '<td style="' + th.td + '">' + renderInline(WeMarkdown.parseInline(b.rows[r][c2]), th) + '</td>';
          }
          body += '</tr>';
        }
        return '<table style="' + th.table + '"><thead>' + h + '</thead><tbody>' + body + '</tbody></table>';
      }

      case 'image': {
        var cap = b.alt ? '<p style="' + th.caption + '">' + esc(b.alt) + '</p>' : '';
        return '<section style="' + th.imgWrap + '"><img src="' + esc(b.src) + '" style="' + th.img + '"/>' + cap + '</section>';
      }

      case 'divider':
        return '<section style="' + (th.divider[b.style] || th.divider.line) + '"></section>';

      case 'deco': {
        var fn = WeDecorations.getFn(b.id);
        if (!fn) return '';
        var dwrap = b.align === 'left' ? th.decoWrapLeft : (b.align === 'right' ? th.decoWrapRight : th.decoWrap);
        return '<section style="' + dwrap + '">' + decoAlign(fn(th.colors.main, th.colors.line), b.align) + '</section>';
      }

      case 'box': {
        var kind = b.kind || 'card';
        var boxSt = th.box[kind] || th.box.card;
        var txtSt = th.boxText[kind] || '';
        var kids = '';
        for (var k = 0; k < b.blocks.length; k++) {
          kids += renderBlock(b.blocks[k], th, { inBox: true, last: (k === b.blocks.length - 1), boxText: txtSt });
        }
        return '<section style="' + boxSt + '">' + kids + '</section>';
      }

      default:
        return '';
    }
  }

  // 取某段样式里除 margin 之外的部分（用于容器内重写间距）
  function baseOf(style) {
    return style.replace(/margin:[^;]*;?/g, '').replace(/^\s+/, '');
  }

  // 防御：style 属性用双引号包裹，值里再出现双引号会提前截断属性，
  // 导致该元素后面的所有样式全部失效。这里统一降级成单引号。
  function sanitizeTheme(th) {
    // 数组要整体保留（序号配色方案 palette 就是字符串数组）。
    // 若按普通对象递归，会变成 {0:'#..',1:'#..'}，palette.length 丢失 → @auto 直接失效。
    if (Array.isArray(th)) {
      return th.map(function (v) { return (typeof v === 'string') ? v.replace(/"/g, "'") : v; });
    }
    var out = {}, k, v;
    for (k in th) {
      if (!Object.prototype.hasOwnProperty.call(th, k)) continue;
      v = th[k];
      if (typeof v === 'string') out[k] = v.replace(/"/g, "'");
      else if (v && typeof v === 'object') out[k] = sanitizeTheme(v);
      else out[k] = v;
    }
    return out;
  }

  // 详细版：同时返回块数组（含每块源文起始行），供体检定位使用
  function renderDetailed(src, theme, opts) {
    theme = sanitizeTheme(theme);
    var blocks = WeMarkdown.parse(src);
    curHdeco = null;
    for (var bi = 0; bi < blocks.length; bi++) {
      if (blocks[bi].type === 'hdeco' && typeof WeHeading !== 'undefined' && WeHeading) {
        curHdeco = WeHeading.merge(blocks[bi].cfg);
        break;
      }
    }
    var inner = renderBlocks(blocks, theme, { tag: !(opts && opts.tag === false) });
    return {
      html: '<section style="' + theme.page + '">' + inner + '</section>',
      blocks: blocks
    };
  }

  function render(src, theme, opts) {
    return renderDetailed(src, theme, opts).html;
  }

  global.WeRender = { render: render, renderDetailed: renderDetailed, esc: esc, highlight: highlight };
})(window);
