# -*- coding: utf-8 -*-
"""给推广文插入配图标记，生成可复制的成品 HTML + 使用说明。"""
import io
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-tool"
PROMO = os.path.join(ROOT, "docs", "promo")
md_path = os.path.join(PROMO, "article.md")
md = open(md_path, encoding="utf-8").read()


def placeholder(idx, text):
    return "::: note\n**【配图 %d】** %s\n:::\n\n" % (idx, text)


subs = [
    ("## 这套逻辑，就是我们做「公众号助手」的起点", 1,
     "工作台全貌：左侧元素库 / 中间文稿 / 右侧 677px 预览。建议 1280×800，浅色主题，正文用本文件内容。"),
    ("## 一、整篇模板：挑一个，就有成品的样子", 2,
     "五套整篇模板的缩略图拼一张（2 行 3 列），每格截预览区顶部 400px。"),
    ("## 二、元素库：40 多个零件，点一下插进去", 3,
     "元素库展开态截图 + 一个插入效果特写（选中文字 → 点位包裹）。"),
    ("## 四、多文稿 + 排期日历：不只是一次性排版", 4,
     "排期日历的月视图截图，格子里放着 3–4 篇不同名字的文稿，其中一天有两篇。"),
    ("## 五、文风指纹：让它学你怎么说话", 5,
     "「档案」弹层的截图（Markdown 版文风档案），或统计表 + 生成按钮的组合图。"),
    ("## 三步上手", 6,
     "动图（GIF，≤5MB）：点侧边栏 → 粘贴 Markdown → 点复制 → 贴进公众号后台。"),
]

for anchor, idx, text in subs:
    assert md.count(anchor) == 1, anchor
    md = md.replace(anchor, placeholder(idx, text) + anchor)

open(md_path, "w", encoding="utf-8", newline="\n").write(md)
print("article.md 已插入 6 处配图标记")

# 重新渲染
subprocess.run([sys.executable.replace("python.exe", "python.exe")], capture_output=True)
node = os.environ.get("DSH_NODE_EXECUTABLE")
r = subprocess.run([node, os.path.join(PROMO, "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", r.stdout.strip()[:160])
body = open(os.path.join(PROMO, "body.html"), encoding="utf-8").read()

# 成品页：正文 + 复制按钮
page = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>公众号助手 · 推广文（可直接复制）</title>
<style>
  :root { --ink:#1f2328; --muted:#667085; --line:#e6e9ef; --accent:#4d6bfe; }
  * { box-sizing: border-box; }
  body { margin:0; background:#f4f5f7; color:var(--ink);
    font:15px/1.7 -apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif; }
  .bar { position:sticky; top:0; z-index:9; display:flex; align-items:center; gap:12px;
    padding:12px 18px; background:#fff; border-bottom:1px solid var(--line); }
  .bar b { font-size:14px; }
  .bar span { color:var(--muted); font-size:12.5px; }
  .bar .grow { flex:1; }
  button { height:32px; padding:0 14px; border-radius:8px; border:0; cursor:pointer;
    background:var(--accent); color:#fff; font:inherit; font-size:13px; font-weight:600; }
  button.ghost { background:transparent; color:var(--ink); border:1px solid var(--line); }
  .paper { max-width:720px; margin:24px auto 80px; background:#fff; padding:28px 24px 40px;
    border:1px solid var(--line); border-radius:14px; }
  .hint { max-width:720px; margin:14px auto 0; color:var(--muted); font-size:12.5px; line-height:1.8; }
  code { background:#f1f3f7; padding:1px 5px; border-radius:4px; font-size:12.5px; }
</style>
</head>
<body>
  <div class="bar">
    <b>公众号助手 · 推广文</b>
    <span>正文已内联样式，可直接复制</span>
    <div class="grow"></div>
    <button class="ghost" onclick="window.print()">打印 / 存 PDF</button>
    <button id="copy">复制到公众号</button>
  </div>
  <div class="hint">
    点「复制到公众号」→ 去公众号后台正文区 <code>Ctrl+V</code>。
    配图位置用灰底提示块标出，按提示换成本地图片后再复制（图片需先上传到素材库）。
  </div>
  <div class="paper" id="paper">
__BODY__
  </div>
  <script>
    document.getElementById('copy').addEventListener('click', async () => {
      const html = document.getElementById('paper').innerHTML
      const text = document.getElementById('paper').innerText
      try {
        await navigator.clipboard.write([new ClipboardItem({
          'text/html': new Blob([html], { type: 'text/html' }),
          'text/plain': new Blob([text], { type: 'text/plain' }),
        })])
        const btn = document.getElementById('copy')
        btn.textContent = '已复制 ✓'
        setTimeout(() => (btn.textContent = '复制到公众号'), 2000)
      } catch (error) {
        alert('复制失败，请手动全选正文后 Ctrl+C：' + error.message)
      }
    })
  </script>
</body>
</html>
""".replace("__BODY__", body)

out_path = os.path.join(PROMO, "promo.html")
open(out_path, "w", encoding="utf-8", newline="\n").write(page)
print("promo.html:", len(page), "字符")
