# -*- coding: utf-8 -*-
"""B-01 客户端补丁（重跑，补齐 label 参数）。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: {n}"
    s = s.replace(old, new)
    print("ok", label)


sub(
    """              onChange: (event) => {
                commit(event.target.value)
                setOnboarded(true)
              },""",
    """              onPaste: handlePasteImage,
              onChange: (event) => {
                commit(event.target.value)
                setOnboarded(true)
              },""",
    "textarea-paste",
)

sub(
    "      const removeStyle = (id) => {",
    """      /** 粘贴图片：上传到宿主 images/，正文里插入本地地址（预览可见，发布前需上传素材库） */
      const handlePasteImage = (event) => {
        const items = event.clipboardData && event.clipboardData.items
        if (!items) return
        for (const item of items) {
          if (!item.type || item.type.indexOf('image/') !== 0) continue
          const blob = item.getAsFile()
          if (!blob) continue
          event.preventDefault()
          if (blob.size > 3 * 1024 * 1024) {
            flash(t('imageTooLarge'))
            return
          }
          const reader = new FileReader()
          reader.onload = async () => {
            try {
              const res = await fetch(`${ROUTE}/image`, {
                method: 'POST',
                headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
                body: JSON.stringify({ dataUrl: String(reader.result || '') }),
              })
              if (!res.ok) {
                flash(t('imageFailed'))
                return
              }
              const payload = await res.json()
              const url = payload && payload.value && payload.value.url
              if (!url) {
                flash(t('imageFailed'))
                return
              }
              insertSnippet({ md: `![](${url})` })
              flash(t('imageStored'))
            } catch {
              flash(t('imageFailed'))
            }
          }
          reader.readAsDataURL(blob)
          return
        }
      }

      const removeStyle = (id) => {""",
    "paste-handler",
)

sub(
    "        quotaFull: '存储已满，改动未保存',",
    "        quotaFull: '存储已满，改动未保存',\n"
    "        imageStored: '图片已存入本机（预览可见）；复制到公众号前仍需上传素材库',\n"
    "        imageTooLarge: '图片超过 3 MB，未存入',\n"
    "        imageFailed: '图片存入失败',",
    "dict-zh",
)

sub(
    "        quotaFull: 'Storage full — changes not saved',",
    "        quotaFull: 'Storage full — changes not saved',\n"
    "        imageStored: 'Image saved locally (preview only); upload it to the WeChat media library before publishing',\n"
    "        imageTooLarge: 'Image is larger than 3 MB',\n"
    "        imageFailed: 'Failed to store the image',",
    "dict-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
