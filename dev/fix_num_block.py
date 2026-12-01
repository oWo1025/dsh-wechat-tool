# -*- coding: utf-8 -*-
"""把 num 的渲染分支从「行内 switch」挪到「块级 switch」。"""
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-tool\vendor\render.js"
s = open(P, encoding="utf-8").read()

# 1) 摘掉行内分支里的 num 段
start = s.index("        // 巨型序号：92px 斜体 + 负字距，右侧可挂一行小标签")
end = s.index("        // 标签·值对：左淡右实，拼成一个整块")
num_branch = s[start:end]
s = s[:start] + s[end:]
print("已从行内 switch 移除 num 分支，长度", len(num_branch))

# 2) 插到块级 switch 的 case 'p' 之后
anchor = """      case 'p':
        curFs = fsOf(th.p);
        return '<p style="' + pStyle + (boxColor || '') + '">' + renderInline(b.inline, th) + '</p>';
"""
assert s.count(anchor) == 1
block_branch = """      // 巨型序号：92px 斜体 + 负字距，右侧可挂一行小标签（仿爆款排版）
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
      }

"""
s = s.replace(anchor, anchor + block_branch)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok 已插入块级 num 分支")
