/* ==========================================================
 * heading.js —— 标题装饰的声明式渲染器
 *
 * 设计原则：
 * 1. 标题装饰是独立维度，不是「又一套模板」：主题 tokens + 配方 + 全文模板
 *    经这里合成内联 HTML，避免 主题数 × 模板数 × 样式数 的组合爆炸。
 * 2. 配方是纯数据：结构槽位（layout / lead / bar / surface / tail / text）+
 *    语义令牌（%MAIN% 等）。令牌由 th.vars 解析成写死的色值，微信不吃 CSS 变量。
 * 3. 输出只有 section / hN / span 与内联 style，不依赖 class / <style> / 外链资源。
 * ========================================================== */
(function (global) {
  'use strict';

  /* ---------- 内置配方 ----------
   * classic 是零改动基线：没有 ::: hdeco 配置时所有文章保持原样。
   */
  var RECIPES = {
    classic: {
      id: 'classic', name: '经典竖线', layout: 'classic'
    },
    underline: {
      id: 'underline', name: '简洁下划线', layout: 'underline',
      bar: { show: true, width: '2px', color: '%MAIN%' },
      spacing: { margin: '30px 0 14px', padding: '0 0 7px' }
    },
    badge: {
      id: 'badge', name: '淡底色块', layout: 'badge',
      surface: { bg: '%BG_SOFT%', radius: '4px', padding: '7px 12px', margin: '30px 0 14px' }
    },
    'card-bar-tail': {
      id: 'card-bar-tail', name: '白卡 + 渐变方块', layout: 'flex-card',
      lead: { size: '36px' },
      surface: {
        bg: '%CARD_BG%', radius: '5px', shadow: '0 0 10px %LINE%',
        padding: '10px 20px', margin: '10px -30px 10px 0'
      },
      bar: { show: true, width: '2px', color: '%MAIN%', gap: '10px' },
      tail: { show: true, shape: 'rect', width: '60px', from: '%MARK_BG%', to: 'transparent', margin: '0 8px' }
    },
    'card-circle': {
      id: 'card-circle', name: '白卡 + 渐变圆点', layout: 'flex-card',
      lead: { size: '26px' },
      surface: { bg: '%CARD_BG%', radius: '8px', shadow: '0 0 10px %LINE%', padding: '9px 18px', margin: '10px -30px 10px 0' },
      bar: { show: true, width: '3px', color: '%MAIN%', gap: '9px' },
      tail: { show: true, shape: 'circle', width: '30px', from: '%MAIN%', to: '%MAIN_SOFT%', margin: '0 10px' }
    },
    'card-pill': {
      id: 'card-pill', name: '白卡 + 胶囊色条', layout: 'flex-card',
      lead: { size: '30px' },
      surface: { bg: '%CARD_BG%', radius: '6px', shadow: '0 0 10px %LINE%', padding: '9px 18px', margin: '10px -30px 10px 0' },
      bar: { show: true, width: '2px', color: '%MAIN%', gap: '9px' },
      tail: { show: true, shape: 'pill', width: '72px', from: '%MAIN%', to: '%MARK_BG%', margin: '0 8px' }
    },
    'card-flower': {
      id: 'card-flower', name: '白卡 + 小花', layout: 'flex-card',
      lead: { size: '28px' },
      surface: { bg: '%CARD_BG%', radius: '6px', shadow: '0 0 10px %LINE%', padding: '9px 18px', margin: '10px -30px 10px 0' },
      bar: { show: true, width: '2px', color: '%MAIN%', gap: '9px' },
      tail: { show: true, shape: 'deco', deco: 'flower', width: '42px', height: '42px', color: '%MAIN%', color2: '%MAIN_SOFT%', margin: '0 8px' }
    }
  };

  var TOKEN_MAP = {
    '%MAIN%': 'main', '%MAIN_SOFT%': 'mainSoft', '%TEXT%': 'text',
    '%TEXT_STRONG%': 'textStrong', '%TEXT_SUB%': 'textSub', '%LINE%': 'line',
    '%BG_SOFT%': 'bgSoft', '%CARD_BG%': 'cardBg', '%MARK_BG%': 'markBg',
    '%NOTE_BG%': 'noteBg', '%TIP%': 'tip', '%WARN%': 'warn', '%DANGER%': 'danger'
  };

  function token(v, th) {
    return String(v == null ? '' : v).replace(/%[A-Z_]+%/g, function (m) {
      var key = TOKEN_MAP[m];
      var c = key && th.vars && th.vars[key];
      return c || m;
    });
  }

  function pick(style, prop) {
    var m = new RegExp('(?:^|;)\\s*' + prop + '\\s*:\\s*([^;]+)').exec(style || '');
    return m ? m[1].trim() : '';
  }

  // 从当前主题该级别的标题样式里取字号/字重/行高，换配方时字号仍跟主题走
  function textStyle(th, lv, recipe) {
    var base = th['h' + lv] || th.h4 || '';
    var cfg = (recipe && recipe.text) || {};
    var vars = th.vars || {};
    return '' +
      'font-size:' + (cfg.size || pick(base, 'font-size') || '18px') + ';' +
      'font-weight:' + (cfg.weight || pick(base, 'font-weight') || 'bold') + ';' +
      'color:' + token(cfg.color || pick(base, 'color') || '%TEXT_STRONG%', th) + ';' +
      'line-height:' + (cfg.lh || pick(base, 'line-height') || '1.5') + ';' +
      'margin:0;';
  }

  function escAttr(s) {
    return String(s == null ? '' : s).replace(/"/g, '&quot;').replace(/</g, '&lt;');
  }

  /* 原始片段清洗：只留结构与内联 style，去掉脚本 / 事件 / 外链。
   * 纯字符串实现，Node 冒烟（无 DOMParser）与浏览器行为一致。 */
  function sanitizeRaw(html) {
    var s = String(html == null ? '' : html);
    var kill = /<\s*(script|style|link|meta|noscript|iframe|object|embed|form|input|button|select|textarea)\b[^>]*>[\s\S]*?<\s*\/\s*\1\s*>/gi;
    var prev;
    do { prev = s; s = s.replace(kill, ''); } while (s !== prev);
    s = s.replace(/<\s*(script|style|link|meta|noscript|iframe|object|embed|form|input|button|select|textarea|img|svg|a)\b[^>]*\/?>/gi, '');
    s = s.replace(/<\/?([a-zA-Z][\w-]*)\b[^>]*>/g, function (m, tag) {
      var low = tag.toLowerCase();
      if (!/^(section|span|strong|b|em|i|p|br|small|div)$/.test(low)) return '';
      if (m.charAt(1) === '/') return '</' + low + '>';
      if (low === 'br') return '<br/>';
      var sm = /\sstyle\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/i.exec(m);
      if (!sm) return '<' + low + '>';
      var st = sm[1] || sm[2] || sm[3] || '';
      st = st.replace(/url\(\s*['"]?(?:javascript|data):[^)]*\)/gi, 'none')
        .replace(/expression\([^)]*\)/gi, '')
        .replace(/behavior\s*:[^;]+/gi, '');
      return '<' + low + ' style="' + st.replace(/"/g, '&quot;') + '">';
    });
    return s;
  }

  /* ---------- 合并文档配置与内置配方 ---------- */
  function merge(cfg) {
    var out = { levels: {}, recipes: {} };
    if (!cfg || typeof cfg !== 'object') return out;
    var k;
    for (k in RECIPES) if (Object.prototype.hasOwnProperty.call(RECIPES, k)) out.recipes[k] = RECIPES[k];
    var src = cfg.levels && typeof cfg.levels === 'object' ? cfg.levels : cfg;
    for (k in src) {
      if (Object.prototype.hasOwnProperty.call(src, k) && /^h[1-6]$/.test(k)) out.levels[k] = String(src[k]);
    }
    if (cfg.recipes && typeof cfg.recipes === 'object') {
      for (k in cfg.recipes) {
        if (!Object.prototype.hasOwnProperty.call(cfg.recipes, k)) continue;
        var r = cfg.recipes[k];
        if (r && typeof r === 'object') out.recipes[k] = r;
      }
    }
    return out;
  }

  function recipeOf(cfg, id) {
    return (cfg && cfg.recipes && cfg.recipes[id]) || RECIPES[id] || RECIPES.classic;
  }

  /* ---------- 右侧装饰 ----------
   * shape: rect / circle / pill 用 CSS 渐变；deco 复用内置装饰；custom 走 SVG 白名单。
   * 微信会剥掉 defs / url(#) / style，所以 SVG 装饰只用纯色 path/circle。
   */
  var SVG_TAGS = { svg: 1, g: 1, path: 1, circle: 1, rect: 1, ellipse: 1, polygon: 1, polyline: 1, line: 1 };
  var SVG_ATTRS = {
    width: 1, height: 1, viewBox: 1, fill: 1, stroke: 1, 'stroke-width': 1,
    'stroke-linecap': 1, 'stroke-linejoin': 1, opacity: 1, transform: 1,
    points: 1, d: 1, cx: 1, cy: 1, r: 1, x: 1, y: 1, x1: 1, y1: 1, x2: 1, y2: 1, rx: 1, ry: 1
  };

  function normalizeSvg(src) {
    if (global.WeDecorations && global.WeDecorations.custom && global.WeDecorations.custom.prepare) {
      try {
        var r = global.WeDecorations.custom.prepare(String(src || ''), [], { maxH: 160, maxW: 200 });
        if (r && r.svg) return r.svg;
      } catch (e) { /* 回落原始字符串 */ }
    }
    return String(src || '');
  }

  function sanitizeSvg(src, color, color2, recolor) {
    var s = normalizeSvg(src).replace(/^\uFEFF/, '').trim();
    s = s.replace(/<\?xml[\s\S]*?\?>/i, '')
      .replace(/<!--[\s\S]*?-->/g, '')
      .replace(/<!DOCTYPE[\s\S]*?>/gi, '');
    var start = s.indexOf('<svg');
    if (start < 0) return '';
    s = s.slice(start);
    var end = s.lastIndexOf('</svg>');
    if (end < 0) return '';
    s = s.slice(0, end + 6);
    var open = /^<svg\b([^>]*)>/i.exec(s);
    if (!open || !/\swidth\s*=/.test(open[1]) || !/\sheight\s*=/.test(open[1])) return '';
    var c1 = color || '#7d8c85';
    var c2 = color2 || c1;
    var seen = {}, n = 0;
    function remap(v) {
      if (v === '{main}' || v === 'currentColor') return c1;
      if (v === '{line}') return c2;
      if (!recolor) return v;
      if (/^(none|transparent)$/i.test(v)) return v;
      if (!/^(#|rgb\(|hsl\(|[a-z]+$)/i.test(v)) return v;
      if (!seen[v]) seen[v] = (n++ % 2 === 0) ? c1 : c2;
      return seen[v];
    }
    s = s.replace(/<\/?([a-zA-Z][\w:-]*)\b([^>]*)>/g, function (m, tag, raw) {
      var low = tag.toLowerCase();
      if (!SVG_TAGS[low]) return '';
      if (m.charAt(1) === '/') return '</' + low + '>';
      var out = '<' + low;
      var re = /([a-zA-Z:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/g;
      var mm;
      while ((mm = re.exec(raw))) {
        var name = mm[1], val = mm[2] || mm[3] || mm[4] || '';
        if (!SVG_ATTRS[name]) continue;
        if (/^(javascript|data):/i.test(val) || /url\s*\(\s*#/i.test(val)) continue;
        if (/^[a-z]+\s*\(/i.test(val) && !/^(translate|rotate|scale|matrix|skewX|skewY)\s*\(/.test(val)) continue;
        if (name === 'fill' || name === 'stroke') val = remap(val);
        out += ' ' + name + '="' + val.replace(/"/g, '&quot;') + '"';
      }
      return out + '>';
    });
    return s;
  }

  function pxOf(v) {
    var n = parseFloat(v);
    return isFinite(n) && n > 0 ? n : 0;
  }

  function len(v, dflt) {
    if (v == null || v === '') return dflt;
    var s = String(v).trim();
    return /^-?\d+(\.\d+)?$/.test(s) ? s + 'px' : s;
  }

  // 上传的 SVG 自带固定 width/height，只改外层容器不会缩放它；
  // 这里同步改写根标签尺寸，viewBox 不动，图形会等比缩放。
  function resizeSvg(svg, w, h) {
    var open = /^<svg\b[^>]*>/i.exec(svg);
    if (!open) return svg;
    var cw = pxOf(w), ch = pxOf(h) || cw;
    if (!cw) return svg;
    var tag = open[0]
      .replace(/(\swidth\s*=\s*["'])[^"']*(["'])/i, '$1' + cw + '$2')
      .replace(/(\sheight\s*=\s*["'])[^"']*(["'])/i, '$1' + ch + '$2');
    return tag + svg.slice(open[0].length);
  }

  function tailHTML(tail, th) {
    if (!tail || tail.show === false) return '';
    var shape = tail.shape || 'rect';
    var w = tail.width || '60px';
    // pill 不写高度时用 10px：等于宽度会变成一个巨大的圆球（参考项目也是这个坑）
    var h = tail.height || (shape === 'pill' ? '10px' : w);
    var margin = tail.margin ? 'margin:' + tail.margin + ';' : '';
    var layer = tail.front === true ? 'z-index:2;' : '';
    var dx = tail.dx || '', dy = tail.dy || '';
    var offset = (dx || dy) ? 'position:relative;' + (dx ? 'left:' + dx + ';' : '') + (dy ? 'top:' + dy + ';' : '') : '';
    // align-self:center 让装饰与卡片垂直居中；只写 vertical-align 在 flex 里不起作用
    var base = 'display:inline-block;vertical-align:middle;align-self:center;flex:0 0 auto;width:' + w + 
      ';height:' + h + ';' + margin + layer + offset + 'box-sizing:border-box;';

    if (shape === 'css') {
      var cc = tail.css || {};
      var preset = cc.preset || 'diamond';
      var from = token(tail.from || '%MAIN%', th);
      var to = token(tail.to || '%MARK_BG%', th);
      var radius = len(cc.radius, '8px');
      var rotate = cc.rotate != null ? parseFloat(cc.rotate) : (preset === 'diamond' ? 45 : 0);
      if (!isFinite(rotate)) rotate = 0;
      var opacity = cc.opacity != null ? parseFloat(cc.opacity) : 1;
      if (!isFinite(opacity)) opacity = 1;
      opacity = Math.max(0, Math.min(1, opacity));
      var bg = from;
      var extra = '';

      if (preset === 'ring') {
        radius = '50%';
        bg = 'transparent';
        extra = 'border:' + len(cc.borderWidth, '6px') + ' solid ' + from + ';';
      } else if (preset === 'stripe') {
        bg = 'repeating-linear-gradient(45deg,' + from + ' 0px,' + from + ' 6px,' + to + ' 6px,' + to + ' 12px)';
      } else if (preset === 'dots') {
        radius = len(cc.radius, '50%');
        bg = 'radial-gradient(' + from + ' 1.6px, transparent 1.7px) 0 0/8px 8px';
      } else if (preset === 'glow') {
        radius = '50%';
        bg = 'radial-gradient(circle at 35% 35%,' + from + ' 0%,' + to + ' 70%,transparent 100%)';
      } else if (preset === 'flower') {
        radius = '0';
        bg = 'radial-gradient(circle at 50% 18%,' + from + ' 0 13%,transparent 14%),' +
          'radial-gradient(circle at 78% 36%,' + from + ' 0 13%,transparent 14%),' +
          'radial-gradient(circle at 70% 74%,' + from + ' 0 13%,transparent 14%),' +
          'radial-gradient(circle at 30% 74%,' + from + ' 0 13%,transparent 14%),' +
          'radial-gradient(circle at 22% 36%,' + from + ' 0 13%,transparent 14%),' +
          'radial-gradient(circle at 50% 48%,' + to + ' 0 11%,transparent 12%)';
      } else if (cc.fill === 'radial') {
        bg = 'radial-gradient(circle at 35% 35%,' + from + ' 0%,' + to + ' 100%)';
      } else if (cc.fill === 'solid') {
        bg = from;
      } else {
        bg = 'linear-gradient(135deg,' + from + ' 0%,' + to + ' 100%)';
      }

      return '<section style="' + escAttr(base + 'background:' + bg + ';border-radius:' + radius + ';' +
        extra + 'transform:rotate(' + rotate + 'deg);opacity:' + opacity + ';') + '"></section>';
    }

    if (shape === 'rect' || shape === 'circle' || shape === 'pill') {
      var from = token(tail.from || '%MARK_BG%', th);
      var to = token(tail.to || 'transparent', th);
      var radius = shape === 'circle' ? '50%' : shape === 'pill' ? '999px' : '0';
      return '<section style="' + escAttr(base + 'border-radius:' + radius +
        ';background-image:linear-gradient(90deg,' + from + ' 0%,' + to + ' 100%);') + '"></section>';
    }

    var bg = '';
    if (tail.bgShow !== false && (tail.bgFrom || tail.bgTo)) {
      bg = 'background-image:linear-gradient(90deg,' +
        token(tail.bgFrom || 'transparent', th) + ' 0%,' + token(tail.bgTo || 'transparent', th) + ' 100%);';
    }
    var wrap = base + 'text-align:center;line-height:0;' + bg;

    if (shape === 'deco') {
      var fn = global.WeDecorations && global.WeDecorations.getFn(tail.deco || 'flower');
      if (fn) {
        var c1 = token(tail.color || '%MAIN%', th);
        var c2 = token(tail.color2 || '%MAIN_SOFT%', th);
        return '<section style="' + escAttr(wrap) + '">' + resizeSvg(fn(c1, c2), w, h) + '</section>';
      }
    }

    if (shape === 'custom') {
      var c = token(tail.color || '%MAIN%', th);
      var c2b = token(tail.color2 || '%MAIN_SOFT%', th);
      var svg = sanitizeSvg(tail.custom || '', c, c2b, tail.recolor === true);
      if (svg) return '<section style="' + escAttr(wrap) + '">' + resizeSvg(svg, w, h) + '</section>';
    }

    return '';
  }

  /* ---------- 渲染 ----------
   * inner 已由 renderInline 生成（此时 curFs 仍是本标题字号，序号对齐不受影响）
   */
  function decorate(inner, th, lv, cfg, overrideId) {
    var id = overrideId || (cfg && cfg.levels && cfg.levels['h' + lv]) || 'classic';
    var r = recipeOf(cfg, id);
    var ts = textStyle(th, lv, r);
    var tag = 'h' + lv;

    if (r.layout === 'classic' || !r.layout) {
      return '<' + tag + ' style="' + escAttr(th['h' + lv] || th.h4 || ts) + '">' + inner + '</' + tag + '>';
    }

    if (r.layout === 'underline') {
      var ub = (r.bar && r.bar.show !== false) ? r.bar : {};
      var usp = r.spacing || {};
      return '<' + tag + ' style="' + escAttr(ts +
        'display:inline-block;' + (usp.margin ? 'margin:' + usp.margin + ';' : '') +
        (usp.padding ? 'padding:' + usp.padding + ';' : '') +
        (ub.show !== false ? 'border-bottom:' + (ub.width || '2px') + ' solid ' + token(ub.color || '%MAIN%', th) + ';' : '')) +
        '">' + inner + '</' + tag + '>';
    }

    if (r.layout === 'badge') {
      var sf = r.surface || {};
      return '<section style="' + escAttr((sf.margin ? 'margin:' + sf.margin + ';' : '') +
        'font-size:0;line-height:0;') + '">' +
        '<' + tag + ' style="' + escAttr(ts + 'display:inline-block;' +
          (sf.bg ? 'background-color:' + token(sf.bg, th) + ';' : '') +
          (sf.radius ? 'border-radius:' + sf.radius + ';' : '') +
          (sf.padding ? 'padding:' + sf.padding + ';' : '')) + '">' + inner + '</' + tag + '>' +
        '</section>';
    }

    if (r.layout === 'raw') {
      var raw = sanitizeRaw(r.html || '');
      var hit = '<span style="' + escAttr(ts) + '">' + inner + '</span>';
      return raw.indexOf('%TEXT%') > -1 ? raw.replace(/%TEXT%/g, hit) : raw + hit;
    }

    if (r.layout === 'flex-card') {
      var lead = r.lead && r.lead.show !== false ? r.lead : null;
      var surface = r.surface || {};
      var bar = r.bar && r.bar.show !== false ? r.bar : null;
      var tail = r.tail && r.tail.show !== false ? r.tail : null;

      var out = '<section style="display:flex;flex-flow:row;margin:0;">';

      if (lead) {
        out += '<section style="display:inline-block;vertical-align:top;width:auto;flex:0 0 auto;' +
          'min-width:' + (lead.size || '36px') + ';font-size:' + (lead.size || '36px') + ';' +
          'padding-right:10px;box-sizing:border-box;"><p style="margin:0;"><span leaf=""><br/></span></p></section>';
      }

      out += '<section style="display:inline-block;vertical-align:top;width:auto;flex:100 100 0%;' +
        (surface.bg ? 'background-color:' + token(surface.bg, th) + ';' : '') +
        (surface.shadow ? 'box-shadow:' + token(surface.shadow, th) + ';' : '') +
        (surface.radius ? 'border-radius:' + surface.radius + ';' : '') +
        // 不要 overflow:hidden：右侧装饰通常比卡片剩余空间宽，裁掉会变成半个圆
        'overflow:visible;' + (surface.padding ? 'padding:' + surface.padding + ';' : '') +
        'z-index:1;' + (surface.margin ? 'margin:' + surface.margin + ';' : '') + 'box-sizing:border-box;">';

      out += '<' + tag + ' style="' + escAttr(ts +
        (bar ? 'border-left:' + (bar.width || '2px') + ' solid ' + token(bar.color || '%MAIN%', th) + ';' +
          'padding-left:' + (bar.gap || '10px') + ';' : '')) + '">' + inner + '</' + tag + '>';
      out += '</section>';

      out += tailHTML(tail, th);

      return out + '</section>';
    }

    return '<' + tag + ' style="' + escAttr(ts) + '">' + inner + '</' + tag + '>';
  }

  global.WeHeading = {
    recipes: RECIPES,
    merge: merge,
    recipeOf: recipeOf,
    decorate: decorate,
    sanitizeRaw: sanitizeRaw,
    sanitizeSvg: sanitizeSvg,
    resizeSvg: resizeSvg,
    tailHTML: tailHTML,
    token: token
  };
})(window);
