# -*- coding: utf-8 -*-
"""1.7.1：版本号注入与显示；说明页同步 1.6/1.7 的新功能。"""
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


# ---------------------------------------------------------------- 1. 版本号：使用说明底部
sub(
    """                h(
                  'a',
                  { href: COMMUNITY_URL, target: '_blank', rel: 'noopener noreferrer', className: 'wt-help-link' },
                  t('communityLink'),
                ),""",
    """                h(
                  'a',
                  { href: COMMUNITY_URL, target: '_blank', rel: 'noopener noreferrer', className: 'wt-help-link' },
                  t('communityLink'),
                ),
                h('div', { className: 'wt-help-ver' }, 'v' + CLIENT_BUILD),""",
    "help-version",
)

# ---------------------------------------------------------------- 2. 版本号：功能说明页顶部
sub(
    "          h('span', { className: 'wt-guide-sub' }, currentLang() === 'zh' ? '所有语法都能直接复制去用' : 'Copy any syntax into the editor'),",
    "          h(\n"
    "            'span',\n"
    "            { className: 'wt-guide-sub' },\n"
    "            (currentLang() === 'zh' ? '所有语法都能直接复制去用' : 'Copy any syntax directly') + ' · v' + CLIENT_BUILD,\n"
    "          ),",
    "guide-version",
)

# ---------------------------------------------------------------- 3. 样式
sub(
    ".wt-help-link{",
    ".wt-help-ver{margin-top:6px;font-size:11px;color:var(--wt-caption);letter-spacing:.3px}\n.wt-help-link{",
    "css-version",
)

# ---------------------------------------------------------------- 4. 说明页：同步 1.6/1.7 的新能力
sub(
    "          { n: '只换某一级', s: 'h2: badge\\nh3: underline',",
    "          { n: '按级别应用', s: '作用级别里点 h2 / h3 / h4', d: '可多选。预览按选中的级别渲染——只选 h3 就画 h3，所见即所得；应用后若文稿里没有该级别标题，会提示原因。' },\n"
    "          { n: '只改一个标题', s: '面板底部 → 选标题 → 只应用到这个标题', d: '为该标题单独生成配方并追加 :h[id]: 覆盖，其余标题不动。5 个小标题可以各用一套样式。' },\n"
    "          { n: '和「只改这一行」的区别', s: '只改这一行 / 只应用到这个标题', d: '「只改这一行」插在光标处，只用基础配方、不带宽度等调整；「只应用到这个标题」会带上你调好的全部参数。' },\n"
    "          { n: '只换某一级', s: 'h2: badge\\nh3: underline',",
    "guide-levels",
)

sub(
    "          { n: '分享样式', s: '面板 → 导入 / 导出配方',",
    "          { n: '缩略图', s: '面板 → 样式配方', d: '每个配方卡里是结构示意图（竖线 + 标题线 + 右侧装饰），换主题色会跟着变。' },\n"
    "          { n: '分享样式', s: '面板 → 导入 / 导出配方',",
    "guide-thumb",
)

# ---------------------------------------------------------------- 5. 版本注入（构建时）
B = os.path.join(ROOT, "dev", "build.mjs")
b = open(B, encoding="utf-8").read()
if "pkg.version" not in b:
    old = "// 3. 基本校验"
    new = """// 2.5 版本号：以 package.json 为准，避免手写常量和实际版本对不上
const pkgJson = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8'))
shell = shell.replace(/const CLIENT_BUILD = '[^']*'/, `const CLIENT_BUILD = '${pkgJson.version}'`)

// 3. 基本校验"""
    assert b.count(old) == 1
    b = b.replace(old, new)
    open(B, "w", encoding="utf-8", newline="\n").write(b)
    print("ok build.mjs 注入版本号")

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))

# ---------------------------------------------------------------- 6. 版本 + CHANGELOG
pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.7.1"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

s2 = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.7.0'", "const VERSION = '1.7.1'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s2)

lines = [
    "## 1.7.1 — 版本号可见；说明页同步新功能",
    "",
    "- **版本号显示**：「使用说明」浮层底部与「完整功能说明」标题旁显示当前版本（`v1.7.1`）。",
    "  版本由 `dev/build.mjs` 从 `package.json` 注入，不再手写常量——之前那个 `0.3.0+build1` 早就过期了。",
    "- **说明页补齐 1.6/1.7 的能力**：按级别应用（含 h3/h4 预览）、只改一个标题、",
    "  与「只改这一行」的区别、配方缩略图是结构示意图。",
    "",
    "",
]
ch = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

# ---------------------------------------------------------------- 7. 构建 + 测试
print("--- 构建")
subprocess.run([os.environ["DSH_NODE_EXECUTABLE"], os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
client = open(os.path.join(ROOT, "client.js"), encoding="utf-8").read()
print("client 里的版本:", [ln.strip() for ln in client.splitlines() if "CLIENT_BUILD =" in ln][:1])
