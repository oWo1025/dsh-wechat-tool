/* ==========================================================
 * decorations.js —— 内联 SVG 装饰元素库
 *
 * 微信兼容硬约束：
 *   1. 必须显式写 width / height 属性（只写 viewBox 在 iOS 上不显示）
 *   2. 颜色必须写死成 hex，不能用 currentColor / CSS 变量
 *   3. 不能用 <use xlink:href> 外部引用，不能用 CSS 动画
 *   4. 所有元素必须是 svg 内置子元素（path/circle/line/polygon/g...）
 * ========================================================== */
(function (global) {
  'use strict';

  function star(cx, cy, r, fill) {
    // 五角星路径
    var pts = [];
    for (var i = 0; i < 10; i++) {
      var ang = -Math.PI / 2 + i * Math.PI / 5;
      var rr = i % 2 === 0 ? r : r * 0.42;
      pts.push((cx + rr * Math.cos(ang)).toFixed(2) + ',' + (cy + rr * Math.sin(ang)).toFixed(2));
    }
    return '<polygon points="' + pts.join(' ') + '" fill="' + fill + '"/>';
  }

  var DECORATIONS = {
    /* ---------- 图形类 ---------- */
    star: {
      name: '小星星', w: 56, h: 56,
      svg: function (c, c2) {
        return '<svg width="56" height="56" viewBox="0 0 56 56" style="display:inline-block;vertical-align:middle;">' +
          star(28, 28, 20, c) + star(45, 12, 7, c2) + star(11, 44, 5, c2) + '</svg>';
      }
    },
    stars3: {
      name: '三颗星', w: 96, h: 28,
      svg: function (c, c2) {
        return '<svg width="96" height="28" viewBox="0 0 96 28" style="display:inline-block;vertical-align:middle;">' +
          star(20, 14, 11, c) + star(48, 14, 14, c) + star(76, 14, 11, c) + '</svg>';
      }
    },
    flower: {
      name: '小花', w: 56, h: 56,
      svg: function (c, c2) {
        return '<svg width="56" height="56" viewBox="0 0 56 56" style="display:inline-block;vertical-align:middle;">' +
          '<circle cx="28" cy="16" r="9" fill="' + c + '"/>' +
          '<circle cx="40" cy="24" r="9" fill="' + c + '"/>' +
          '<circle cx="35" cy="38" r="9" fill="' + c + '"/>' +
          '<circle cx="21" cy="38" r="9" fill="' + c + '"/>' +
          '<circle cx="16" cy="24" r="9" fill="' + c + '"/>' +
          '<circle cx="28" cy="28" r="6.5" fill="' + c2 + '"/></svg>';
      }
    },
    leaf: {
      name: '叶子', w: 60, h: 40,
      svg: function (c, c2) {
        return '<svg width="60" height="40" viewBox="0 0 60 40" style="display:inline-block;vertical-align:middle;">' +
          '<path d="M4 34 C4 14 22 4 56 4 C56 24 38 34 4 34 Z" fill="' + c + '"/>' +
          '<path d="M8 32 C22 22 36 14 54 7" fill="none" stroke="' + c2 + '" stroke-width="1.6" stroke-linecap="round"/></svg>';
      }
    },
    sparkle: {
      name: '闪光', w: 48, h: 48,
      svg: function (c, c2) {
        return '<svg width="48" height="48" viewBox="0 0 48 48" style="display:inline-block;vertical-align:middle;">' +
          '<path d="M24 2 C25.4 15 33 22.6 46 24 C33 25.4 25.4 33 24 46 C22.6 33 15 25.4 2 24 C15 22.6 22.6 15 24 2 Z" fill="' + c + '"/>' +
          '<path d="M40 6 C40.8 11 44 14.2 49 15 C44 15.8 40.8 19 40 24 C39.2 19 36 15.8 31 15 C36 14.2 39.2 11 40 6 Z" fill="' + c2 + '"/></svg>';
      }
    },
    heart: {
      name: '爱心', w: 48, h: 44,
      svg: function (c) {
        return '<svg width="48" height="44" viewBox="0 0 48 44" style="display:inline-block;vertical-align:middle;">' +
          '<path d="M24 40 C8 28 2 20 2 13.5 C2 7.5 6.4 3.5 11.5 3.5 C15.5 3.5 19 5.8 24 10 C29 5.8 32.5 3.5 36.5 3.5 C41.6 3.5 46 7.5 46 13.5 C46 20 40 28 24 40 Z" fill="' + c + '"/></svg>';
      }
    },
    snow: {
      name: '雪花', w: 44, h: 44,
      svg: function (c) {
        var s = '<g stroke="' + c + '" stroke-width="1.8" stroke-linecap="round" fill="none">';
        s += '<line x1="22" y1="3" x2="22" y2="41"/><line x1="5.5" y1="12.5" x2="38.5" y2="31.5"/><line x1="5.5" y1="31.5" x2="38.5" y2="12.5"/>';
        s += '<path d="M22 10 L17.5 6 M22 10 L26.5 6 M22 34 L17.5 38 M22 34 L26.5 38"/>';
        s += '<path d="M12.7 16.5 L7 15 M12.7 16.5 L11 10.8 M31.3 27.5 L37 29 M31.3 27.5 L33 33.2"/>';
        s += '<path d="M31.3 16.5 L37 15 M31.3 16.5 L33 10.8 M12.7 27.5 L7 29 M12.7 27.5 L11 33.2"/>';
        return '<svg width="44" height="44" viewBox="0 0 44 44" style="display:inline-block;vertical-align:middle;">' + s + '</g></svg>';
      }
    },
    dots3: {
      name: '三点', w: 56, h: 20,
      svg: function (c, c2) {
        return '<svg width="56" height="20" viewBox="0 0 56 20" style="display:inline-block;vertical-align:middle;">' +
          '<circle cx="8" cy="10" r="3.5" fill="' + c2 + '"/><circle cx="28" cy="10" r="5" fill="' + c + '"/><circle cx="48" cy="10" r="3.5" fill="' + c2 + '"/></svg>';
      }
    },
    circle: {
      name: '圆环', w: 40, h: 40,
      svg: function (c, c2) {
        return '<svg width="40" height="40" viewBox="0 0 40 40" style="display:inline-block;vertical-align:middle;">' +
          '<circle cx="20" cy="20" r="15" fill="none" stroke="' + c + '" stroke-width="1.6"/>' +
          '<circle cx="20" cy="20" r="5" fill="' + c2 + '"/></svg>';
      }
    },
    arrowDown: {
      name: '下箭头', w: 40, h: 48,
      svg: function (c) {
        return '<svg width="40" height="48" viewBox="0 0 40 48" style="display:inline-block;vertical-align:middle;">' +
          '<line x1="20" y1="4" x2="20" y2="34" stroke="' + c + '" stroke-width="1.6" stroke-linecap="round"/>' +
          '<polyline points="10,26 20,38 30,26" fill="none" stroke="' + c + '" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
      }
    },
    quoteMark: {
      name: '引号', w: 56, h: 40,
      svg: function (c) {
        return '<svg width="56" height="40" viewBox="0 0 56 40" style="display:inline-block;vertical-align:middle;">' +
          '<path d="M4 4 C4 14 11 18 11 27 C11 31 9 33 6 33 C9 33 13 30 13 24 C13 15 8 11 8 4 Z" fill="' + c + '"/>' +
          '<path d="M32 4 C32 14 39 18 39 27 C39 31 37 33 34 33 C37 33 41 30 41 24 C41 15 36 11 36 4 Z" fill="' + c + '"/></svg>';
      }
    },
    branch: {
      name: '枝条', w: 120, h: 40,
      svg: function (c, c2) {
        return '<svg width="120" height="40" viewBox="0 0 120 40" style="display:inline-block;vertical-align:middle;">' +
          '<path d="M4 30 C30 30 60 24 116 8" fill="none" stroke="' + c + '" stroke-width="1.6" stroke-linecap="round"/>' +
          '<ellipse cx="34" cy="20" rx="9" ry="4.5" fill="' + c2 + '" transform="rotate(-25 34 20)"/>' +
          '<ellipse cx="60" cy="17" rx="8" ry="4" fill="' + c2 + '" transform="rotate(-20 60 17)"/>' +
          '<ellipse cx="86" cy="12" rx="7" ry="3.5" fill="' + c2 + '" transform="rotate(-18 86 12)"/></svg>';
      }
    },

    /* ---------- 分隔线类（整宽） ---------- */
    dividerStar: {
      name: '星星分割线', w: 200, h: 20,
      svg: function (c, c2) {
        return '<svg width="200" height="20" viewBox="0 0 200 20" style="display:inline-block;vertical-align:middle;">' +
          '<line x1="4" y1="10" x2="82" y2="10" stroke="' + c2 + '" stroke-width="1"/>' +
          '<line x1="118" y1="10" x2="196" y2="10" stroke="' + c2 + '" stroke-width="1"/>' +
          star(100, 10, 8, c) + '</svg>';
      }
    },
    dividerWave: {
      name: '波浪分割线', w: 200, h: 16,
      svg: function (c) {
        return '<svg width="200" height="16" viewBox="0 0 200 16" style="display:inline-block;vertical-align:middle;">' +
          '<path d="M4 8 Q17 0 30 8 T56 8 T82 8 T108 8 T134 8 T160 8 T186 8" fill="none" stroke="' + c + '" stroke-width="1.4" stroke-linecap="round"/></svg>';
      }
    },
    dividerDots: {
      name: '圆点分割线', w: 200, h: 14,
      svg: function (c, c2) {
        return '<svg width="200" height="14" viewBox="0 0 200 14" style="display:inline-block;vertical-align:middle;">' +
          '<line x1="4" y1="7" x2="86" y2="7" stroke="' + c2 + '" stroke-width="1"/>' +
          '<line x1="114" y1="7" x2="196" y2="7" stroke="' + c2 + '" stroke-width="1"/>' +
          '<circle cx="92" cy="7" r="2.4" fill="' + c + '"/><circle cx="100" cy="7" r="3.2" fill="' + c + '"/><circle cx="108" cy="7" r="2.4" fill="' + c + '"/></svg>';
      }
    },
    dividerDiamond: {
      name: '菱形分割线', w: 200, h: 16,
      svg: function (c, c2) {
        return '<svg width="200" height="16" viewBox="0 0 200 16" style="display:inline-block;vertical-align:middle;">' +
          '<line x1="4" y1="8" x2="88" y2="8" stroke="' + c2 + '" stroke-width="1"/>' +
          '<line x1="112" y1="8" x2="196" y2="8" stroke="' + c2 + '" stroke-width="1"/>' +
          '<polygon points="100,2 106,8 100,14 94,8" fill="' + c + '"/></svg>';
      }
    },
    dividerLeaf: {
      name: '叶子分割线', w: 200, h: 22,
      svg: function (c, c2) {
        return '<svg width="200" height="22" viewBox="0 0 200 22" style="display:inline-block;vertical-align:middle;">' +
          '<line x1="4" y1="11" x2="84" y2="11" stroke="' + c2 + '" stroke-width="1"/>' +
          '<line x1="116" y1="11" x2="196" y2="11" stroke="' + c2 + '" stroke-width="1"/>' +
          '<path d="M88 17 C88 8 95 4 112 4 C112 13 105 17 88 17 Z" fill="' + c + '"/></svg>';
      }
    },
    dividerFlower: {
      name: '花朵分割线', w: 200, h: 24,
      svg: function (c, c2) {
        return '<svg width="200" height="24" viewBox="0 0 200 24" style="display:inline-block;vertical-align:middle;">' +
          '<line x1="4" y1="12" x2="80" y2="12" stroke="' + c2 + '" stroke-width="1"/>' +
          '<line x1="120" y1="12" x2="196" y2="12" stroke="' + c2 + '" stroke-width="1"/>' +
          '<circle cx="100" cy="6" r="4.6" fill="' + c + '"/><circle cx="107.5" cy="10.5" r="4.6" fill="' + c + '"/>' +
          '<circle cx="104" cy="18" r="4.6" fill="' + c + '"/><circle cx="96" cy="18" r="4.6" fill="' + c + '"/>' +
          '<circle cx="92.5" cy="10.5" r="4.6" fill="' + c + '"/><circle cx="100" cy="12" r="3.2" fill="' + c2 + '"/></svg>';
      }
    }
  };

  var ORDER = ['star', 'stars3', 'flower', 'leaf', 'sparkle', 'heart', 'snow', 'dots3', 'circle', 'arrowDown', 'quoteMark', 'branch',
    'dividerStar', 'dividerWave', 'dividerDots', 'dividerDiamond', 'dividerLeaf', 'dividerFlower'];

  /* ---------- 自定义装饰（存 localStorage） ---------- */
  var CUSTOM_KEY = 'wechat-formatter-deco';

  function loadCustom() {
    try {
      var raw = localStorage.getItem(CUSTOM_KEY);
      var list = raw ? JSON.parse(raw) : [];
      return Array.isArray(list) ? list : [];
    } catch (e) { return []; }
  }

  function saveCustom(list) {
    try { localStorage.setItem(CUSTOM_KEY, JSON.stringify(list)); } catch (e) { }
  }

  // 用户写 SVG 时用 {main} / {line} 占位符，插入时替换成当前主题色
  function compile(tpl) {
    return function (c, c2) {
      var line = (c2 != null ? c2 : c);
      return String(tpl)
        .replace(/\{main\}/g, c)
        .replace(/\{line\}/g, line)
        // 兼容从图标站复制的代码：currentColor 微信解析不了，兜底替换成主色
        .replace(/\bcurrentColor\b/g, c);
    };
  }

  // currentColor 的处理已统一收敛到 prepare()，此处不再单独做

  function addCustom(name, tpl, opts) {
    var list = loadCustom();
    tpl = prepare(String(tpl || ''), [], opts).svg || extract(String(tpl || '')).trim();
    var id = 'custom_' + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36);
    list.push({ id: id, name: name, tpl: tpl });
    saveCustom(list);
    return id;
  }

  function removeCustom(id) {
    var list = loadCustom().filter(function (x) { return x.id !== id; });
    saveCustom(list);
  }

  // 容错：从粘贴的整段内容里抽出 <svg>...</svg>
  // 用户常从网上复制带 XML 声明、注释、外层 div 的代码，这里自动剥掉
  function extract(raw) {
    var i = raw.indexOf('<svg');
    if (i === -1) return raw;
    var j = raw.lastIndexOf('</svg>');
    if (j === -1) return raw.slice(i);
    return raw.slice(i, j + 6);
  }

  // ---------- 本地 .svg 文件 / 图标站代码的自动清洗 ----------
  // 微信会剥离 <style>，很多设计工具（Figma / Illustrator / iconfont）导出的 SVG
  // 恰恰是「class + <style>」写法，直接粘进去会变黑或消失，这里把简单规则转成内联属性。
  // 只处理 .cls { fill: #xxx } 这类简单形式；遇到复杂 CSS 整体跳过并提示，绝不猜。
  var STYLE_ALLOW = ['fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin',
    'stroke-dasharray', 'fill-opacity', 'stroke-opacity', 'opacity'];

  function inlineStyles(svg, notes) {
    var m = svg.match(/<style[^>]*>([\s\S]*?)<\/style>/i);
    if (!m) return svg;
    var css = m[1].replace(/\/\*[\s\S]*?\*\//g, '');
    if (/@media|@keyframes|@font|:hover|:active|:focus|::|!important|\[|\s>\s|\s\+\s|\s~\s/i.test(css)) {
      notes.push('内含复杂 CSS（伪类 / 媒体查询 / 组合选择器），未自动内联——请手动改成 fill="..." 属性，否则微信会剥离');
      return svg;
    }
    var rules = [], re = /([^{}]+)\{([^{}]*)\}/g, r;
    while ((r = re.exec(css))) {
      var sel = r[1].trim(), decl = r[2].trim();
      var sels = sel.split(',');
      var allSimple = sels.every(function (s) { return /^\.[\w-]+$/.test(s.trim()); });
      if (!allSimple) { notes.push('选择器「' + sel + '」无法自动识别，已跳过'); continue; }
      sels.forEach(function (s) { rules.push({ cls: s.trim().slice(1), decl: decl }); });
    }
    if (!rules.length) {
      notes.push('SVG 内含 <style> 但无可用规则，已移除该 style 块');
      return svg.replace(/<style[^>]*>[\s\S]*?<\/style>/gi, '');
    }

    var applied = 0;
    svg = svg.replace(/<([a-zA-Z][\w:-]*)([^>]*)>/g, function (all, tag, rest) {
      var cm = rest.match(/\bclass\s*=\s*["']([^"']*)["']/i);
      if (!cm) return all;
      var classes = cm[1].trim().split(/\s+/);
      var add = '';
      classes.forEach(function (cl) {
        rules.forEach(function (ru) {
          if (ru.cls !== cl) return;
          ru.decl.split(';').forEach(function (d) {
            var i = d.indexOf(':');
            if (i < 0) return;
            var k = d.slice(0, i).trim().toLowerCase(), v = d.slice(i + 1).trim();
            if (STYLE_ALLOW.indexOf(k) === -1 || !v) return;
            // 已有同名属性则覆盖，避免重复
            rest = rest.replace(new RegExp('\\s' + k + '\\s*=\\s*["\'][^"\']*["\']', 'i'), '');
            add += ' ' + k + '="' + v + '"';
            applied++;
          });
        });
      });
      if (!add) return all;
      var sc = /\/\s*$/.test(rest);
      if (sc) rest = rest.replace(/\/\s*$/, '');
      return '<' + tag + rest + add + (sc ? '/' : '') + '>';
    });
    if (svg.indexOf('<style') > -1) svg = svg.replace(/<style[^>]*>[\s\S]*?<\/style>/gi, '');
    if (applied) notes.push('已把 <style> 里的 ' + applied + ' 条样式声明内联到元素上，并移除 style 块');
    return svg;
  }

  // 从 viewBox 推断并补上 width / height（缺尺寸 iOS 不显示）
  // 注意：只在 <svg ...> 根标签内判断，否则会误把子元素的 width="16" 当成根尺寸
  function fixSize(svg, notes) {
    var open = svg.match(/^<svg[^>]*>/i);
    if (!open) return svg;
    var tag = open[0];
    var vb = tag.match(/viewBox\s*=\s*["']\s*(-?[\d.]+)[\s,]+(-?[\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)\s*["']/i);
    var dims = { width: vb ? vb[3] : null, height: vb ? vb[4] : null };
    var add = '';
    Object.keys(dims).forEach(function (k) {
      var val = dims[k];
      var re = new RegExp('(\\s' + k + ')\\s*=\\s*["\']([^"\']*)["\']', 'i');
      var m = tag.match(re);
      if (m) {
        var v = String(m[2]).trim();
        if (/^\d+(\.\d+)?(px)?$/.test(v)) {
          if (/px$/i.test(v)) tag = tag.replace(re, '$1="' + parseFloat(v) + '"');
          return;
        }
        if (val) {
          tag = tag.replace(re, '$1="' + val + '"');
          notes.push(k + ' 原本是「' + v + '」，已改成 ' + val + '（微信需要固定尺寸）');
        } else {
          notes.push(k + ' 是「' + v + '」且没有 viewBox，请手动改成具体数字');
        }
        return;
      }
      if (val) {
        add += ' ' + k + '="' + val + '"';
        notes.push('已从 viewBox 补上 ' + k + '="' + val + '"');
      } else {
        notes.push('缺少 ' + k + ' 且无 viewBox 可推断，请手动补上');
      }
    });
    if (add) tag = tag.replace(/^<svg/i, '<svg' + add);
    return tag + svg.slice(open[0].length);
  }

  /* ---------- 几何：viewBox 坐标系 + 等比缩进盒子 ---------- */
  // 读根标签的尺寸。关键：path 里的数字属于 viewBox 坐标系（cw/ch），
  // width/height 属性只是「声明尺寸」（nmW/nmH），两者经常不一致 ——
  // 典型：width="800" height="800" viewBox="0 0 1024 1024"，混用就会算错缩放倍率。
  function geo(tag) {
    var vb = tag.match(/viewBox\s*=\s*["']\s*(-?[\d.]+)[\s,]+(-?[\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)\s*["']/i);
    var wm = tag.match(/\swidth\s*=\s*["']\s*([\d.]+)/i);
    var hm = tag.match(/\sheight\s*=\s*["']\s*([\d.]+)/i);
    // 坐标空间（path 里数字的取值范围）：优先 viewBox，没有 viewBox 才退回 width/height
    var cw = vb ? parseFloat(vb[3]) : (wm ? parseFloat(wm[1]) : 24);
    var ch = vb ? parseFloat(vb[4]) : (hm ? parseFloat(hm[1]) : 24);
    var nmW = wm ? parseFloat(wm[1]) : cw;
    var nmH = hm ? parseFloat(hm[1]) : ch;
    if (!(nmW > 0)) nmW = cw;
    if (!(nmH > 0)) nmH = ch;
    return {
      vx: vb ? parseFloat(vb[1]) : 0,
      vy: vb ? parseFloat(vb[2]) : 0,
      cw: cw, ch: ch, nmW: nmW, nmH: nmH,
      mismatch: Math.abs(nmW - cw) > 1 || Math.abs(nmH - ch) > 1
    };
  }

  // 等比缩进 boxW×boxH 的盒子：大图缩、小图保持原样（绝不放大）。
  // 向下截到 6 位小数 —— 不能用 round2：2 位小数在缩放比小时误差极大
  // （28/800 = 0.035 被舍成 0.04，误差 14%，图标就会溢出画布被裁切）。
  function fitScale(g, boxW, boxH) {
    var s = Math.min(boxW / g.cw, boxH / g.ch, Math.min(boxW, g.nmW) / g.cw, Math.min(boxH, g.nmH) / g.ch);
    s = Math.floor(s * 1e6) / 1e6;
    return s > 0 ? s : 0;
  }

  // ---------- 两侧自动加线：图标居中，左右各一条横线 ----------
  // 做「居中装饰线」时不用自己画线：只要给一个图标，这里把它包进
  // 「线 — 图标 — 线」的单个 svg 里（微信只认显式尺寸 + 具体颜色）。
  // 线用 {line} 占位符，插入时替换成当前主题的线条色。
  function addLines(svg, notes, opt) {
    opt = opt || {};
    var open = svg.match(/^<svg[^>]*>/i);
    if (!open) return svg;
    var tag = open[0];
    var body = svg.slice(open[0].length).replace(/<\/svg>\s*$/i, '');
    if (!body.trim()) { notes.push('图标内容为空，未套两侧分割线'); return svg; }
    // 防重复：已经是本工具生成的装饰线（两侧 line + 平移的 g）就不再套一层
    if (/<line\b[^>]*stroke="\{line\}"/i.test(body) && /<g\s[^>]*transform=/i.test(body)) {
      notes.push('看起来已经是带两侧线的装饰线，未重复套线');
      return svg;
    }

    var g = geo(tag);
    if (!(g.cw > 0) || !(g.ch > 0)) { notes.push('图标尺寸无法识别，未套两侧分割线'); return svg; }

    // 等比缩进图标盒子（默认最大 96×28）：大图缩、小图保持、绝不放大
    var maxH = opt.maxH || 28;
    var maxW = opt.maxW || 96;
    var scale = fitScale(g, maxW, maxH);
    if (!(scale > 0)) { notes.push('图标尺寸无法识别，未套两侧分割线'); return svg; }
    var iconH = round2(g.ch * scale), iconW = round2(g.cw * scale);

    var lineLen = opt.lineLen != null ? opt.lineLen : 64;
    var gap = opt.gap != null ? opt.gap : 10;
    var total = round2(lineLen * 2 + gap * 2 + iconW);
    var H = Math.max(iconH, 16);
    var cy = round2(H / 2);
    var dx = round2(lineLen + gap);
    var dy = round2((H - g.ch * scale) / 2);
    if (dy < 0) dy = 0;
    var tf = 'translate(' + dx + ',' + dy + ')';
    if (scale !== 1) tf += ' scale(' + scale + ')';
    tf += ' translate(' + round2(-g.vx) + ',' + round2(-g.vy) + ')';

    var out = '<svg width="' + total + '" height="' + H + '" viewBox="0 0 ' + total + ' ' + H + '" style="display:inline-block;vertical-align:middle;">' +
      '<line x1="0" y1="' + cy + '" x2="' + lineLen + '" y2="' + cy + '" stroke="{line}" stroke-width="1"/>' +
      '<line x1="' + round2(total - lineLen) + '" y1="' + cy + '" x2="' + total + '" y2="' + cy + '" stroke="{line}" stroke-width="1"/>' +
      '<g transform="' + tf + '">' + body + '</g>' +
      '</svg>';
    notes.push('已套上两侧分割线：' + total + '×' + H + '，两侧各 ' + lineLen + 'px 横线（颜色跟随主题）' +
      (scale !== 1 ? '；图标等比缩到 ' + iconW + '×' + iconH : ''));
    if (g.mismatch) {
      notes.push('原图 width/height（' + round2(g.nmW) + '×' + round2(g.nmH) + '）与 viewBox（' + g.cw + '×' + g.ch +
        '）不一致，已按 viewBox 的坐标系缩放（若按声明尺寸算会被画布裁切）');
    } else if (scale !== 1) {
      notes.push('图标偏大，已等比缩小；线条粗细会随之等比变细');
    }
    return out;
  }

  // ---------- 纯图标（不套两侧线）的尺寸控制 ----------
  // 直接改根标签的 width/height，保留 viewBox —— 浏览器会自动按 viewBox 把内容缩放过去，
  // 这样 800×800 的大图也不会撑破 375px 的正文宽度。
  function fitSize(svg, notes, opt) {
    opt = opt || {};
    var open = svg.match(/^<svg[^>]*>/i);
    if (!open) return svg;
    var tag = open[0];
    var g = geo(tag);
    if (!(g.cw > 0) || !(g.ch > 0)) return svg;
    var maxH = opt.maxH || 28;
    var maxW = opt.maxW || 320;   // 正文内宽上限（375 减去左右内边距）
    var scale = fitScale(g, maxW, maxH);
    if (!scale || scale >= 1 - 1e-9) return svg;   // 不放大
    var w = round2(g.cw * scale), h = round2(g.ch * scale);
    if (Math.abs(w - g.nmW) < 0.5 && Math.abs(h - g.nmH) < 0.5) return svg; // 本来就差不多这么大
    var open2 = tag
      .replace(/(\swidth\s*=\s*["'])([^"']*)(["'])/i, '$1' + w + '$3')
      .replace(/(\sheight\s*=\s*["'])([^"']*)(["'])/i, '$1' + h + '$3');
    if (open2 === tag) return svg;
    notes.push('图标偏大，已按 viewBox 等比缩到 ' + w + '×' + h +
      (g.mismatch ? '（原图 width/height=' + round2(g.nmW) + '×' + round2(g.nmH) + ' 与 viewBox=' + g.cw + '×' + g.ch + ' 不一致，统一按 viewBox 处理）' : '') +
      '，尺寸可在设置里调');
    return open2 + svg.slice(open[0].length);
  }

  function round2(n) { return Math.round(n * 100) / 100; }

  // 统一清洗入口：用于「本地文件导入」和「粘贴图标站代码」
  function prepare(raw, notes, opts) {
    notes = notes || [];
    var s = extract(String(raw || '')).replace(/^[\s\uFEFF]+/, '').trim();
    if (!s) return { svg: '', notes: notes };
    // 不是 svg 内容就直接返回，让 validate 去报错（避免出现误导性的尺寸提示）
    if (s.indexOf('<svg') === -1) return { svg: s, notes: notes };
    if (/<script/i.test(s)) {
      s = s.replace(/<script[\s\S]*?<\/script>/gi, '');
      notes.push('已移除 <script>（微信会拦截）');
    }
    if (/\son\w+\s*=/i.test(s)) {
      s = s.replace(/\son\w+\s*=\s*("[^"]*"|'[^']*')/gi, '');
      notes.push('已移除事件属性（如 onclick）');
    }
    s = inlineStyles(s, notes);
    if (/\bcurrentColor\b/.test(s)) {
      s = s.replace(/\bcurrentColor\b/g, '{main}');
      notes.push('currentColor 已换成 {main}，颜色会跟随主题');
    }
    s = fixSize(s, notes);
    if (s.indexOf('<svg') === 0) {
      // 套了两侧线就由 addLines 负责尺寸；纯图标则单独做一次尺寸归一
      s = (opts && opts.centerLine) ? addLines(s, notes, opts) : fitSize(s, notes, opts);
    }
    return { svg: s, notes: notes };
  }

  // 校验：必须是 svg，且显式写了 width / height
  function validate(tpl) {
    var raw = String(tpl || '').trim();
    if (!raw) return 'SVG 代码为空：请把 <svg …>…</svg> 粘贴到下方代码框（上面的输入框只填显示名称）';
    var s = extract(raw).trim();
    if (s.indexOf('<svg') !== 0) return '必须以 <svg 开头，未找到 svg 标签';
    if (s.indexOf('</svg>') === -1) return '缺少 </svg> 结束标签';
    // 尺寸只看 <svg ...> 根标签，子元素上的 width 不算（否则 iOS 上根标签缺尺寸会不显示）
    var open = (s.match(/^<svg[^>]*>/i) || [''])[0];
    if (!/\swidth\s*=/.test(open)) return 'svg 标签上必须显式写 width 属性（否则 iOS 不显示）';
    if (!/\sheight\s*=/.test(open)) return 'svg 标签上必须显式写 height 属性（否则 iOS 不显示）';
    if (/\son(click|load|error)\s*=/i.test(s)) return '不能包含事件属性';
    if (/<script/i.test(s)) return '不能包含 script';
    return null;
  }

  // 内置 + 自定义，合并成统一的 {id, name, svg} 列表
  function all() {
    var out = ORDER.map(function (id) {
      return { id: id, name: DECORATIONS[id].name, svg: DECORATIONS[id].svg, builtin: true };
    });
    loadCustom().forEach(function (c) {
      out.push({ id: c.id, name: c.name, svg: compile(c.tpl), builtin: false, tpl: c.tpl });
    });
    return out;
  }

  function getFn(id) {
    if (DECORATIONS[id]) return DECORATIONS[id].svg;
    var hit = loadCustom().filter(function (x) { return x.id === id; })[0];
    return hit ? compile(hit.tpl) : null;
  }

  global.WeDecorations = {
    map: DECORATIONS,
    order: ORDER,
    getFn: getFn,
    custom: {
      list: loadCustom, add: addCustom, remove: removeCustom, validate: validate, save: saveCustom,
      prepare: prepare, extract: extract, addLines: addLines, fitSize: fitSize, fitScale: fitScale, geo: geo
    },
    all: all
  };
})(window);
