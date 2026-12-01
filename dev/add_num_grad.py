# -*- coding: utf-8 -*-
"""新增两个排版元素：::: num 巨型序号（92px 斜体）与 :grad[] 渐变高亮。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-tool"


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, f"{rel}: {old[:50]!r} 命中 {n} 次"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# ---------------------------------------------------------------- 1. 解析：:grad[] 与 ::: num
patch(
    "vendor/markdown.js",
    [
        (
            "  var COLOR_MARKS = { color: 1, bg: 1, ul: 1, tag: 1 };",
            "  var COLOR_MARKS = { color: 1, bg: 1, ul: 1, tag: 1, grad: 1 };",
        ),
        (
            """        } else if (['tip', 'warn', 'danger', 'note', 'card', 'center'].indexOf(decl) > -1) {""",
            """        } else if (decl.indexOf('num') === 0) {
          // ::: num 01            —— 巨型序号（92px 斜体，仿爆款排版）
          // ::: num 01 ONE DESK   —— 数字后接一段说明会渲染成旁边的小标签
          var numRest = decl.slice(3).trim();
          var numSp = numRest.indexOf(' ');
          var numVal = numSp > -1 ? numRest.slice(0, numSp) : numRest;
          var numLabel = numSp > -1 ? numRest.slice(numSp + 1).trim() : '';
          blocks.push({ line: _ln, type: 'num', value: numVal || '01', label: numLabel });
        } else if (['tip', 'warn', 'danger', 'note', 'card', 'center'].indexOf(decl) > -1) {""",
        ),
    ],
)

# ---------------------------------------------------------------- 2. 渲染：num 块 + grad 行内
patch(
    "vendor/render.js",
    [
        (
            "  function renderBlock(b, th, ctx) {",
            """  // #rrggbb → rgba()：渐变高亮需要半透明色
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

  function renderBlock(b, th, ctx) {""",
        ),
        (
            """        // 行内美化：彩色文字 / 底纹 / 下划线 / 标签
        case 'icss': {
          var ihex = colorSpec(t.color, th) || th.colors.main;
          out += '<span style="' + WeThemes.inlineStyle(t.kind, ihex) + '">' + renderInline(t.c, th) + '</span>';
          break;
        }""",
            """        // 行内美化：彩色文字 / 底纹 / 下划线 / 标签 / 渐变高亮
        case 'icss': {
          var ihex = colorSpec(t.color, th) || th.colors.main;
          if (t.kind === 'grad') {
            // 仿爆款的暖色荧光笔：linear-gradient(100deg, 主色 35%, 主色 18%)
            var gbg = 'linear-gradient(100deg,' + rgbaOf(ihex, 0.45) + ',' + rgbaOf(ihex, 0.18) + ')';
            out += '<span style="background:' + gbg + ';padding:1px 4px;border-radius:3px;color:#3f3f46;">' +
              renderInline(t.c, th) + '</span>';
          } else {
            out += '<span style="' + WeThemes.inlineStyle(t.kind, ihex) + '">' + renderInline(t.c, th) + '</span>';
          }
          break;
        }

        // 巨型序号：92px 斜体 + 负字距，右侧可挂一行小标签
        case 'num': {
          var numColor = (th.palette && th.palette[3]) || th.colors.line || th.colors.sub;
          var numStyle = 'display:block;margin:56px 0 30px;';
          var lineStyle = 'margin:0 0 0 -3px;line-height:0.82;height:70px;white-space:nowrap;overflow:hidden;text-align:left;';
          var bigStyle = 'font-size:92px;line-height:0.82;font-weight:900;font-style:italic;letter-spacing:-3px;' +
            'color:' + numColor + ';font-family:Helvetica,Arial,sans-serif;';
          var labelStyle = 'margin-left:12px;font-size:11px;font-weight:800;letter-spacing:1.5px;' +
            'vertical-align:26px;color:' + th.colors.sub + ';';
          return '<section style="' + numStyle + '"><p style="' + lineStyle + '"><span style="' + bigStyle + '">' +
            esc(String(b.value || '01')) + '</span>' +
            (b.label ? '<span style="' + labelStyle + '">' + esc(String(b.label)) + '</span>' : '') +
            '</p></section>';
        }""",
        ),
    ],
)

# ---------------------------------------------------------------- 3. 元素库入口
p = os.path.join(ROOT, "src", "shell.js")
s = open(p, encoding="utf-8").read()

anchor_inline = "{ name: '高亮', md: ':bg[{{sel}}]:', inline: true, ph: '文字' },"
assert s.count(anchor_inline) == 1, s.count(anchor_inline)
s = s.replace(
    anchor_inline,
    anchor_inline + "\n        { name: '渐变高亮', md: ':grad[{{sel}}]:', inline: true, ph: '文字' },",
)

# 找到「结构」分组，追加巨型序号
import re

m = re.search(r"\{ group: '结构', items: \[", s)
assert m, "找不到结构分组"
idx = m.end()
s = s[:idx] + "\n        { name: '巨型序号', md: '\\n::: num 01\\n:::\\n' }," + s[idx:]

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok src/shell.js（元素库两个入口）")
