# -*- coding: utf-8 -*-
"""章节头：去掉裁切、重叠像素可配置（::: chapter 02 | PART 02 | 标题 | 26）。"""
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
        assert n == 1, f"{rel}: {old[:60]!r} 命中 {n}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# 1) 解析：第 4 段作为重叠像素
patch(
    "vendor/markdown.js",
    [
        (
            """          var chParts = decl.slice(7).split('|');
          blocks.push({
            line: _ln,
            type: 'chapter',
            value: (chParts[0] || '01').trim(),
            label: (chParts[1] || '').trim(),
            title: (chParts[2] || '').trim()
          });""",
            """          var chParts = decl.slice(7).split('|');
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
          });""",
        ),
    ],
)

# 2) 渲染：不再裁切数字；标题用可配置的负上边距压上去
patch(
    "vendor/render.js",
    [
        (
            """        var chWrap = 'margin:56px 0 30px;';
        var chLine = 'margin:0 0 0 -3px;line-height:0.82;height:70px;white-space:nowrap;overflow:hidden;';""",
            """        // 不再用固定高度裁切：之前 70px + overflow:hidden 会把数字底部切掉，
        // 又能看到一截空白。现在数字完整显示，靠标题的负上边距压上去。
        var chOverlap = typeof b.overlap === 'number' ? b.overlap : 20;
        var chWrap = 'margin:48px 0 26px;';
        var chLine = 'margin:0;line-height:0.86;white-space:nowrap;overflow:visible;';""",
        ),
        (
            """        var chTitleWrap = 'margin:-20px 0 0 10px;';""",
            """        var chTitleWrap = 'margin:' + (-chOverlap) + 'px 0 0 10px;';""",
        ),
    ],
)

print("章节头已改为「不裁切 + 可配置重叠」")
