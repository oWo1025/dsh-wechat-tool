# -*- coding: utf-8 -*-
"""把 dev/_workbench.js 的新组件替换进 src/shell.js，并补字典与样式。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"
SHELL = os.path.join(ROOT, "src", "shell.js")
BODY = os.path.join(ROOT, "dev", "_workbench.js")

shell = open(SHELL, encoding="utf-8").read()
body = open(BODY, encoding="utf-8").read()

start_marker = "    function Workbench(props) {"
end_marker = "    // ---------------------------------------------------------------- 注册"
a = shell.index(start_marker)
b = shell.index(end_marker)
assert a < b
shell = shell[:a] + body.rstrip() + "\n\n" + shell[b:]

# 字典：补新增的键
ZH = """        templateDefault: '默认外观',
        undo: '撤销',
        undoHint: '撤销（Ctrl+Z）',
        redoHint: '重做（Ctrl+Shift+Z）',
        customDecos: '自定义装饰',
        uploadSvg: '上传 SVG',
        uploadSvgHint: '支持从网上下载的 SVG；会自动去掉 <script>、套好尺寸，{main} / {line} 会替换成主题色。',
        decoBlock: '块级（独占一行）',
        decoInline: '行内（跟随文字）',
        remove: '删除',
        pasteClipboard: '读剪贴板',
        pasteHint: '把复制到的对话内容直接读进来',
        exportHtml: '导出 HTML',
"""
EN = """        templateDefault: 'Default look',
        undo: 'Undo',
        undoHint: 'Undo (Ctrl+Z)',
        redoHint: 'Redo (Ctrl+Shift+Z)',
        customDecos: 'Custom decorations',
        uploadSvg: 'Upload SVG',
        uploadSvgHint: 'Any SVG downloaded from the web; <script> is stripped, size is fitted, {main} / {line} become theme colors.',
        decoBlock: 'Block (own line)',
        decoInline: 'Inline (follows text)',
        remove: 'Remove',
        pasteClipboard: 'Read clipboard',
        pasteHint: 'Bring copied conversation text straight in',
        exportHtml: 'Export HTML',
"""
anchor_zh = "        closeHint: '回到对话（Esc）',\n"
anchor_en = "        closeHint: 'Back to the conversation (Esc)',\n"
assert shell.count(anchor_zh) == 1 and shell.count(anchor_en) == 1
shell = shell.replace(anchor_zh, anchor_zh + ZH)
shell = shell.replace(anchor_en, anchor_en + EN)

# 样式：自定义装饰的小删除按钮
css_anchor = ".wt-menu button:hover{background:var(--dsw-alias-interactive-bg-hover,rgba(0,0,0,.04))}"
css_extra = (
    css_anchor
    + "\n.wt-custom-deco{display:inline-flex;align-items:center;gap:2px}\n"
    ".wt-deco-del{border:0;background:transparent;color:var(--wt-muted);cursor:pointer;font-size:12px;line-height:1;padding:2px 3px;border-radius:4px}\n"
    ".wt-deco-del:hover{color:var(--dsw-alias-state-error,#f04438)}"
)
assert shell.count(css_anchor) == 1
shell = shell.replace(css_anchor, css_extra)

open(SHELL, "w", encoding="utf-8", newline="\n").write(shell)
print("shell.js updated:", len(shell), "chars")
