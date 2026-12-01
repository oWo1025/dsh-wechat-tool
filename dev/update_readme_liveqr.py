# -*- coding: utf-8 -*-
"""README 补「活码原理与自建方案」，并加二维码元信息文件。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

# 落地页读取的元信息（换码时一起改）
meta = {"expires": "2026-12-08", "note": "本码有效期至 2026-12-08（微信限制 7 天）"}
with open(ROOT + r"\docs\wechat-qr.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
    f.write("\n")

P = ROOT + r"\README.md"
s = open(P, encoding="utf-8").read()

start = s.index("<details>\n<summary><strong>让二维码不再过期")
end = s.index("</details>", start) + len("</details>\n")

NEW = """<details>
<summary><strong>让二维码不再过期：活码的原理与自建方案</strong></summary>

微信群二维码 7 天失效，这是微信的硬限制。所谓「活码」，**不是让二维码不过期，而是让二维码里放的地址永远有效**：

```
群二维码（7 天就废）        →  活码（永不变）
https://weixin.qq.com/g/xx      https://你的域名/join
                                        ↓ 302 或落地页
                                https://weixin.qq.com/g/yy  ← 这里随便换
```

二维码只记录一次，之后**换的是它指向的内容**，所以海报、名片、文章里印出去的那张码永远能用。

### 方案 A：GitHub Pages 落地页（本仓库已实现，零成本）

```
https://owo1025.github.io/dsh-wechat-tool/join/
```

- 页面在 [`docs/join/index.html`](docs/join/index.html)，读取仓库里的 `docs/wechat-qr.png`（带时间戳绕缓存）
- **换群 = 覆盖这张 PNG + 改 `docs/wechat-qr.json` 里的有效期**，落地页 URL 永远不变
- 静态页没法做 302，但微信群场景**落地页反而更好**：微信里打开就能长按识别
- 启用方式：仓库 Settings → Pages → Source 选 **GitHub Actions**，之后每次推 `docs/` 自动发布

一次性成本：用任意工具（草料二维码、在线生成器）把上面那个 URL 生成一张二维码，存成
`docs/join-qr.png`，README 和其它地方都用这张——以后**再也不用重新生成二维码**。

### 方案 B：Cloudflare Worker 真 302（免费额度够用）

想要「扫码直接跳」，用 Worker + KV 十来行：

```js
export default {
  async fetch(request, env) {
    const target = (await env.KV.get('join')) || 'https://github.com/oWo1025/dsh-wechat-tool'
    return Response.redirect(target, 302)
  },
}
```

换目标：`wrangler kv:key put --binding=KV join "https://weixin.qq.com/g/新群id"`
需要：Cloudflare 账号 + 一个域名（免费 `*.workers.dev` 也行）。

### 方案 C：Netlify / Vercel 的 `_redirects`

一行搞定 302，改一行提交即生效：

```
/join  https://weixin.qq.com/g/xxxxx  302
```

### 选哪个

| 方案 | 成本 | 改目标的方式 | 适合 |
|---|---|---|---|
| **A. Pages 落地页** | 0 | 覆盖 PNG + 改 JSON | ✅ 微信群（本仓库现用） |
| B. Worker 302 | 0（需账号） | API 改 KV | 想扫码直达 |
| C. Netlify 重定向 | 0 | 改一行推一次 | 已有 Netlify 站点 |
| 草料等活码服务 | 0，有配额 | 网页后台 | 不想维护仓库 |

</details>
"""

s = s[:start] + NEW + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("README 活码章节已更新")
