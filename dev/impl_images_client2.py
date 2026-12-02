# -*- coding: utf-8 -*-
"""B-01 第二期（客户端）：复制前本机图片提醒 + 图片面板（列表/替换链接/打开目录/删除）。"""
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


# ---------------------------------------------------------------- 1. 复制前：本机图片提醒
sub(
    """        const ok = await copyRichText(rendered.html, markdown)""",
    """        // 正文里还有本机图片时先提醒：它们粘到公众号会失效
        const localImgs = Array.from(new Set(markdown.match(/\\/dsh-wechat-tool\\/img\\/[a-f0-9]{16,64}\\.(?:png|jpg|gif|webp)/g) || []))
        if (localImgs.length) {
          const proceed = await askConfirm({
            title: t('imgWarnTitle'),
            message: t('imgWarnBody', localImgs.length),
            primary: t('imgWarnGo'),
            secondary: t('copyAnyway'),
          })
          if (!proceed) {
            setPop('images')
            return
          }
        }
        const ok = await copyRichText(rendered.html, markdown)""",
    "copy-warning",
)

# ---------------------------------------------------------------- 2. 状态与数据加载
sub(
    "      const [motionMode, setMotionMode] = useState('auto+loop')",
    "      const [motionMode, setMotionMode] = useState('auto+loop')\n"
    "      const [imgList, setImgList] = useState([])\n"
    "      const [imgTotal, setImgTotal] = useState(0)\n"
    "      const [imgReplace, setImgReplace] = useState({})",
    "state",
)

sub(
    "      const removeStyle = (id) => {",
    """      /** 拉取宿主已存图片列表 */
      const loadImages = async () => {
        try {
          const res = await fetch(`${ROUTE}/images`, { headers: { 'x-wt-client': 'wechat-typeset' } })
          if (!res.ok) return
          const payload = await res.json()
          const value = (payload && payload.value) || {}
          setImgList(Array.isArray(value.items) ? value.items : [])
          setImgTotal(typeof value.total === 'number' ? value.total : 0)
        } catch {
          /* 拿不到就当空 */
        }
      }

      /** 打开图片目录（路径由宿主决定，前端不传路径） */
      const openImageDir = async () => {
        try {
          await fetch(`${ROUTE}/images/open`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: '{}',
          })
        } catch {
          flash(t('imgOpenFailed'))
        }
      }

      const deleteImage = async (item) => {
        const yes = await askConfirm({
          title: t('remove'),
          message: t('imgDeleteConfirm', item.name),
          primary: t('remove'),
          danger: true,
        })
        if (!yes) return
        try {
          await fetch(`${ROUTE}/images/delete`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: JSON.stringify({ name: item.name }),
          })
          loadImages()
        } catch {
          flash(t('imgDeleteFailed'))
        }
      }

      /** 把正文里的本机图片地址换成用户填的 mmbiz 链接 */
      const applyImgReplace = () => {
        let next = markdown
        let changed = 0
        Object.keys(imgReplace).forEach((local) => {
          const target = String(imgReplace[local] || '').trim()
          if (!target) return
          if (next.indexOf(local) === -1) return
          next = next.split(local).join(target)
          changed += 1
        })
        if (!changed) {
          flash(t('imgReplaceEmpty'))
          return
        }
        commit(next)
        setImgReplace({})
        flash(t('imgReplaced', changed))
      }

      const removeStyle = (id) => {""",
    "handlers",
)

# ---------------------------------------------------------------- 3. 工具栏按钮
sub(
    "{ type: 'button', className: 'wt-btn', onClick: () => fileInput.current?.click(), title: t('importHint') },",
    "{\n"
    "                  type: 'button',\n"
    "                  className: 'wt-btn',\n"
    "                  onClick: () => {\n"
    "                    const next = pop === 'images' ? '' : 'images'\n"
    "                    setPop(next)\n"
    "                    if (next) loadImages()\n"
    "                  },\n"
    "                  title: t('imgPanelTitle'),\n"
    "                },\n"
    "                t('imgPanel'),\n"
    "              ),\n"
    "              h(\n"
    "                'button',\n"
    "                { type: 'button', className: 'wt-btn', onClick: () => fileInput.current?.click(), title: t('importHint') },",
    "toolbar-button",
)

# ---------------------------------------------------------------- 4. 浮层
sub(
    "        styleOpen\n          ? h(",
    """        pop === 'images'
          ? h(
              'div',
              { className: 'wt-img-pop' },
              h(
                'div',
                { className: 'wt-palette-head' },
                h('span', { className: 'wt-palette-title' }, t('imgPanelTitle')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: openImageDir }, t('imgOpenDir')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => { loadImages(); } }, t('refresh')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h('div', { className: 'wt-palette-hint' }, t('imgPanelHint', imgList.length, vendor.checker.formatBytes(imgTotal))),
              (() => {
                const locals = Array.from(
                  new Set(markdown.match(/\\/dsh-wechat-tool\\/img\\/[a-f0-9]{16,64}\\.(?:png|jpg|gif|webp)/g) || []),
                )
                if (!locals.length) return h('div', { className: 'wt-style-empty' }, t('imgNoneInDoc'))
                return h(
                  'div',
                  null,
                  h('div', { className: 'wt-img-sec' }, t('imgReplaceTitle')),
                  locals.map((local) =>
                    h(
                      'div',
                      { className: 'wt-img-row', key: local },
                      h('span', { className: 'wt-img-thumb', style: { backgroundImage: `url(${local})` } }),
                      h('span', { className: 'wt-img-name' }, local.split('/').pop()),
                      h('input', {
                        className: 'wt-input wt-img-input',
                        placeholder: 'https://mmbiz.qpic.cn/…',
                        value: imgReplace[local] || '',
                        onChange: (event) => setImgReplace((prev) => ({ ...prev, [local]: event.target.value })),
                      }),
                    ),
                  ),
                  h('button', { type: 'button', className: 'wt-btn wt-btn-primary', onClick: applyImgReplace }, t('imgReplaceApply')),
                )
              })(),
              h('div', { className: 'wt-img-sec' }, t('imgStoredTitle')),
              imgList.length
                ? imgList.slice(0, 40).map((item) =>
                    h(
                      'div',
                      { className: 'wt-img-row', key: item.name },
                      h('span', { className: 'wt-img-thumb', style: { backgroundImage: `url(${item.url})` } }),
                      h('span', { className: 'wt-img-name' }, item.name),
                      h('span', { className: 'wt-img-meta' }, vendor.checker.formatBytes(item.bytes)),
                      h('button', { type: 'button', className: 'wt-style-use', onClick: () => insertSnippet({ md: `![](${item.url})` }) }, t('imgInsert')),
                      h('button', { type: 'button', className: 'wt-style-del', onClick: () => deleteImage(item) }, '×'),
                    ),
                  )
                : h('div', { className: 'wt-style-empty' }, t('imgEmpty')),
            )
          : null,

        styleOpen
          ? h(""",
    "popover",
)

