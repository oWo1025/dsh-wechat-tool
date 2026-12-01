# -*- coding: utf-8 -*-
"""tooltip 对齐宿主：出现在图标下方、字号 12、延迟 200ms。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: expected 1 got {n}"
    s = s.replace(old, new)
    print("ok", label)


sub(
    """        timer.current = window.setTimeout(() => setPos({ x: rect.left + rect.width / 2, y: rect.top }), 120)""",
    """        // 宿主 Tooltip 默认 200ms；出现位置在控件下方
        timer.current = window.setTimeout(
          () => setPos({ x: rect.left + rect.width / 2, y: rect.bottom }),
          200,
        )""",
    "tip-delay-pos",
)

sub(
    """                  left: pos.x,
                  top: pos.y - 8,
                  transform: 'translate(-50%,-100%)',
                  background: 'rgba(28,32,38,.95)',
                  color: '#fff',
                  fontSize: 11.5,
                  lineHeight: 1.5,
                  padding: '4px 8px',
                  borderRadius: 6,""",
    """                  left: pos.x,
                  top: pos.y + 8,
                  transform: 'translate(-50%,0)',
                  background: 'rgba(28,32,38,.95)',
                  color: '#fff',
                  fontSize: 12,
                  lineHeight: 1.5,
                  padding: '5px 9px',
                  borderRadius: 7,""",
    "tip-style",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
