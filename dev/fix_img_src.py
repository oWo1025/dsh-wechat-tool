# -*- coding: utf-8 -*-
"""1.0.1：允许本机图片路由的 src；把「不是微信图床」改成针对本机图片的准确提示。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, f"{rel}: {old[:50]!r} 命中 {n}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", rel)


# 1) 清洗器：允许同源相对路径（但不能是 //evil.com）
patch(
    "src/shell.js",
    [
        (
            "    const SAFE_URL = /^(https?:|mailto:|tel:|#)/i",
            "    // 允许 http(s)/mailto/tel/锚点，以及同源相对路径（本机图片路由）；\n"
            "    // 必须挡住 //evil.com 这种协议相对地址。\n"
            "    const SAFE_URL = /^(https?:|mailto:|tel:|#|\\/(?!\\/))/i",
        ),
    ],
)

# 2) 检查规则：本机图片单独提示，不再报「不是微信图床」
patch(
    "vendor/checker.js",
    [
        (
            """      check: function (m) {
        return !/^https?:\\/\\/mmbiz\\.qpic\\.cn/.test(m[1]) && !/^data:image\\/svg/.test(m[1]);
      },
      msg: '图片不是微信图床地址，粘贴后大概率丢失',
      fix: '先在公众号素材库上传，换成 mmbiz.qpic.cn 的链接'
    },""",
            """      check: function (m) {
        if (/^\\/dsh-wechat-tool\\/img\\//.test(m[1])) return false;   // 本机托管图片，下面单独提示
        return !/^https?:\\/\\/mmbiz\\.qpic\\.cn/.test(m[1]) && !/^data:image\\/svg/.test(m[1]);
      },
      msg: '图片不是微信图床地址，粘贴后大概率丢失',
      fix: '先在公众号素材库上传，换成 mmbiz.qpic.cn 的链接'
    },
    {
      id: 'imgLocal', level: 'warn', re: /<img[^>]+src=["'](\\/dsh-wechat-tool\\/img\\/[^"']+)["']/gi,
      msg: '本机图片：预览可见，但复制到公众号前要先上传素材库并换成 mmbiz 链接',
      fix: '在公众号后台「素材库」上传这张图，再把正文里的链接替换成 mmbiz.qpic.cn 地址'
    },""",
        ),
    ],
)

print("补丁完成")
