# -*- coding: utf-8 -*-
"""新增 ::: chapter 块：巨号序号 + PART 小标签 + 23px 标题 + 渐变胶囊下划线（按原文参数）。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, f"{rel}: {old[:40]!r} 命中 {s.count(old)}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# ---------------------------------------------------------------- 1. 解析 chapter
patch(
    "vendor/markdown.js",
    [
        (
            """        } else if (decl.indexOf('num') === 0) {""",
            """        } else if (decl.indexOf('chapter') === 0) {
          // ::: chapter 01 | PART 01 | 标题文字
          // 与原文一致：巨号数字 + 右上小标签 + 负上边距贴上去的标题 + 胶囊下划线
          var chParts = decl.slice(7).split('|');
          blocks.push({
            line: _ln,
            type: 'chapter',
            value: (chParts[0] || '01').trim(),
            label: (chParts[1] || '').trim(),
            title: (chParts[2] || '').trim()
          });
        } else if (decl.indexOf('num') === 0) {""",
        ),
    ],
)

# ---------------------------------------------------------------- 2. 渲染 chapter
patch(
    "vendor/render.js",
    [
        (
            """      // 巨型序号：92px 斜体 + 负字距，右侧可挂一行小标签（仿爆款排版）
      case 'num': {""",
            """      // 章节头：巨号数字 + PART 小标签 + 标题 + 胶囊下划线（照原文实测参数）
      case 'chapter': {
        var chBase = (th.palette && th.palette[3]) || th.colors.line || '#dab196';
        var chAccent = (th.palette && th.palette[0]) || th.colors.main || '#c9643e';
        var chWrap = 'margin:56px 0 30px;';
        var chLine = 'margin:0 0 0 -3px;line-height:0.82;height:70px;white-space:nowrap;overflow:hidden;';
        var chBig = 'font-size:92px;line-height:0.82;font-weight:900;font-style:italic;letter-spacing:-3px;' +
          'color:' + chBase + ';font-family:Helvetica,Arial,sans-serif;';
        var chLabel = 'font-size:11px;font-weight:800;letter-spacing:3px;color:' + chAccent +
          ';margin-left:14px;vertical-align:30px;';
        var chTitleWrap = 'margin:-20px 0 0 10px;';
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
      case 'num': {""",
        ),
    ],
)

# ---------------------------------------------------------------- 3. 元素库入口
p = os.path.join(ROOT, "src", "shell.js")
s = open(p, encoding="utf-8").read()
old = "        { name: '巨型序号', md: '\\n::: num 01\\n:::\\n' },"
assert s.count(old) == 1
new = (
    "        { name: '巨型序号', md: '\\n::: num 01\\n:::\\n' },\n"
    "        { name: '章节头', md: '\\n::: chapter 01 | PART 01 | 章节标题\\n:::\\n' },"
)
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok src/shell.js（章节头入口）")
