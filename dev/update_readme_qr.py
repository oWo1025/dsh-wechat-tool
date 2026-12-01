# -*- coding: utf-8 -*-
"""把 README 的交流章节换成带真实二维码 + 自动更新方案。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\README.md"
s = open(P, encoding="utf-8").read()

start = s.index("## 交流与反馈")
end = s.index("## 许可")

NEW = """## 交流与反馈

用得顺手或不顺手，都欢迎直接提 [Issue](https://github.com/oWo1025/dsh-wechat-tool/issues)。

### 微信交流群

<img src="docs/wechat-qr.png" alt="群聊：一起 AI，一路成长 2" width="240">

群聊「一起 AI，一路成长 2」。**群二维码 7 天过期**，所以仓库里加了一个每周检查的
GitHub Action（[`qr-reminder.yml`](.github/workflows/qr-reminder.yml)）：超过 6 天没换图就自动开 issue 提醒。

过期了怎么办：

| 方式 | 做法 |
|---|---|
| 最快 | 加我微信 `oWo1025`，备注「排版」，我拉你进群 |
| 自助 | 看 [Issue 列表](https://github.com/oWo1025/dsh-wechat-tool/issues?q=label%3Aqr) 里最近一次换码，或直接开 issue 找我要新码 |

<details>
<summary><strong>让二维码不再过期：三种方案（推荐第二种）</strong></summary>

微信群二维码固定 7 天失效，这是微信的限制，绕不过。常见的三种处理：

**方案 A：活码（推荐）**

用草料二维码、二维彩虹之类的「活码」服务：你拿到的是一个**永不变的图片地址**，
后台随时把目标换成新的群二维码，仓库和 README 一行都不用改。

- 优点：一次配置，长期有效；README 那张图永远是通的
- 代价：依赖第三方服务（免费额度够个人用）

**方案 B：公众号二维码 + 关键词回复**

README 放**公众号**二维码（公众号二维码不过期），关注后回复关键词拿最新群码。

- 优点：公众号二维码永久有效，群码过期只改自动回复
- 代价：得先有公众号（这个插件本身也是写给公众号创作者的，正好）

**方案 C：个人微信二维码**

README 放个人微信二维码（不过期），想进群的加好友后拉群。

- 优点：零成本、不过期
- 代价：加好友有上限，需要人工拉群

> 现在用的是「直接放群码 + Action 提醒换图」，属于半自动。
> 想彻底免维护，把 `docs/wechat-qr.png` 换成**活码图片**即可，其它都不用动。

</details>

"""

s = s[:start] + NEW + s[end:]
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("README 交流章节已更新")
