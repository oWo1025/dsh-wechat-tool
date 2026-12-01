# -*- coding: utf-8 -*-
"""把 src/shell.js 与 vendor/*.js 组装成 client.js。

为什么要有这一步：DSH 的客户端半区是一个「被当脚本文本取走」的单文件，
不能用 import。所以把零依赖的渲染内核直接内联进去，并让它跑在
vendor 自己的作用域里（只往传入的沙箱对象写导出，不污染页面全局）。

用法：python dev/build.py
"""
import hashlib
import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHELL = os.path.join(ROOT, "src", "shell.js")
OUT = os.path.join(ROOT, "client.js")
MARKER = "      /* @@VENDOR@@ */"
STYLE_MARKER = "    /* @@STYLE@@ */"
# 顺序有依赖：themes 先定义，markdown → render → checker，decorations / templates 供 render 与 UI 使用。
VENDOR = ["themes.js", "markdown.js", "decorations.js", "render.js", "checker.js", "templates.js"]


def main():
    shell = open(SHELL, encoding="utf-8").read()
    if shell.count(MARKER) != 1:
        raise SystemExit(f"shell.js 里的 vendor 标记必须恰好一个，实际 {shell.count(MARKER)}")

    parts = []
    total = 0
    for name in VENDOR:
        path = os.path.join(ROOT, "vendor", name)
        if not os.path.exists(path):
            raise SystemExit(f"缺少 vendor/{name}")
        code = open(path, encoding="utf-8").read()
        total += len(code)
        # 前置分号：上一段以 `const x = {}` 结尾时，紧跟 `(function…` 会被解析成函数调用
        parts.append(f"      /* ---- vendor/{name} ---- */\n;\n{code}")

    style_src = open(os.path.join(ROOT, "src", "style.js"), encoding="utf-8").read()
    shell = shell.replace(STYLE_MARKER, style_src)
    client = shell.replace(MARKER, "\n".join(parts))

    assert "window.__ModuleLoader__.load(" in client
    assert "id: 'dsh-wechat-typeset'" in client
    assert not re.search(r"^\s*import\s+", client, re.M), "client.js 里不能有 import"

    open(OUT, "w", encoding="utf-8", newline="\n").write(client)

    digest = hashlib.sha256(client.encode()).hexdigest()[:12]
    print(f"vendor: {total:,} 字符（{', '.join(VENDOR)}）")
    print(f"client.js: {len(client):,} 字符 · sha256:{digest}")


if __name__ == "__main__":
    main()
