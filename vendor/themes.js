/* ==========================================================
 * themes.js —— 主题系统（基础色 + 派生 + 模板）
 *
 * 设计：每个主题只定义 11 个基础变量，其余色值由代码派生，
 * 样式统一走带占位符的模板。这样「自定义色板」只需要改几个色值，
 * 整套排版会自动跟着变。
 *
 * 微信硬约束：
 *   1. 只能用内联 style，class 会被删除
 *   2. 不能有 position / float / animation / @media / 伪元素
 *   3. 边距用 px；字体只能写系统字体族
 *   4. style 属性用双引号包裹，字体名必须用单引号，否则截断属性
 * ========================================================== */
(function (global) {
  'use strict';

  var SYS_FONT = "-apple-system,BlinkMacSystemFont,'Helvetica Neue','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif";
  var MONO_FONT = "Menlo,Consolas,'Courier New','PingFang SC','Microsoft YaHei',monospace";

  /* ---------- 颜色工具 ---------- */
  function hex2rgb(h) {
    h = String(h).replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  function rgb2hex(r, g, b) {
    function c(n) { n = Math.max(0, Math.min(255, Math.round(n))); return (n < 16 ? '0' : '') + n.toString(16); }
    return '#' + c(r) + c(g) + c(b);
  }
  // ratio=0 返回 a，=1 返回 b
  function mix(a, b, ratio) {
    var x = hex2rgb(a), y = hex2rgb(b);
    return rgb2hex(x[0] + (y[0] - x[0]) * ratio, x[1] + (y[1] - x[1]) * ratio, x[2] + (y[2] - x[2]) * ratio);
  }
  function luma(h) {
    var c = hex2rgb(h);
    return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255;
  }

  /* ---------- 由基础变量派生全部色值 ---------- */
  function derive(base) {
    var dark = luma(base.codeBg) < 0.5;
    return {
      main: base.main,
      mainSoft: mix(base.main, '#ffffff', 0.55),
      text: base.text,
      textStrong: mix(base.text, '#000000', 0.22),
      textSub: base.textSub,
      line: base.line,
      bgSoft: base.bgSoft,
      codeBg: base.codeBg,
      codeText: dark ? mix('#ffffff', base.codeBg, 0.14) : mix('#000000', base.codeBg, 0.14),
      codeMute: dark ? mix(base.codeBg, '#ffffff', 0.52) : mix(base.codeBg, '#000000', 0.45),
      quoteText: mix(base.text, base.bgSoft, 0.42),
      linkText: mix(base.main, '#000000', 0.18),
      linkLine: mix(base.main, '#ffffff', 0.42),
      markBg: mix(base.main, '#ffffff', 0.78),
      markText: mix(base.main, '#000000', 0.38),
      codeInBg: mix(base.bgSoft, base.main, 0.09),
      codeInText: mix(base.main, '#000000', 0.32),
      tip: base.tip, tipBg: mix(base.tip, '#ffffff', 0.89), tipText: mix(base.tip, '#000000', 0.38),
      warn: base.warn, warnBg: mix(base.warn, '#ffffff', 0.89), warnText: mix(base.warn, '#000000', 0.38),
      danger: base.danger, dangerBg: mix(base.danger, '#ffffff', 0.89), dangerText: mix(base.danger, '#000000', 0.38),
      noteBg: mix(base.bgSoft, base.main, 0.06),
      cardBg: luma(base.bgSoft) > 0.9 ? '#ffffff' : mix(base.bgSoft, '#ffffff', 0.5),
      lh: base.lh, ls: base.ls
    };
  }

  /* ---------- 样式模板（%XXX% 为占位符） ---------- */
  function template() {
    return {
      page: 'font-size:15px;color:%TEXT%;line-height:%LH%;letter-spacing:%LS%px;word-break:break-word;font-family:' + SYS_FONT + ';',
      p: 'margin:0 0 16px;font-size:15px;color:%TEXT%;line-height:%LH%;letter-spacing:%LS%px;text-align:justify;',
      h2: 'margin:30px 0 14px;font-size:18px;font-weight:bold;color:%TEXT_STRONG%;line-height:1.5;border-left:4px solid %MAIN%;padding-left:10px;',
      h3: 'margin:24px 0 12px;font-size:16px;font-weight:bold;color:%TEXT_STRONG%;line-height:1.5;border-left:3px solid %MAIN_SOFT%;padding-left:9px;',
      h4: 'margin:20px 0 10px;font-size:15px;font-weight:bold;color:%TEXT_STRONG%;line-height:1.5;',
      h5: 'margin:18px 0 10px;font-size:14px;font-weight:bold;color:%TEXT%;line-height:1.5;',
      h6: 'margin:16px 0 8px;font-size:14px;font-weight:bold;color:%TEXT_SUB%;line-height:1.5;',
      strong: 'font-weight:bold;color:%TEXT_STRONG%;',
      em: 'font-style:italic;color:%QUOTE_TEXT%;',
      del: 'text-decoration:line-through;color:%TEXT_SUB%;',
      mark: 'background-color:%MARK_BG%;color:%MARK_TEXT%;padding:1px 3px;border-radius:2px;',
      codeInline: 'background-color:%CODEIN_BG%;color:%CODEIN_TEXT%;padding:2px 5px;border-radius:3px;font-size:13px;font-family:' + MONO_FONT + ';',
      link: 'color:%LINK_TEXT%;text-decoration:none;border-bottom:1px solid %LINK_LINE%;',
      quote: 'margin:16px 0;padding:12px 14px;background-color:%BG_SOFT%;border-left:3px solid %MAIN_SOFT%;color:%QUOTE_TEXT%;font-size:14px;line-height:%LH%;',
      quoteP: 'margin:0;font-size:14px;color:%QUOTE_TEXT%;line-height:%LH%;',
      list: 'margin:14px 0;padding-left:22px;',
      li: 'margin:6px 0;font-size:15px;color:%TEXT%;line-height:%LH%;',
      codeBlock: 'margin:18px 0;padding:14px 16px;background-color:%CODE_BG%;border-radius:6px;color:%CODE_TEXT%;font-size:13px;line-height:1.7;font-family:' + MONO_FONT + ';white-space:pre-wrap;word-break:break-word;',
      codeLang: 'display:block;margin:-4px 0 8px;font-size:11px;color:%CODE_MUTE%;letter-spacing:1px;font-family:' + MONO_FONT + ';',
      table: 'width:100%;border-collapse:collapse;margin:18px 0;font-size:14px;',
      th: 'padding:9px 10px;background-color:%BG_SOFT%;color:%TEXT_STRONG%;font-weight:bold;text-align:left;border:1px solid %LINE%;',
      td: 'padding:9px 10px;color:%TEXT%;border:1px solid %LINE%;line-height:1.7;',
      img: 'max-width:100%;height:auto;display:block;margin:0 auto;border-radius:6px;',
      imgWrap: 'margin:18px 0;text-align:center;',
      caption: 'margin:8px 0 0;font-size:13px;color:%TEXT_SUB%;text-align:center;line-height:1.6;',
      box: {
        tip: 'margin:18px 0;padding:13px 15px;background-color:%TIP_BG%;border-left:3px solid %TIP%;border-radius:4px;',
        warn: 'margin:18px 0;padding:13px 15px;background-color:%WARN_BG%;border-left:3px solid %WARN%;border-radius:4px;',
        danger: 'margin:18px 0;padding:13px 15px;background-color:%DANGER_BG%;border-left:3px solid %DANGER%;border-radius:4px;',
        note: 'margin:18px 0;padding:13px 15px;background-color:%NOTE_BG%;border-left:3px solid %MAIN_SOFT%;border-radius:4px;',
        card: 'margin:18px 0;padding:16px 18px;background-color:%CARD_BG%;border:1px solid %LINE%;border-radius:8px;',
        center: 'margin:18px 0;text-align:center;'
      },
      boxText: {
        tip: 'color:%TIP_TEXT%;', warn: 'color:%WARN_TEXT%;', danger: 'color:%DANGER_TEXT%;',
        note: 'color:%QUOTE_TEXT%;', card: 'color:%TEXT%;', center: ''
      },
      decoWrap: 'margin:20px 0;text-align:center;line-height:0;font-size:0;',
      decoWrapLeft: 'margin:20px 0;text-align:left;line-height:0;font-size:0;',
      decoWrapRight: 'margin:20px 0;text-align:right;line-height:0;font-size:0;',
      // 行内装饰：跟着文字走，不独占一行（用于标题前、段首、列表项里）
      decoInline: 'display:inline-block;vertical-align:middle;margin:0 4px;',
      // 行内字号/位置（em 相对父级字号，跟着标题或正文一起缩放）
      // sup/sub 用 font-size 缩小后再给 vertical-align 一个长度：
      //   长度的 em 按「元素自身字号」算（= 0.72 × 父级），0.55em ≈ 父级 0.4em，上标位置才对
      inlineSz: {
        big: 'font-size:1.15em;',
        small: 'font-size:0.85em;',
        sup: 'font-size:0.72em;vertical-align:0.55em;',
        sub: 'font-size:0.72em;vertical-align:-0.2em;'
      },
      // 序号标记：用纯内联 CSS 画底色，不依赖 SVG <text>（微信里 SVG 文字渲染不可靠）
      // vertical-align 不写在这里 —— 序号盒是固定 22px，而周围文字字号会变
      // （标题 18px / 正文 15px），要视觉居中，序号需要上移的像素数随字号变化，
      // 所以由 render.js 按当前块字号算出 px 值再拼进去（见 badgeAv()）。
      badge: 'display:inline-block;box-sizing:border-box;text-align:center;font-weight:bold;white-space:nowrap;margin:0 5px 0 0;font-family:' + SYS_FONT + ';',
      badgeCircle: 'border-radius:50%;background-color:%MAIN%;color:#ffffff;',
      badgeSoft: 'border-radius:50%;background-color:%MAIN_SOFT%;color:%MAIN%;',
      badgeOutline: 'border-radius:50%;border:1px solid %MAIN%;background-color:transparent;color:%MAIN%;',
      badgeSquare: 'border-radius:3px;background-color:%MAIN%;color:#ffffff;',
      badgeTag: 'border-radius:9px;background-color:%MAIN_SOFT%;color:%MAIN%;padding:2px 8px;',
      badgePlain: 'color:%MAIN%;',
      divider: {
        line: 'margin:26px 0;height:1px;line-height:0;font-size:0;border-top:1px solid %LINE%;',
        bold: 'margin:26px 0;height:2px;line-height:0;font-size:0;border-top:2px solid %MAIN_SOFT%;',
        dashed: 'margin:26px 0;height:1px;line-height:0;font-size:0;border-top:1px dashed %MAIN_SOFT%;',
        short: 'margin:26px auto;width:56px;height:2px;line-height:0;font-size:0;background-color:%MAIN%;'
      }
    };
  }

  /* ---------- 预设主题：只定义 11 个基础量 ---------- */
  var PRESETS = {
    morandi: {
      id: 'morandi', name: '莫兰迪·雅',
      base: { main: '#7d8c85', text: '#3f4a54', textSub: '#8b949a', line: '#e4e1db', bgSoft: '#faf8f5', codeBg: '#383c42', tip: '#7d8c85', warn: '#d5ab6d', danger: '#cb8d86', lh: 1.8, ls: 0.4 }
    },
    ink: {
      id: 'ink', name: '极简·墨',
      base: { main: '#2b2b2b', text: '#2b2b2b', textSub: '#8a8a8a', line: '#e6e6e6', bgSoft: '#f7f7f7', codeBg: '#1f1f1f', tip: '#2b2b2b', warn: '#8a8a8a', danger: '#5a5a5a', lh: 1.8, ls: 0.3 },
      // 极简主题：标题改用下边框，不用竖条
      override: {
        h2: 'margin:30px 0 14px;font-size:19px;font-weight:bold;color:%TEXT_STRONG%;line-height:1.5;padding-bottom:8px;border-bottom:1px solid %LINE%;',
        h3: 'margin:24px 0 12px;font-size:16px;font-weight:bold;color:%TEXT_STRONG%;line-height:1.5;'
      }
    },
    sand: {
      id: 'sand', name: '暖砂·笺',
      base: { main: '#b08968', text: '#4a4038', textSub: '#a2958a', line: '#e8ddcd', bgSoft: '#fdf9f3', codeBg: '#40382f', tip: '#b08968', warn: '#d9a441', danger: '#c47b6a', lh: 1.85, ls: 0.4 },
      override: {
        h2: 'margin:30px 0 14px;font-size:18px;font-weight:bold;color:%TEXT_STRONG%;line-height:1.5;padding:7px 12px;background-color:%BG_SOFT%;border-radius:4px;'
      }
    },
    teal: {
      id: 'teal', name: '松石·清',
      base: { main: '#3f888f', text: '#35494d', textSub: '#7a9ba0', line: '#dce8e8', bgSoft: '#f4f9f9', codeBg: '#22403f', tip: '#3f888f', warn: '#cfa64f', danger: '#c4807a', lh: 1.8, ls: 0.4 },
      override: {
        h2: 'margin:30px 0 14px;font-size:18px;font-weight:bold;color:%TEXT_STRONG%;line-height:1.5;border-bottom:2px solid %MAIN%;display:inline-block;padding-bottom:5px;'
      }
    }
  };

  /* ---------- 序号配色方案（预设） ----------
   * 给 :no[样式@色:文字]: 里的「色」用：
   *   数字 n → 方案第 n 色（1 起）
   *   #hex   → 直接指定
   *   auto   → 同一块内按出现顺序轮转（每块从第 1 色重新开始）
   * 不写 @ 时仍用主题主色，完全向后兼容。
   */
  var PALETTES = {
    fresh: { id: 'fresh', name: '清新四色', colors: ['#e8865c', '#e0b34a', '#4f9e77', '#4f7fae'] },
    vivid: { id: 'vivid', name: '鲜明六色', colors: ['#d9534f', '#d9962b', '#3d9e63', '#3d7fb8', '#8a5aa8', '#2f9c95'] },
    candy: { id: 'candy', name: '糖果六色', colors: ['#f4917f', '#e8c86a', '#86c48f', '#7fb2dd', '#b795d1', '#6cc5bc'] },
    deep: { id: 'deep', name: '浓色四色', colors: ['#b23a34', '#a9722a', '#2e7d5b', '#2f6690'] }
  };

  /* ---------- 用任意底色生成序号样式 ----------
   * 微信只认写死的 hex，所以这里把 %MAIN% / %MAIN_SOFT% 换成指定颜色。
   * 底色偏亮时自动改用深色文字（否则白字落在浅黄底上会看不见）。
   */
  function badgeStyle(style, hex) {
    var t = template();
    var key = 'badge' + style.charAt(0).toUpperCase() + style.slice(1);
    var raw = t[key] || t.badgeCircle;
    var onSolid = luma(hex) > 0.62 ? mix(hex, '#000000', 0.5) : '#ffffff'; // 实心 / 方块底上的文字
    var fg = luma(hex) > 0.72 ? mix(hex, '#000000', 0.42) : hex;           // 描边 / 纯文字的色
    return String(raw)
      .replace(/%MAIN_SOFT%/g, mix(hex, '#ffffff', 0.55))
      .replace(/color:%MAIN%/g, 'color:' + fg)
      .replace(/%MAIN%/g, hex)
      .replace(/color:#ffffff/g, 'color:' + onSolid);
  }

  /* ---------- 行内美化样式（颜色可指定） ----------
   * 给 :color[色:文字]: / :bg[色:文字]: / :ul[色:文字]: / :tag[色:文字]: / :kv[标签|值]: 用。
   * 和序号同理：微信只认写死的 hex，所以这里把颜色算好再输出完整 style。
   * 底色一律用「淡底 + 同色深字」，避免出现浅黄底配白字这种看不见的组合。
   */
  function inlineStyle(kind, hex) {
    var soft = mix(hex, '#ffffff', 0.78);       // 淡底
    var softText = mix(hex, '#000000', 0.35);   // 淡底上的字
    var onSolid = luma(hex) > 0.62 ? mix(hex, '#000000', 0.5) : '#ffffff';
    switch (kind) {
      // 彩色文字：颜色太浅（黄、浅绿）时压暗，否则在白色正文里看不清
      case 'color': return 'color:' + (luma(hex) > 0.72 ? mix(hex, '#000000', 0.35) : hex) + ';';
      case 'bg': return 'background-color:' + soft + ';color:' + softText + ';padding:1px 5px;border-radius:3px;';
      case 'ul': return 'border-bottom:2px solid ' + hex + ';padding-bottom:1px;';
      case 'tag': return 'display:inline-block;background-color:' + soft + ';color:' + softText +
        ';border-radius:9px;padding:2px 9px;font-size:13px;line-height:1.5;margin:0 4px 0 0;';
      case 'kvL': return 'display:inline-block;background-color:' + soft + ';color:' + softText +
        ';border-radius:3px 0 0 3px;padding:2px 8px;font-size:13px;line-height:1.5;';
      case 'kvR': return 'display:inline-block;background-color:' + hex + ';color:' + onSolid +
        ';border-radius:0 3px 3px 0;padding:2px 8px;font-size:13px;line-height:1.5;';
    }
    return '';
  }

  /* ---------- 把占位符替换成实际色值 ---------- */
  function fill(str, v) {
    return String(str)
      .replace(/%MAIN_SOFT%/g, v.mainSoft)
      .replace(/%MAIN%/g, v.main)
      .replace(/%TEXT_STRONG%/g, v.textStrong)
      .replace(/%TEXT_SUB%/g, v.textSub)
      .replace(/%TEXT%/g, v.text)
      .replace(/%QUOTE_TEXT%/g, v.quoteText)
      .replace(/%LINK_TEXT%/g, v.linkText)
      .replace(/%LINK_LINE%/g, v.linkLine)
      .replace(/%MARK_BG%/g, v.markBg)
      .replace(/%MARK_TEXT%/g, v.markText)
      .replace(/%CODEIN_BG%/g, v.codeInBg)
      .replace(/%CODEIN_TEXT%/g, v.codeInText)
      .replace(/%CODE_MUTE%/g, v.codeMute)
      .replace(/%CODE_TEXT%/g, v.codeText)
      .replace(/%CODE_BG%/g, v.codeBg)
      .replace(/%BG_SOFT%/g, v.bgSoft)
      .replace(/%CARD_BG%/g, v.cardBg)
      .replace(/%NOTE_BG%/g, v.noteBg)
      .replace(/%TIP_BG%/g, v.tipBg).replace(/%TIP_TEXT%/g, v.tipText).replace(/%TIP%/g, v.tip)
      .replace(/%WARN_BG%/g, v.warnBg).replace(/%WARN_TEXT%/g, v.warnText).replace(/%WARN%/g, v.warn)
      .replace(/%DANGER_BG%/g, v.dangerBg).replace(/%DANGER_TEXT%/g, v.dangerText).replace(/%DANGER%/g, v.danger)
      .replace(/%LINE%/g, v.line)
      .replace(/%LH%/g, v.lh)
      .replace(/%LS%/g, v.ls);
  }

  function walk(obj, v) {
    var out = {}, k;
    for (k in obj) {
      if (!Object.prototype.hasOwnProperty.call(obj, k)) continue;
      out[k] = (typeof obj[k] === 'string') ? fill(obj[k], v) : walk(obj[k], v);
    }
    return out;
  }

  /* ---------- 生成完整主题 ---------- */
  function resolve(base, override) {
    var v = derive(base);
    var th = walk(template(), v);
    if (override) {
      var k;
      for (k in override) {
        if (Object.prototype.hasOwnProperty.call(override, k)) th[k] = fill(override[k], v);
      }
    }
    th.colors = { main: v.main, text: v.text, sub: v.textSub, line: v.line, bg: v.bgSoft };
    th.vars = v;
    return th;
  }

  /* ---------- 对外接口 ---------- */
  var cache = {};
  function get(id) {
    if (cache[id]) return cache[id];
    var p = PRESETS[id] || PRESETS.morandi;
    cache[id] = resolve(p.base, p.override);
    cache[id].id = p.id;
    cache[id].name = p.name;
    return cache[id];
  }

  // 自定义主题：传入 base 对象 + 可选 id / name，实时生成。
  // 支持多个自定义主题（自定义1、自定义2…），各自有独立 id 与名称。
  // override 可选：整篇模板的标题样式覆盖（写法同预设主题的 override，占位符 %MAIN% 等）。
  function custom(base, id, name, override) {
    var th = resolve(base, override || null);
    th.id = id || 'custom';
    th.name = name || '自定义';
    return th;
  }

  function defaultBase() {
    return JSON.parse(JSON.stringify(PRESETS.morandi.base));
  }

  global.WeThemes = {
    order: ['morandi', 'ink', 'sand', 'teal'],
    presets: PRESETS,
    palettes: PALETTES,
    paletteOrder: ['fresh', 'vivid', 'candy', 'deep'],
    get: get,
    custom: custom,
    defaultBase: defaultBase,
    resolve: resolve,
    badgeStyle: badgeStyle,
    inlineStyle: inlineStyle,
    utils: { mix: mix, luma: luma, hex2rgb: hex2rgb, rgb2hex: rgb2hex }
  };
})(window);