# ---------------------------------------------------------------- 5. 样式
sub(
    ".wt-motion-body{",
    ".wt-img-pop{position:absolute;right:12px;top:48px;z-index:9;width:min(560px,calc(100% - 24px));\n"
    "max-height:70vh;overflow:auto;background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;\n"
    "box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}\n"
    ".wt-img-sec{margin:10px 0 6px;font-size:12px;font-weight:600;color:var(--wt-muted)}\n"
    ".wt-img-row{display:flex;align-items:center;gap:8px;padding:5px 0;border-top:1px solid var(--wt-border);font-size:12px}\n"
    ".wt-img-thumb{flex:none;width:34px;height:34px;border-radius:6px;background:#f2f4f7 center/cover no-repeat;\n"
    "border:1px solid var(--wt-border)}\n"
    ".wt-img-name{flex:none;max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--wt-caption)}\n"
    ".wt-img-meta{flex:none;color:var(--wt-muted);font-size:11px}\n"
    ".wt-img-input{flex:1;min-width:120px;height:26px;font-size:11.5px}\n"
    ".wt-motion-body{",
    "css",
)

# ---------------------------------------------------------------- 6. 文案
sub(
    "        imageFailed: '图片存入失败',",
    "        imageFailed: '图片存入失败',\n"
    "        imgPanel: '图片',\n"
    "        imgPanelTitle: '本机图片',\n"
    "        imgPanelHint: (n, size) => `已存 ${n} 张，占用 ${size}。这些图只在预览里可见，发布前要上传公众号素材库。`,\n"
    "        imgOpenDir: '打开文件夹',\n"
    "        imgNoneInDoc: '正文里还没有本机图片',\n"
    "        imgStoredTitle: '已存图片',\n"
    "        imgEmpty: '还没有存过图片。在编辑器里粘贴截图即可。',\n"
    "        imgInsert: '插入',\n"
    "        imgReplaceTitle: '把本机图片换成本地素材库链接（mmbiz.qpic.cn）',\n"
    "        imgReplaceApply: '全部替换',\n"
    "        imgReplaceEmpty: '还没有填写任何链接',\n"
    "        imgReplaced: (n) => `已替换 ${n} 处图片链接`,\n"
    "        imgWarnTitle: '正文里有本机图片',\n"
    "        imgWarnBody: (n) => `有 ${n} 张图片存在本机，复制到公众号后会失效。\\n建议先在素材库上传，再用「图片」面板替换链接。`,\n"
    "        imgWarnGo: '去处理图片',\n"
    "        copyAnyway: '仍然复制',\n"
    "        imgDeleteConfirm: (name) => `删除本机图片「${name}」？正文里引用它会变成裂图。`,\n"
    "        imgDeleteFailed: '删除失败',\n"
    "        imgOpenFailed: '打开文件夹失败',",
    "dict-zh",
)

sub(
    "        imageFailed: 'Failed to store the image',",
    "        imageFailed: 'Failed to store the image',\n"
    "        imgPanel: 'Images',\n"
    "        imgPanelTitle: 'Local images',\n"
    "        imgPanelHint: (n, size) => `${n} image(s) stored, ${size}. They only render in the preview — upload them to the WeChat media library before publishing.`,\n"
    "        imgOpenDir: 'Open folder',\n"
    "        imgNoneInDoc: 'No local images in the draft yet',\n"
    "        imgStoredTitle: 'Stored images',\n"
    "        imgEmpty: 'Nothing stored yet — paste a screenshot into the editor.',\n"
    "        imgInsert: 'Insert',\n"
    "        imgReplaceTitle: 'Replace local images with media-library URLs (mmbiz.qpic.cn)',\n"
    "        imgReplaceApply: 'Replace all',\n"
    "        imgReplaceEmpty: 'No URL filled in',\n"
    "        imgReplaced: (n) => `Replaced ${n} image link(s)`,\n"
    "        imgWarnTitle: 'The draft uses local images',\n"
    "        imgWarnBody: (n) => `${n} image(s) live on this machine and will break once pasted into WeChat.\\nUpload them to the media library, then use the Images panel to replace the links.`,\n"
    "        imgWarnGo: 'Fix images',\n"
    "        copyAnyway: 'Copy anyway',\n"
    "        imgDeleteConfirm: (name) => `Delete local image “${name}”? References to it will break.`,\n"
    "        imgDeleteFailed: 'Delete failed',\n"
    "        imgOpenFailed: 'Could not open the folder',",
    "dict-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
