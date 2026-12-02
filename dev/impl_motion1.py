# -*- coding: utf-8 -*-
"""0.24.0 第一期：动态 SVG —— 白名单放行 SMIL、归一化管线、三档模式、独立动效通道。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, f"{rel}: {old[:48]!r} 命中 {s.count(old)}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# ---------------------------------------------------------------- 1. 解析 ::: motion
patch(
    "vendor/markdown.js",
    [
        (
            """        } else if (decl.indexOf('chapter') === 0) {""",
            """        } else if (decl.indexOf('motion') === 0) {
          // ::: motion <id>  —— 动态 SVG（由客户端按 id 查表，渲染成 section 包裹的内联 svg）
          var moId = decl.slice(6).trim().split(/\\s+/)[0];
          if (moId) blocks.push({ line: _ln, type: 'motion', id: moId });
        } else if (decl.indexOf('chapter') === 0) {""",
        ),
    ],
)

# ---------------------------------------------------------------- 2. 渲染 motion
patch(
    "vendor/render.js",
    [
        (
            """      // 章节头：巨号数字 + PART 小标签 + 标题 + 胶囊下划线（照原文实测参数）""",
            """      // 动态 SVG：交给主题上的 motion(id) 解析器输出（客户端会把用户上传的动画挂上去）
      case 'motion': {
        if (typeof th.motion !== 'function') return '';
        var moHtml = th.motion(String(b.id || ''));
        return moHtml || '';
      }

      // 章节头：巨号数字 + PART 小标签 + 标题 + 胶囊下划线（照原文实测参数）""",
        ),
    ],
)

# ---------------------------------------------------------------- 3. 客户端：白名单 + 归一化 + UI
P = os.path.join(ROOT, "src", "shell.js")
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    assert s.count(old) == 1, f"{label}: {s.count(old)}"
    s = s.replace(old, new)
    print("ok", label)


# 3.1 白名单：放行动画标签 + SMIL 属性
sub(
    """      'svg', 'g', 'defs', 'path', 'circle', 'ellipse', 'rect', 'line', 'polyline', 'polygon', 'use',""",
    """      'svg', 'g', 'defs', 'path', 'circle', 'ellipse', 'rect', 'line', 'polyline', 'polygon', 'use',
      'animate', 'animateTransform', 'animateMotion', 'set',""",
    "tags",
)

sub(
    """      'id', 'data-b', 'xmlns', 'xmlns:xlink', 'xlink:href', 'clip-path', 'mask', 'letter-spacing',
    ])""",
    """      'id', 'data-b', 'xmlns', 'xmlns:xlink', 'xlink:href', 'clip-path', 'mask', 'letter-spacing',
      // SMIL：微信支持这套动画，必须放行这些属性，否则动画会变成死的静态标签
      'attributeName', 'attributeType', 'from', 'to', 'values', 'dur', 'begin', 'end',
      'repeatCount', 'repeatDur', 'calcMode', 'keyTimes', 'keySplines', 'keyPoints',
      'additive', 'accumulate', 'restart', 'by', 'rotate', 'path', 'type', 'mode',
    ])""",
    "attrs",
)

# 3.2 安全边界：禁止用动画改 href（老 XSS 手法）
sub(
    """            const tag = String(child.tagName || '').toLowerCase()
            if (!ALLOWED_TAGS.has(tag)) {
              child.remove()
              continue
            }""",
    """            const tag = String(child.tagName || '').toLowerCase()
            if (!ALLOWED_TAGS.has(tag)) {
              child.remove()
              continue
            }
            // SMIL 可以改任意属性：禁止把 href / xlink:href 当动画目标
            if (tag === 'set' || tag === 'animate' || tag === 'animatetransform' || tag === 'animatemotion') {
              const target = String(child.getAttribute('attributeName') || '').toLowerCase()
              if (target === 'href' || target === 'xlink:href') {
                child.remove()
                continue
              }
            }""",
    "smil-guard",
)

