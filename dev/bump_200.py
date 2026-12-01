# -*- coding: utf-8 -*-
"""0.20.0 changelog + 提交 + 推送。"""
import io
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-typeset"

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = "\n".join(
    [
        "## 0.20.0 — 对抗性审查后的安全与数据修复",
        "",
        "五个独立审查员（生命周期 / 数据 / 安全 / 上架 / 交互）对项目做了一轮墨菲定律式攻击，本版修掉其中会真正伤人的部分。",
        "",
        "### 安全",
        "",
        "- **清洗器重写**：`sanitizeHtml` 从正则换成 DOM + 标签/属性白名单。旧正则可被 `<svg/onload=>`、",
        "  未闭合 `<iframe srcdoc>`、实体编码的 `javascript:` 绕过；而且会误删正文文本节点",
        "  （代码示例里的 `<img onerror>` 会被改成 `<img>`）。新实现同时修掉这两类问题。",
        "- **宿主收口**：`isTrusted` 只接受回环 Host（挡 DNS rebinding）；`/fetch` 禁跟随重定向、",
        "  body 读取加超时、3MB 硬上限（原来会先整包读进内存）。",
        "",
        "### 数据",
        "",
        "- **启动按 `updatedAt` 仲裁**：本地草稿比 state.json 新就用本地，不再让旧文件覆盖新内容；",
        "  state.json 损坏（读成空）时也不会再把当前文稿写成空。",
        "- **保存说真话**：`saveStateSoon` 返回真实结果，页脚三态（保存中 / 已保存 / 保存失败）；",
        "  `saveDrafts` 返回成功与否，`QuotaExceededError` 会显示「存储已满，改动未保存」。",
        "",
        "### 体验",
        "",
        "- 预览纸张**强制白底**：深色主题下原来是 1.6:1 对比度（几乎全黑）。",
        "- 窄窗口（≤1240px）给预览区确定高度，不再出现「预览撑爆、没有滚动条」。",
        "- `Esc` 优先级改为：确认弹窗 → 其它浮层 → 关闭面板（原来弹窗上按 Esc 会直接关掉整个工作台）。",
        "- 「更多」里的**清空文稿**独立成项并加二次确认（原来复用 `reset` 文案「恢复默认」，点了就清空）。",
        "- 正文超过 20 万字时暂停预览并提示（复制/导出仍可用），避免二次方解析把界面卡死；",
        "  `vendor/markdown.js` 与 `src/style.js` 的链接正则加界，文风分析限长 2 万字。",
        "",
        "",
    ]
)
t = head + entry + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.20.0: 安全与数据修复（DOM 白名单清洗、启动仲裁、保存三态、预览白底、Esc 优先级、正则有界、/fetch 收口）"],
    cwd=ROOT,
    check=True,
)
print("0.20.0 committed")
