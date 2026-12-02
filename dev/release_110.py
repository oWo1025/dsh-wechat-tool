# -*- coding: utf-8 -*-
"""1.1.0：图片面板 + 复制前提醒；补 README 说明；打包发布（CI）。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
node = os.environ["DSH_NODE_EXECUTABLE"]

# ---------------------------------------------------------------- README 说明
rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()
if "## 图片：预览可见，发布前替换" not in r:
    block = """## 图片：预览可见，发布前替换

公众号正文里的图片必须是**它自己图床**的地址（`mmbiz.qpic.cn`），任何本机或外链图片粘过去都会失效。
所以本工具把图片分成两步：**写稿时能看到**，**发布前换链接**。

### 贴图（写稿时）

```
在左侧编辑器里 Ctrl+V 粘贴截图
  → 宿主存到 %DSH_HOME%\\wechat-typeset\\images\\
  → 正文插入 ![](/dsh-wechat-tool/img/<hash>.png)
  → 预览里直接显示
```

- 按内容去重：同一张图反复粘贴只存一份
- 单张上限 3 MB，超出会提示
- 只接受 PNG / JPEG / GIF / WEBP（校验文件头）

### 换链接（发布前）

点工具栏「**图片**」打开图片面板：

| 区域 | 作用 |
|---|---|
| 顶部统计 | 已存几张、占用多少空间 |
| **打开文件夹** | 在资源管理器里定位图片目录，方便拖进公众号素材库 |
| **把本机图片换成 mmbiz 链接** | 列出正文里用到的本机图片，每张填一个素材库地址，点「全部替换」一次性换完 |
| **已存图片** | 缩略图 + 文件名 + 大小；可「插入」到正文、或删除清理磁盘 |

如果正文里还有本机图片就点「复制到公众号」，会先弹窗提醒，并直接把你带到图片面板。

> 插件**不会**自动上传图片到微信——那需要你的 AppSecret，属于敏感凭据。替换器只是把手动流程变快。

"""
    anchor = "\n## 三分钟上手"
    assert anchor in r, "README 找不到锚点"
    r = r.replace(anchor, "\n" + block + anchor.lstrip("\n"), 1)
    open(rd, "w", encoding="utf-8", newline="\n").write(r)
    print("README 已加图片章节")

# ---------------------------------------------------------------- 版本
s = open(os.path.join(ROOT, "index.js"), encoding="utf-8").read().replace("const VERSION = '1.0.1'", "const VERSION = '1.1.0'", 1)
open(os.path.join(ROOT, "index.js"), "w", encoding="utf-8", newline="\n").write(s)

pkg_path = os.path.join(ROOT, "package.json")
pkg = json.load(open(pkg_path, encoding="utf-8"))
pkg["version"] = "1.1.0"
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(pkg, f, ensure_ascii=False, indent=2)
    f.write("\n")

# ---------------------------------------------------------------- CHANGELOG
lines = [
    "## 1.1.0 — 图片面板：预览可见，发布前一键换链接",
    "",
    "承接 1.0.x 的本机图片托管，这一版把「粘贴 → 预览 → 上线」的闭环补完。",
    "",
    "- **复制前拦截**：正文里还有本机图片时，点「复制到公众号」会先弹窗提醒，",
    "  可以「去处理图片」或「仍然复制」。以前是复制完才发现粘过去是裂图。",
    "- **图片面板**（工具栏「图片」）：",
    "  - 顶部显示已存张数与占用空间；",
    "  - 「打开文件夹」直接在资源管理器定位 `%DSH_HOME%\\wechat-typeset\\images`；",
    "  - 「把本机图片换成本地素材库链接」：列出正文用到的每张本机图，填 mmbiz 地址后一键全部替换；",
    "  - 「已存图片」列表：缩略图 + 大小，可插入正文或删除清理。",
    "- 宿主新增三个接口：`/images`（列表）、`/images/delete`（删除）、`/images/open`（打开目录，",
    "  路径由宿主决定，不接受前端传入，避免被当成任意文件打开器）。",
    "- README 增加「图片：预览可见，发布前替换」章节，写明两步工作流与工具边界。",
    "",
    "",
]
ch_path = os.path.join(ROOT, "CHANGELOG.md")
t = open(ch_path, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch_path, "w", encoding="utf-8", newline="\n").write(t)

# ---------------------------------------------------------------- 构建 + 测试
print("--- 构建")
subprocess.run([node, os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
print("--- 测试")
r = subprocess.run(["npm.cmd", "test", "--cache", r"E:\dsh\_probe\npmcache"], cwd=ROOT, capture_output=True, text=True)
tail = [ln for ln in (r.stdout or "").splitlines() if "ALL PASS" in ln or "FAIL" in ln]
print("   ", tail)
if r.returncode != 0:
    print((r.stdout or "")[-900:], (r.stderr or "")[-400:])
    raise SystemExit("测试失败")

# ---------------------------------------------------------------- 提交 + tag
subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "1.1.0: 图片面板（列表/替换链接/打开目录/删除）+ 复制前提醒；README 补图片工作流说明"],
    cwd=ROOT,
    check=True,
)
subprocess.run(["git", "tag", "-f", "v1.1.0"], cwd=ROOT, check=True)
print("已提交并打 tag v1.1.0")