# 3.3 动效存储与归一化（模块级，放在配色工具之后）
sub(
    "    /** 文风档案：存在 localStorage",
    """    /* ------------------------------------------------------------------
     * 动态 SVG：存储、归一化、三档模式
     * 依据实测结论（微信支持 SMIL，但粘贴必然丢动画、且剥离 defs/滤镜/渐变）：
     *   static    剥掉全部动画，只留图形
     *   auto      保留源时间轴，begin 统一改成 0s
     *   auto+loop 在 auto 基础上给缺 repeatCount 的动画补 indefinite
     * ------------------------------------------------------------------ */
    const MOTION_KEY = 'dsh-wechat-typeset.motion.v1'
    const MOTION_LIMIT = 12

    function loadMotions() {
      try {
        const raw = window.localStorage ? window.localStorage.getItem(MOTION_KEY) : null
        const list = raw ? JSON.parse(raw) : []
        return Array.isArray(list) ? list.slice(0, MOTION_LIMIT) : []
      } catch {
        return []
      }
    }

    function saveMotions(list) {
      try {
        if (window.localStorage) window.localStorage.setItem(MOTION_KEY, JSON.stringify(list.slice(0, MOTION_LIMIT)))
        return true
      } catch (error) {
        console.error('[dsh-wechat-tool] 动效写入失败：', error)
        return false
      }
    }

    /** 把渐变换成中间色标：微信会剥掉 url(#…)，写 none 会让整块图形消失 */
    function flattenGradients(svg) {
      const stops = {}
      const gradRe = /<(linearGradient|radialGradient)[^>]*id=["']([^"']+)["'][^>]*>([\\s\\S]*?)<\\/\\1>/gi
      let m
      while ((m = gradRe.exec(svg)) !== null) {
        const colors = []
        const stopRe = /stop-color=["']([^"']+)["']/gi
        let st
        while ((st = stopRe.exec(m[3])) !== null) colors.push(st[1])
        if (colors.length) stops[m[2]] = colors[Math.floor(colors.length / 2)]
      }
      let out = svg.replace(/url\\(\\s*#([^)\\s]+)\\s*\\)/gi, (all, id) => stops[id] || '#9aa3ad')
      return out
    }

    /** 把 <style> 里的 .cls{fill:…} 内联到元素上，再删掉 style/class（设计工具导出物常见） */
    function inlineClassStyles(svg) {
      const rules = {}
      let out = svg
      out = out.replace(/<style[^>]*>([\\s\\S]*?)<\\/style>/gi, (all, css) => {
        const ruleRe = /\\.([\\w-]+)\\s*\\{([^}]*)\\}/g
        let r
        while ((r = ruleRe.exec(css)) !== null) {
          const decls = {}
          r[2].split(';').forEach((d) => {
            const i = d.indexOf(':')
            if (i > 0) decls[d.slice(0, i).trim()] = d.slice(i + 1).trim()
          })
          rules[r[1]] = decls
        }
        return ''
      })
      if (Object.keys(rules).length) {
        out = out.replace(/<([a-zA-Z]+)([^>]*\\bclass=["']([^"']+)["'][^>]*)>/g, (all, tag, attrs, cls) => {
          const decls = rules[String(cls).trim()]
          if (!decls) return all
          let extra = ''
          Object.keys(decls).forEach((k) => {
            if (new RegExp('\\\\b' + k + '=', 'i').test(attrs)) return
            if (k === 'fill' || k === 'stroke' || k === 'fill-opacity' || k === 'stroke-width') extra += ' ' + k + '="' + decls[k] + '"'
          })
          return '<' + tag + attrs + extra + '>'
        })
      }
      return out
    }

    /** 归一化：去脚本/foreignObject/defs/id/class，渐变降级，按模式处理动画 */
    function normalizeMotion(raw, mode) {
      let svg = String(raw || '')
      const i = svg.indexOf('<svg')
      if (i > 0) svg = svg.slice(i)
      const j = svg.lastIndexOf('</svg>')
      if (j > 0) svg = svg.slice(0, j + 6)
      svg = svg.replace(/<script[\\s\\S]*?<\\/script>/gi, '')
      svg = svg.replace(/<foreignObject[\\s\\S]*?<\\/foreignObject>/gi, '')
      svg = svg.replace(/<filter[\\s\\S]*?<\\/filter>/gi, '').replace(/<mask[\\s\\S]*?<\\/mask>/gi, '')
      svg = inlineClassStyles(svg)
      svg = flattenGradients(svg)
      svg = svg.replace(/var\\(\\s*--[\\w-]+\\s*,\\s*([^)]+)\\)/g, '$1')
      svg = svg.replace(/<defs[\\s\\S]*?<\\/defs>/gi, '')
      svg = svg.replace(/\\s(?:id|class)=["'][^"']*["']/gi, '')

      if (mode === 'static') {
        svg = svg.replace(/<(animate|animateTransform|animateMotion|set)\\b[^>]*\\/>/gi, '')
        svg = svg.replace(/<(animate|animateTransform|animateMotion|set)\\b[^>]*>[\\s\\S]*?<\\/\\1>/gi, '')
      } else {
        svg = svg.replace(/(<(?:animate|animateTransform|animateMotion|set)\\b[^>]*?)\\bbegin=["'][^"']*["']/gi, '$1begin="0s"')
        svg = svg.replace(/(<(?:animate|animateTransform|animateMotion|set)\\b)(?![^>]*\\bbegin=)/gi, '$1 begin="0s"')
        if (mode === 'auto+loop') {
          svg = svg.replace(/(<(?:animate|animateTransform|animateMotion)\\b)(?![^>]*\\brepeatCount=)/gi, '$1 repeatCount="indefinite"')
        }
      }

      // 根标签补尺寸与自适应
      svg = svg.replace(/<svg\\b([^>]*)>/i, (all, attrs) => {
        let a = attrs
        if (!/\\swidth=/.test(a)) a += ' width="600"'
        if (!/\\sheight=/.test(a)) a += ' height="400"'
        if (!/viewBox=/i.test(a) && !/\\swidth=|\\sheight=/.test(attrs)) a += ' viewBox="0 0 600 400"'
        a = a.replace(/\\sstyle=["'][^"']*["']/gi, '')
        a += ' style="display:block;width:100%;max-width:100%;height:auto;"'
        return '<svg' + a + '>'
      })
      return svg.trim()
    }

    /** 动效在正文里的包裹：必须套一层 section，直接放 span/leaf 里会被编辑器清洗 */
    function motionMarkup(item) {
      if (!item || !item.svg) return ''
      return (
        '<section style="margin:20px 0;text-align:center;">' +
        '<section style="display:inline-block;max-width:100%;line-height:0;">' +
        item.svg +
        '</section></section>'
      )
    }

    /** 文风档案：存在 localStorage""",
    "motion-core",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js 核心 ->", len(s))
