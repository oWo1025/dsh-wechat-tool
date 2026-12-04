# -*- coding: utf-8 -*-
"""1.2.2：修双色渐变只出一色（@ 前缀没去掉）；补一条 smoke 断言。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

# 1) render.js：去掉第二段颜色前面的 @
p = os.path.join(ROOT, "vendor", "render.js")
s = open(p, encoding="utf-8").read()
old = """            if (gSpec.indexOf('>') > -1) {
              var gParts = gSpec.split('>')
              gFrom = colorSpec(gParts[0].trim(), th) || th.colors.main
              gTo = colorSpec(gParts[1].trim(), th) || gFrom
            }"""
new = """            if (gSpec.indexOf('>') > -1) {
              var gParts = gSpec.split('>')
              // 解析器只剥掉了第一个 @，第二段可能还带着 @，这里统一去掉
              var gA = gParts[0].trim().replace(/^@/, '')
              var gB = gParts[1].trim().replace(/^@/, '')
              gFrom = colorSpec(gA, th) || th.colors.main
              gTo = colorSpec(gB, th) || gFrom
            }"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok render.js 双色渐变取色修正")

# 2) smoke 补断言
sp = os.path.join(ROOT, "dev", "smoke.cjs")
t = open(sp, encoding="utf-8").read()
if "双色渐变输出两种颜色" not in t:
    anchor = "console.log(`\\n${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)"
    assert anchor in t, "smoke 尾部锚点没找到"
    block = """{
  // 双色渐变：:grad[@1>@3:x]: 必须出现两种不同颜色
  const th2 = vendor.themes.get('sand')
  th2.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']
  const out2 = vendor.render.render(':grad[@1>@3:双色]:\\n', th2)
  const grads = String(out2).match(/rgba\\(\\d+,\\s*\\d+,\\s*\\d+/g) || []
  const distinct = new Set(grads.map((g) => g.replace(/\\s/g, ''))).size
  ok('双色渐变输出两种颜色', distinct >= 2, `不同颜色 ${distinct} 个`)
}

""" + anchor
    t = t.replace(anchor, block, 1)
    open(sp, "w", encoding="utf-8", newline="\n").write(t)
    print("ok smoke 补双色渐变断言")

# 3) 版本 + changelog
s2 = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.2.1'", "const VERSION = '1.2.2'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s2)

pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.2.2"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 1.2.2 — 双色渐变修正",
    "",
    "- 1.2.1 的 `:grad[@1>@3:文字]:` 实际只出了一色：解析器只剥掉第一个 `@`，",
    "  第二段带着 `@3` 传给取色函数，取不到就退回第一色。现在两段都先去掉 `@` 再取色。",
    "- smoke 增加断言「双色渐变输出两种颜色」，防止再退化。",
    "",
    "",
]
ch = os.path.join(ROOT, "CHANGELOG.md")
tt = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
tt = head + "\n".join(lines) + tt[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(tt)

print("--- 构建")
subprocess.run([os.environ["DSH_NODE_EXECUTABLE"], os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 测试")
r = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
print("   exit:", r.returncode)
for ln in (r.stdout or "").splitlines():
    if "FAIL" in ln:
        print("   ", ln.strip()[:140])
if r.returncode != 0:
    raise SystemExit("测试失败")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.2.2: 修双色渐变只出一色（第二段 @ 未去掉）；smoke 补断言"],
    cwd=ROOT,
    check=True,
)
subprocess.run(["git", "tag", "-f", "v1.2.2"], cwd=ROOT, check=True)
print("已提交并打 tag v1.2.2")
