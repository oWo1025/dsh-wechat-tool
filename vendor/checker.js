/* ==========================================================
 * checker.js —— 微信兼容性体检
 * 扫描最终 HTML，找出会被微信过滤 / 失效的写法
 * ========================================================== */
(function (global) {
  'use strict';

  var RULES = [
    {
      id: 'class', level: 'error', re: /\sclass\s*=\s*["'][^"']*["']/gi,
      msg: '存在 class 属性，微信会全部删除，依赖它的样式会失效',
      fix: '改用内联 style'
    },
    {
      id: 'id', level: 'error', re: /\sid\s*=\s*["'][^"']*["']/gi,
      msg: '存在 id 属性，微信会删除（含 SVG 内部的 id）',
      fix: '删除，或改用其他方式定位'
    },
    {
      id: 'position', level: 'error', re: /position\s*:\s*(absolute|fixed|relative|sticky)/gi,
      msg: '使用了 position 定位，微信会整条声明删除或失效',
      fix: '改用 margin / padding / table 布局'
    },
    {
      id: 'float', level: 'error', re: /float\s*:\s*(left|right)/gi,
      msg: '使用了 float，公众号内行为不可预测',
      fix: '改用 inline-block 或 table 布局'
    },
    {
      id: 'flexgrid', level: 'warn', re: /display\s*:\s*(flex|grid)/gi,
      msg: '使用了 flex / grid，公众号支持不稳定，可能塌成上下堆叠',
      fix: '简单两栏可用 table，其余用 inline-block'
    },
    {
      id: 'animation', level: 'error', re: /(animation\s*:|transition\s*:|@keyframes|@media|:hover|:active|::before|::after)/gi,
      msg: '使用了动画 / 媒体查询 / 伪元素，微信完全没有对应机制',
      fix: '删除，公众号只支持静态样式'
    },
    {
      id: 'script', level: 'error', re: /<(script|iframe|link|form|input|button|select|textarea|video|audio|canvas)\b/gi,
      msg: '包含微信不支持的标签',
      fix: '替换为图片或纯文本'
    },
    {
      id: 'event', level: 'error', re: /\son(click|load|error|mouseover|mouseout|change|focus|blur)\s*=/gi,
      msg: '包含事件属性，会被安全过滤直接删除',
      fix: '删除'
    },
    {
      id: 'imgSrc', level: 'warn', re: /<img[^>]+src=["']([^"']+)["']/gi,
      check: function (m) {
        if (/^\/dsh-wechat-tool\/img\//.test(m[1])) return false;   // 本机托管图片，下面单独提示
        return !/^https?:\/\/mmbiz\.qpic\.cn/.test(m[1]) && !/^data:image\/svg/.test(m[1]);
      },
      msg: '图片不是微信图床地址，粘贴后大概率丢失',
      fix: '先在公众号素材库上传，换成 mmbiz.qpic.cn 的链接'
    },
    {
      id: 'imgLocal', level: 'warn', re: /<img[^>]+src=["'](\/dsh-wechat-tool\/img\/[^"']+)["']/gi,
      msg: '本机图片：预览可见，但复制到公众号前要先上传素材库并换成 mmbiz 链接',
      fix: '在公众号后台「素材库」上传这张图，再把正文里的链接替换成 mmbiz.qpic.cn 地址'
    },
    {
      id: 'imgBase64', level: 'warn', re: /<img[^>]+src=["']data:image\/(png|jpe?g|gif|webp)/gi,
      msg: '图片是 base64 内联数据，微信不会保存',
      fix: '上传素材库后替换链接'
    },
    {
      id: 'link', level: 'warn', re: /<a[^>]+href=["']([^"']+)["']/gi,
      check: function (m) {
        return !/^https?:\/\/mp\.weixin\.qq\.com/.test(m[1]) && m[1].indexOf('#') !== 0;
      },
      msg: '正文外链会被清空，公众号只允许已发布文章 / 名片 / 小程序链接',
      fix: '外链改放文末「阅读原文」'
    },
    {
      id: 'svgSize', level: 'warn', re: /<svg(?![^>]*\swidth\s*=)[^>]*>/gi,
      msg: 'SVG 缺少显式 width / height，iOS 上可能整个不显示',
      fix: '给 svg 标签加 width 和 height 属性'
    },
    {
      id: 'currentColor', level: 'error', re: /(currentColor|var\s*\()/gi,
      msg: '使用了 currentColor 或 CSS 变量，微信无法解析',
      fix: '改写成具体的 hex 颜色'
    },
    {
      id: 'bgImage', level: 'warn', re: /background(-image)?\s*:[^;]*url\(/gi,
      msg: '使用了背景图 URL，微信可能不加载',
      fix: '改成 <img> 标签'
    },
    {
      id: 'zIndex', level: 'warn', re: /z-index\s*:\s*(-?\d+)/gi,
      msg: 'z-index 生效需要父级是 flex，普通块内无效',
      fix: '删除'
    },
    {
      id: 'customFont', level: 'warn', re: /@font-face|font-family\s*:\s*[^;]*(url\(|\.ttf|\.woff2?|\.otf)/gi,
      msg: '引用了非系统字体，无法加载会回退默认字体',
      fix: '只用系统字体，特殊字形做成图片'
    },

    /* ---- SVG SMIL 动效：能发布，但不能走「复制粘贴」这条投递链路 ---- */
    {
      id: 'smilPaste', level: 'warn', re: /<animate(?:Transform|Motion)?\b[^>]*>/gi,
      msg: '检测到 SVG SMIL 动画：微信编辑器粘贴时会过滤掉，复制过去只剩静态图',
      fix: '改用左栏「点击动效」导出代码，由 F12 → Edit as HTML 导入；或换回静态装饰'
    },
    {
      id: 'svgRef', level: 'error', re: /(url\(#|href\s*=\s*["']#)/gi,
      msg: 'SVG 内部引用（url(#id) / href="#id"）依赖 id，微信会整段剥离',
      fix: '改成直接写死的图形与颜色，不用 defs / 渐变 / clipPath / mask'
    },
    {
      id: 'svgStyle', level: 'error', re: /<style\b|<foreignObject\b/gi,
      msg: 'SVG 内含 <style> 或 <foreignObject>，微信不会保留',
      fix: '全部改成内联属性（fill / stroke / stroke-width）'
    },
    {
      id: 'smilIdRef', level: 'error', re: /\sbegin\s*=\s*["']\s*[\w-]+\.(click|touchstart|mouseover)/gi,
      msg: 'SMIL begin 引用了元素 id，微信删掉 id 后触发会失效',
      fix: '只写事件名，例如 begin="touchstart;click"'
    }
  ];

  /* ==========================================================
   * 体积测量 —— 复制到公众号前的容量体检
   * 公众号编辑器保存正文有硬上限（实测约 10 MB），超了直接提示「超过 10 兆」保存失败。
   * 这里按 UTF-8 字节估算最终进剪贴板的那份 HTML，并拆成
   * 「装饰 / 图形 SVG」「图片」「正文文字」「标签与内联样式」四块，
   * 让用户在复制前就知道配额被什么吃掉了。
   * 纯文本实现（不依赖 DOM），Node 冒烟里也能直接跑。
   * ========================================================== */
  var LIMIT_BYTES = 10 * 1024 * 1024;      // 微信编辑器实测保存上限
  var SAFE_RATIO = 0.6;                    // < 60% 安全
  var DANGER_RATIO = 0.8;                  // >= 80% 极可能保存失败
  // 单块 SVG 分级（依据 2026-11 实测：内置装饰 231~542 B，正文 1.25 万字仅 356 KB，
  // 所以体积几乎全由自定义 SVG 决定）。8 KB 以下 1280 块才到 10 MB，可以不管。
  var SVG_OK = 8 * 1024;
  var SVG_WARN = 32 * 1024;
  var SVG_HEAVY = 128 * 1024;

  // 手写 UTF-8 字节数：TextEncoder 在部分环境不可用，且这里要能跑在 Node 里
  function utf8Bytes(s) {
    var n = 0;
    for (var i = 0; i < s.length; i++) {
      var c = s.charCodeAt(i);
      if (c < 0x80) n += 1;
      else if (c < 0x800) n += 2;
      else if (c >= 0xd800 && c <= 0xdbff) { n += 4; i++; }  // 代理对（emoji 等）按 4 字节
      else n += 3;
    }
    return n;
  }

  // 用栈匹配取出「顶层」<svg>…</svg>（嵌套 svg 不重复计算）
  function svgBlocks(s) {
    var re = /<svg\b[^>]*?(\/?)>|<\/svg\s*>/gi, m;
    var depth = 0, start = -1, out = [];
    while ((m = re.exec(s)) !== null) {
      if (m[0].charAt(1) === '/') {                 // </svg>
        if (depth > 0) {
          depth--;
          if (depth === 0 && start >= 0) {
            out.push({ html: s.slice(start, m.index + m[0].length), at: start });
            start = -1;
          }
        }
      } else if (m[1] === '/') {                    // <svg … />
        if (depth === 0) out.push({ html: m[0], at: m.index });
      } else {
        if (depth === 0) start = m.index;
        depth++;
      }
    }
    return out;
  }

  function sizeRisk(bytes) {
    var r = bytes / LIMIT_BYTES;
    if (r >= DANGER_RATIO) return 'danger';
    if (r >= SAFE_RATIO) return 'warn';
    return 'ok';
  }

  /* 单块体积分级：绝对阈值 + 占总体积比例，两种都要看。
   * 只按绝对值会漏掉「3 块 2 MB 的怪物体」，只按比例会把小文章里的普通装饰夸大。 */
  function blockLevel(bytes, total) {
    var share = total ? bytes / total : 0;
    if (bytes >= SVG_HEAVY || (bytes >= SVG_WARN && share >= 0.25)) return 'heavy';
    if (bytes >= SVG_WARN || (bytes >= SVG_OK && share >= 0.1)) return 'warn';
    return '';
  }

  function measure(html) {
    var s = String(html || '');
    var total = utf8Bytes(s);
    var blocks = svgBlocks(s), i, b;
    var svgBytes = 0, svgMax = 0, svgBig = 0, svgHeavy = 0, top = [];

    for (i = 0; i < blocks.length; i++) {
      b = utf8Bytes(blocks[i].html);
      svgBytes += b;
      var lv = blockLevel(b, total);
      if (lv === 'heavy') svgHeavy++;
      else if (lv === 'warn') svgBig++;
      if (b > svgMax) svgMax = b;
      top.push({
        kind: 'svg', bytes: b, no: i + 1,
        at: s.length ? blocks[i].at / s.length : 0,
        level: lv
      });
    }

    var imgRe = /<img\b[^>]*>/gi, im;
    var imgBytes = 0, base64Bytes = 0, imgCount = 0;
    while ((im = imgRe.exec(s)) !== null) {
      imgCount++;
      imgBytes += utf8Bytes(im[0]);
      var src = /src\s*=\s*["']([^"']*)["']/i.exec(im[0]);
      if (src && /^data:/i.test(src[1])) {
        var bb = utf8Bytes(src[1]);
        base64Bytes += bb;
        top.push({ kind: 'base64', bytes: bb, no: imgCount, at: im.index / (s.length || 1), level: 'heavy' });
      }
    }

    var textBytes = utf8Bytes(s.replace(/<[^>]+>/g, ''));
    var styleBytes = Math.max(0, total - svgBytes - imgBytes - textBytes);

    top.sort(function (a, b2) { return b2.bytes - a.bytes; });

    return {
      bytes: total,
      limit: LIMIT_BYTES,
      ratio: total / LIMIT_BYTES,
      risk: sizeRisk(total),
      svg: { bytes: svgBytes, count: blocks.length, max: svgMax, big: svgBig, heavy: svgHeavy },
      img: { bytes: imgBytes, count: imgCount, base64: base64Bytes },
      text: { bytes: textBytes },
      style: { bytes: styleBytes },
      top: top.slice(0, 5),
      bigCount: svgBig + svgHeavy
    };
  }

  function fmtBytes(n) {
    if (n >= 1024 * 1024) return (Math.round(n / 1024 / 102.4) / 10) + ' MB';
    if (n >= 1024) return Math.round(n / 1024) + ' KB';
    return n + ' B';
  }

  function check(html) {
    var issues = [];
    for (var i = 0; i < RULES.length; i++) {
      var r = RULES[i];
      r.re.lastIndex = 0;
      var m, hits = 0, sample = '';
      while ((m = r.re.exec(html)) !== null) {
        if (r.check && !r.check(m)) continue;
        hits++;
        if (!sample) sample = m[0].length > 46 ? m[0].slice(0, 46) + '...' : m[0];
        if (r.re.lastIndex === m.index) r.re.lastIndex++; // 防空匹配死循环
      }
      if (hits) issues.push({ id: r.id, level: r.level, count: hits, msg: r.msg, fix: r.fix, sample: sample });
    }

    var order = { error: 0, warn: 1, info: 2 };
    issues.sort(function (a, b) { return order[a.level] - order[b.level]; });

    // 统计
    var text = html.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
    var imgCount = (html.match(/<img\b/gi) || []).length;

    return {
      issues: issues,
      stats: {
        chars: text.length,
        images: imgCount,
        minutes: Math.max(1, Math.round(text.length / 400)), // 中文约 400 字/分钟
        size: measure(html)
      }
    };
  }

  var RULE_BY_ID = {};
  for (var ri = 0; ri < RULES.length; ri++) RULE_BY_ID[RULES[ri].id] = RULES[ri];

  /* 用同一条规则检测一个 HTML 片段命中了多少次。
   * 供「体检定位」判断某条问题落在哪个块上（逐块重新匹配，比按字符偏移更可靠）。 */
  function countIn(id, frag) {
    var r = RULE_BY_ID[id];
    if (!r) return 0;
    var s = String(frag || '');
    r.re.lastIndex = 0;
    var m, n = 0;
    while ((m = r.re.exec(s)) !== null) {
      if (!(r.check && !r.check(m))) n++;
      if (r.re.lastIndex === m.index) r.re.lastIndex++; // 防空匹配死循环
    }
    return n;
  }

  global.WeChecker = {
    check: check,
    countIn: countIn,
    hasRule: function (id) { return !!RULE_BY_ID[id]; },
    measure: measure,
    formatBytes: fmtBytes,
    limits: {
      bytes: LIMIT_BYTES,
      safe: SAFE_RATIO,
      danger: DANGER_RATIO,
      svgOk: SVG_OK,
      svgWarn: SVG_WARN,
      svgHeavy: SVG_HEAVY
    }
  };
})(window);
