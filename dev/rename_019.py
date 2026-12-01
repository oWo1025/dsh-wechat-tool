# -*- coding: utf-8 -*-
"""0.19.0：项目改名为 dsh-wechat-tool，侧边栏改为「公众号助手」，并做搜索关联优化。"""
import io
import json
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"
OLD = "dsh-wechat-typeset"
NEW = "dsh-wechat-tool"

# ---------------------------------------------------------------- 1. package.json
pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["name"] = NEW
pkg["version"] = "0.19.0"
pkg["description"] = (
    "公众号助手：侧边栏工作台，把 Markdown 变成全内联样式的富文本，一键复制进微信公众号编辑器。"
    "支持整篇模板、元素库、自定义 SVG 装饰、多文稿与排期、文风指纹与去 AI 味检查。"
    "WeChat official-account assistant for DSH: Markdown to inline-styled rich text, "
    "templates, decorations, drafts and scheduling, voice fingerprint."
)
pkg["keywords"] = [
    "dsh",
    "dsh-plugin",
    "deepseek-harness",
    "deepseek",
    "wechat",
    "wechat-official-account",
    "wechat-article",
    "typesetting",
    "markdown",
    "rich-text",
    "newsletter",
    "公众号",
    "公众号排版",
    "公众号助手",
    "微信公众号",
    "富文本",
    "排版",
    "去AI味",
    "文风指纹",
]
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("package.json:", pkg["name"], pkg["version"])

# ---------------------------------------------------------------- 2. index.js
p = os.path.join(ROOT, "index.js")
s = open(p, encoding="utf-8").read()
s = s.replace(f"export const name = '{OLD}'", f"export const name = '{NEW}'")
s = s.replace(f"const ROUTE_PATH = '/{OLD}'", f"const ROUTE_PATH = '/{NEW}'")
s = s.replace("const VERSION = '0.18.4'", "const VERSION = '0.19.0'")
# 数据目录保持旧名，避免升级后草稿丢失
s = s.replace(
    "const STATE_DIR = path.join(",
    "// 数据目录沿用旧名 wechat-typeset：改名升级后老用户的草稿还在。\nconst STATE_DIR = path.join(",
) if "const STATE_DIR = path.join(" in s else s
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("index.js: name/route/version 已更新")

# ---------------------------------------------------------------- 3. cordis.patch.yml
p = os.path.join(ROOT, "cordis.patch.yml")
s = open(p, encoding="utf-8").read()
s = s.replace("# 公众号排版的配置层。", "# 公众号助手的配置层。")
s = s.replace("在侧边栏注册一行「公众号排版」", "在侧边栏注册一行「公众号助手」")
s = s.replace("    - id: wechat-typeset", "    - id: wechat-tool")
s = s.replace(f"      name: '{OLD}'", f"      name: '{NEW}'")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("cordis.patch.yml 已更新")

# ---------------------------------------------------------------- 4. src/shell.js
p = os.path.join(ROOT, "src", "shell.js")
s = open(p, encoding="utf-8").read()

s = s.replace(f"id: '{OLD}'", f"id: '{NEW}'")
s = s.replace(f"const ROUTE = '/{OLD}'", f"const ROUTE = '/{NEW}'")

# 侧边栏标签改成中英双语、名字换成「公众号助手」
s = re.sub(
    r"label: \(\) => '公众号排版'",
    "label: () => (currentLang() === 'zh' ? '公众号助手' : 'WeChat Assistant')",
    s,
)
# 文案：面板名、导出标题、导入按钮
s = s.replace("nav: '公众号排版',", "nav: '公众号助手',")
s = s.replace("title: '公众号排版',", "title: '公众号助手',")
s = s.replace("<title>公众号排版</title>", "<title>公众号助手</title>")
s = s.replace("「导入到公众号排版」", "「导入到公众号助手」")
s = s.replace("'导入到公众号排版'", "'导入到公众号助手'")
s = s.replace("'Import into WeChat typesetting'", "'Import into WeChat Assistant'")
s = s.replace(" * 公众号排版 —— 浏览器半区。", " * 公众号助手 —— 浏览器半区。")
s = s.replace(" *   - 在左侧栏注册一行「公众号排版」（槽位 sidebar.panellist）", " *   - 在左侧栏注册一行「公众号助手」（槽位 sidebar.panellist）")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js: id/route/标签/文案 已更新；剩余旧名", s.count(OLD))

# ---------------------------------------------------------------- 5. locale
for lang, title, desc in [
    (
        "zh",
        "公众号助手",
        "侧边栏里的公众号工作台：Markdown 进来，全内联样式的富文本出去，Ctrl+V 贴进微信公众号编辑器。"
        "整篇模板、元素库、自定义 SVG 装饰、多文稿与排期日历、文风指纹、去 AI 味检查、兼容性与体积体检。",
    ),
    (
        "en",
        "WeChat Assistant",
        "A WeChat official-account workbench in the sidebar: Markdown in, fully inline-styled rich text out, "
        "paste straight into the WeChat editor. Templates, element library, custom SVG decorations, "
        "multi-draft scheduling, voice fingerprint and AI-tone checks.",
    ),
]:
    path = os.path.join(ROOT, "locale", f"{lang}.json")
    data = json.load(open(path, encoding="utf-8"))
    data["meta"] = {"title": title, "description": desc}
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
print("locale 已更新")

# ---------------------------------------------------------------- 6. dev 脚本
for rel in ["dev/build.py", "dev/smoke.cjs"]:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        continue
    s = open(p, encoding="utf-8").read()
    s = s.replace(OLD, NEW)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print(f"{rel} 已更新")
