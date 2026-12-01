# -*- coding: utf-8 -*-
"""0.19.0：README 与主视觉改名，并补搜索关联文案。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

# ---------------------------------------------------------------- README
p = os.path.join(ROOT, "README.md")
s = open(p, encoding="utf-8").read()

s = s.replace("# 公众号排版 · dsh-wechat-typeset", "# 公众号助手 · dsh-wechat-tool")
s = s.replace(
    "> 侧边栏里的排版工作台：Markdown 进去，**全内联样式的富文本**出来，`Ctrl+V` 贴进公众号编辑器。\n"
    "> 图文样式、模板、装饰一次排好，不用在后台一点点改。",
    "> 侧边栏里的公众号工作台：Markdown 进去，**全内联样式的富文本**出来，`Ctrl+V` 贴进微信公众号编辑器。\n"
    "> 整篇模板、元素库、自定义装饰、多文稿与排期、文风指纹一次备齐，不用在后台一点点改。\n"
    ">\n"
    "> 如果你在找：**公众号排版工具**、**Markdown 转公众号**、**公众号一键排版**、**去 AI 味**、\n"
    "> **文风分析 / 模仿自己语气**——这个插件覆盖的就是这几件事。",
)
s = s.replace("dsh plugin --profile desktop add dsh-wechat-typeset", "dsh plugin --profile desktop add dsh-wechat-tool")
s = s.replace(
    "> 仓库名是 `dsh-wechat-tool`，插件包名是 `dsh-wechat-typeset`——安装时用**包名**。",
    "> 包名与仓库名一致：`dsh-wechat-tool`。",
)
s = s.replace("在 DSH 的「插件」→「添加插件」里输入 `dsh-wechat-typeset`，装完从侧边栏打开「公众号排版」。",
              "在 DSH 的「插件」→「添加插件」里输入 `dsh-wechat-tool`，装完从侧边栏打开「公众号助手」。")
s = s.replace("1. 侧边栏点「**公众号排版**」，打开整页工作台", "1. 侧边栏点「**公众号助手**」，打开整页工作台")
s = s.replace("这条回答会直接送进排版工作台并自动切过去", "这条回答会直接送进公众号工作台并自动切过去")
s = s.replace("| 数据 | 位置 |", "| 数据 | 位置（目录沿用旧名，升级后草稿不丢） |")

# 顶部徽章里的版本号
s = s.replace("version-0.18.0-111", "version-0.19.0-111")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("README 已更新")

# ---------------------------------------------------------------- 主视觉
p = os.path.join(ROOT, "docs", "hero.svg")
s = open(p, encoding="utf-8").read()
s = s.replace("公众号排版</text>", "公众号助手</text>")
s = s.replace("dsh-wechat-typeset</text>", "dsh-wechat-tool</text>")
s = s.replace('aria-label="公众号排版：侧边栏工作台"', 'aria-label="公众号助手：侧边栏工作台"')
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("hero.svg 已更新")

# ---------------------------------------------------------------- CHANGELOG
p = os.path.join(ROOT, "CHANGELOG.md")
s = open(p, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = "\n".join(
    [
        "## 0.19.0 — 改名：dsh-wechat-tool / 公众号助手",
        "",
        "⚠️ **这是破坏性变更，需要重装插件**：包名和插件 id 都变了，宿主不会自动迁移。",
        "",
        "```bash",
        "dsh plugin --profile desktop remove dsh-wechat-typeset",
        "dsh plugin --profile desktop add link:E:/dsh/wechat-typeset   # 或从市场安装新名",
        "```",
        "",
        "- 包名 / 插件 id / 路由：`dsh-wechat-typeset` → `dsh-wechat-tool`",
        "- 侧边栏标签：「公众号排版」→「**公众号助手**」（英文 WeChat Assistant）",
        "- 面板标题、导出 HTML 的 `<title>`、「导入到公众号助手」按钮同步改名",
        "- **数据不丢**：宿主数据目录仍是 `$DSH_HOME/wechat-typeset`，localStorage 的键也没换",
        "  （`dsh-wechat-typeset.drafts.v1` 等），所以文稿、配色、文风档案原样保留",
        "- 搜索优化：`package.json` 的 description/keywords、`locale/*.json` 的市场文案、",
        "  README 首段都补了「公众号排版 / Markdown 转公众号 / 去 AI 味 / 文风分析」等检索词",
        "",
        "",
    ]
)
s = head + entry + s[len(head):]
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("CHANGELOG 已更新")
