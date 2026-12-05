# -*- coding: utf-8 -*-
"""标题装饰接入 UI：元素库 7 个配方 + 说明页章节 + README + smoke 断言 + 1.4.0 准备（不打 tag）。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
P = os.path.join(ROOT, "src", "shell.js")
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. 元素库新增一组
RECIPES = [
    ("经典竖线", "classic", "默认样式，最稳"),
    ("简洁下划线", "underline", "轻量，正文感"),
    ("淡底色块", "badge", "标签感，短标题"),
    ("白卡 + 渐变方块", "card-bar-tail", "白卡 / 左竖线 / 右侧渐变方块"),
    ("白卡 + 渐变圆点", "card-circle", "更轻、更现代"),
    ("白卡 + 胶囊色条", "card-pill", "品牌色块"),
    ("白卡 + 小花", "card-flower", "柔和、生活类"),
]
items = []
for name, rid, desc in RECIPES:
    md = ("\\n::: hdeco\\nh2: " + rid + "\\n:::\\n\\n## 章节标题\\n")
    items.append("        { name: '%s', md: '%s' }," % (name, md))
group = (
    "      {\n"
    "        group: '标题装饰',\n"
    "        items: [\n" + "\n".join(items) + "\n"
    "        ],\n"
    "      },\n"
)
anchor = "      {\n        group: '序号标记',"
assert s.count(anchor) == 1
s = s.replace(anchor, group + anchor, 1)
print("ok 元素库新增「标题装饰」7 项")

# ---------------------------------------------------------------- 2. 分组图标
old = "        structure: 'M4 5h7v6H4zM13 5h7v6h-7zM4 13h16v6H4z',"
new = old + "\n        heading: 'M4 7h16M4 12h11M4 17h16',"
assert s.count(old) == 1
s = s.replace(old, new)
print("ok 分组图标")

# ---------------------------------------------------------------- 3. 说明页新增章节
old = "      {\n        title: '章节头与巨型序号',"
new = """      {
        title: '标题装饰',
        items: [
          { n: '七个配方', s: '::: hdeco\\nh2: card-bar-tail\\n:::', d: 'classic 经典竖线 / underline 下划线 / badge 淡底色块 / card-bar-tail 白卡+渐变方块 / card-circle 白卡+圆点 / card-pill 白卡+胶囊 / card-flower 白卡+小花。写在文稿任意位置，整篇生效。' },
          { n: '只换某一级', s: 'h2: badge\\nh3: underline', d: '配置块里可以分别给 h2 / h3 / h4 设不同配方；没写的级别保持经典样式。' },
          { n: '单段覆盖', s: '## 这一节换个样式 :h[badge]:', d: ':h[配方id]: 只作用于当前这行标题，标记本身不显示。' },
          { n: '右侧装饰', s: 'tail: rect / circle / pill / css / deco', d: 'rect·circle·pill 是 CSS 渐变块，可调宽高、起止颜色、前后层级与偏移；css 有菱形/圆环/条纹/点阵/光晕/小花 6 个预设；deco 复用内置装饰。' },
          { n: '颜色令牌', s: '%MAIN%  %MAIN_SOFT%  %MARK_BG%  %LINE%  %CARD_BG%', d: '配方里写令牌，渲染时换成当前主题的写死色值——换主题时标题跟着变，不用改配方。' },
          { n: '自定义配方', s: '::: hdeco\\n{ "h2": "my", "recipes": { "my": { … } } }\\n:::', d: '配置块支持整段 JSON。字段与内置配方一致：layout / lead / surface / bar / tail / text。' },
        ],
      },
      {
        title: '章节头与巨型序号',"""
assert s.count(old) == 1
s = s.replace(old, new, 1)
print("ok 说明页新增「标题装饰」章节")

open(P, "w", encoding="utf-8", newline="\n").write(s)

# ---------------------------------------------------------------- 4. README
rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()
if "标题装饰" not in r:
    anchor = "\n## 三分钟上手"
    block = """\n## 标题装饰

七套标题配方，写在文稿里一行配置即可全篇生效：

```markdown
::: hdeco
h2: card-bar-tail
h3: underline
:::
```

| 配方 | 结构 |
|---|---|
| `classic` | 经典竖线（默认，零改动） |
| `underline` | 标题 + 下划线 |
| `badge` | 淡底色块 + 圆角 |
| `card-bar-tail` | 白卡 + 左竖线 + 右侧渐变方块 |
| `card-circle` | 白卡 + 左竖线 + 右侧渐变圆点 |
| `card-pill` | 白卡 + 左竖线 + 右侧胶囊色条 |
| `card-flower` | 白卡 + 左竖线 + 右侧小花 |

- 只换某一段：`## 这一节换个样式 :h[badge]:`（标记本身不显示）
- 右侧装饰可选 `rect` / `circle` / `pill` / `css`（菱形、圆环、条纹、点阵、光晕、纯 CSS 小花）/ `deco`（复用内置装饰）
- 颜色写令牌 `%MAIN%` `%MAIN_SOFT%` `%MARK_BG%` `%LINE%` `%CARD_BG%`，换主题自动跟着变
- 配置块也接受整段 JSON（`::: hdeco { … } :::`），可自定义配方

"""
    assert anchor in r
    r = r.replace(anchor, "\n" + block + anchor.lstrip("\n"), 1)
    open(rd, "w", encoding="utf-8", newline="\n").write(r)
    print("ok README 新增标题装饰章节")

# ---------------------------------------------------------------- 5. smoke 断言
sp = os.path.join(ROOT, "dev", "smoke.cjs")
t = open(sp, encoding="utf-8").read()
if "标题装饰：七个配方都在" not in t:
    anchor = "console.log(`\\n${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)"
    block = """{
  // 标题装饰：内置 7 个配方；无配置时保持经典样式；card-bar-tail 输出 flex 卡片
  const names = Object.keys(vendor.heading.recipes)
  ok('标题装饰：七个配方都在', names.length >= 7, names.join(','))
  const plain = vendor.render.render('## 普通标题\\n', theme, {})
  ok('标题装饰：无配置零回归', /<h2[^>]*>普通标题<\\/h2>/.test(plain), '')
  const card = vendor.render.render('::: hdeco\\nh2: card-bar-tail\\n:::\\n\\n## 白卡\\n', theme, {})
  ok('标题装饰：白卡配方出 flex', card.includes('display:flex'), '')
  ok('标题装饰：右侧渐变块', card.includes('linear-gradient(90deg'), '')
  const over = vendor.render.render('::: hdeco\\nh2: classic\\n:::\\n\\n## 标题 :h[badge]:\\n', theme, {})
  ok('标题装饰：单段覆盖生效', over.includes('background-color:'), '')
}

""" + anchor
    t = t.replace(anchor, block, 1)
    open(sp, "w", encoding="utf-8", newline="\n").write(t)
    print("ok smoke 补标题装饰断言")

# ---------------------------------------------------------------- 6. 版本 + CHANGELOG
s2 = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.3.0'", "const VERSION = '1.4.0'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s2)

pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.4.0"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 1.4.0 — 标题装饰：七套配方 + 单段覆盖",
    "",
    "从一个好看的标题样式出发，做成可组合的维度，而不是又一套模板。",
    "",
    "### 新增",
    "",
    "- **七套标题配方**：`classic`（默认）/ `underline` / `badge` / `card-bar-tail` /",
    "  `card-circle` / `card-pill` / `card-flower`。写在文稿里一行配置即可全篇生效：",
    "  `::: hdeco` + `h2: card-bar-tail` + `:::`，可以给 h2/h3/h4 各设一套。",
    "- **单段覆盖**：`## 这一节换个样式 :h[badge]:`，只作用于当前标题，标记本身不显示。",
    "- **右侧装饰**：`rect` / `circle` / `pill` 三个 CSS 渐变块（可调宽高、起止色、层级、偏移），",
    "  `css` 六个预设（菱形 / 圆环 / 条纹 / 点阵 / 光晕 / 纯 CSS 小花），",
    "  `deco` 复用内置装饰（如小花、星星）。",
    "- **颜色令牌**：`%MAIN%` `%MAIN_SOFT%` `%MARK_BG%` `%LINE%` `%CARD_BG%` 等，",
    "  渲染时换成写死色值，换主题自动跟着变。",
    "- **自定义配方**：配置块接受整段 JSON，字段与内置配方一致。",
    "- 元素库新增「标题装饰」分组（7 项），说明页新增「标题装饰」章节。",
    "",
    "### 兼容性",
    "",
    "- 没有 `::: hdeco` 配置时输出与之前完全一致（smoke 有零回归断言）。",
    "- 输出仍然只有 `section` / `hN` / `span` 与内联 style，不用 class、`<style>`、外链。",
    "",
    "",
]
ch = os.path.join(ROOT, "CHANGELOG.md")
t2 = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t2 = head + "\n".join(lines) + t2[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t2)

# ---------------------------------------------------------------- 7. 构建 + 测试
print("--- 构建")
subprocess.run([os.environ["DSH_NODE_EXECUTABLE"], os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 测试")
r = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
print("   exit:", r.returncode)
for ln in (r.stdout or "").splitlines():
    if "FAIL" in ln or "标题装饰" in ln:
        print("   ", ln.strip()[:120])
if r.returncode != 0:
    raise SystemExit("测试失败")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.4.0: 标题装饰（7 套配方 + 单段覆盖 + 右侧装饰 + 颜色令牌 + JSON 自定义配方）"],
    cwd=ROOT,
    check=True,
)
print("已提交（未打 tag，等确认后发布）")
