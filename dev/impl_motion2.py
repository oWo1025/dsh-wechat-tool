# -*- coding: utf-8 -*-
"""0.24.0 第二段：动效 UI（上传/模式/插入/复制代码）+ 渲染接线 + 文案。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    assert s.count(old) == 1, f"{label}: {s.count(old)}"
    s = s.replace(old, new)
    print("ok", label)


# 1) 状态
sub(
    "      const [paletteOpen = pop === 'palette'",
    "      const [paletteOpen = pop === 'palette'",
    "noop",
) if False else None

sub(
    "      const [linkUrl, setLinkUrl] = useState('')",
    "      const [linkUrl, setLinkUrl] = useState('')\n"
    "      const [motions, setMotions] = useState(() => loadMotions())\n"
    "      const [motionMode, setMotionMode] = useState('auto+loop')\n"
    "      const motionInput = useRef(null)",
    "motion-state",
)

# 2) 渲染接线：主题上挂 motion 解析器
sub(
    "      const themeObj = useMemo(\n        () => buildTheme({ themeId: 'morandi', size, paletteId, template: look, customPalette }),\n        [size, paletteId, look, customPalette],\n      )",
    "      const themeObj = useMemo(() => {\n"
    "        const th = buildTheme({ themeId: 'morandi', size, paletteId, template: look, customPalette })\n"
    "        // ::: motion <id> 在这里解析成内联 SVG（含 <section> 包裹）\n"
    "        th.motion = (id) => {\n"
    "          const item = loadMotions().find((entry) => entry.id === id)\n"
    "          return item ? motionMarkup(item) : ''\n"
    "        }\n"
    "        return th\n"
    "      }, [size, paletteId, look, customPalette, motions])",
    "theme-motion",
)

# 3) 上传与操作
sub(
    "      const removeStyle = (id) => {",
    """      /** 导入动态 SVG：归一化后存起来（按当前模式处理动画） */
      const importMotion = (file) => {
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          const raw = String(reader.result || '')
          const svg = normalizeMotion(raw, motionMode)
          if (!/^<svg/i.test(svg)) {
            flash(t('motionBadFile'))
            return
          }
          const item = {
            id: 'm' + Date.now().toString(36),
            name: String(file.name || '动效').replace(/\\.svg$/i, '').slice(0, 24),
            mode: motionMode,
            svg,
            at: Date.now(),
          }
          const next = [item, ...motions].slice(0, MOTION_LIMIT)
          setMotions(next)
          if (!saveMotions(next)) flash(t('quotaFull'))
          else flash(t('motionAdded'))
        }
        reader.readAsText(file, 'utf-8')
      }

      const insertMotion = (item) => {
        insertSnippet({ md: `\\n::: motion ${item.id}\\n:::\\n` })
        setPop('')
      }

      /** 动效走独立通道：复制 <section> 包裹的代码，粘贴时不能用主复制按钮 */
      const copyMotionCode = async (item) => {
        const code = motionMarkup(item)
        try {
          await navigator.clipboard.writeText(code)
          flash(t('motionCopied'))
        } catch {
          flash(t('copyFailed'))
        }
      }

      const removeMotion = async (item) => {
        const proceed = await askConfirm({
          title: t('remove'),
          message: t('motionDeleteConfirm', item.name),
          primary: t('remove'),
          danger: true,
        })
        if (!proceed) return
        const next = motions.filter((entry) => entry.id !== item.id)
        setMotions(next)
        saveMotions(next)
      }

      const removeStyle = (id) => {""",
    "motion-handlers",
)

# 4) 顶部按钮
sub(
    "          h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('style') }, t('style')),",
    "          h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('motion') }, t('motion')),\n"
    "          h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('style') }, t('style')),",
    "motion-button",
)

# 5) 浮层
sub(
    "        styleOpen\n          ? h(",
    """        pop === 'motion'
          ? h(
              'div',
              { className: 'wt-motion-pop' },
              h(
                'div',
                { className: 'wt-palette-head' },
                h('span', { className: 'wt-palette-title' }, t('motionTitle')),
                h('div', { className: 'wt-spacer' }),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => motionInput.current?.click() }, t('motionUpload')),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h(
                'div',
                { className: 'wt-motion-row' },
                h('span', { className: 'wt-motion-label' }, t('motionMode')),
                h(Select, {
                  value: motionMode,
                  onChange: (value) => setMotionMode(value),
                  options: [
                    { value: 'static', label: t('motionStatic') },
                    { value: 'auto', label: t('motionAuto') },
                    { value: 'auto+loop', label: t('motionLoop') },
                  ],
                }),
              ),
              h('div', { className: 'wt-palette-hint' }, t('motionHint')),
              h('input', {
                ref: motionInput,
                type: 'file',
                accept: '.svg,image/svg+xml',
                className: 'wt-sr',
                onChange: (event) => importMotion(event.target.files?.[0]),
              }),
              motions.length
                ? motions.map((item) =>
                    h(
                      'div',
                      { className: 'wt-motion-item', key: item.id },
                      h('b', null, item.name),
                      h('span', { className: 'wt-motion-meta' }, `${item.mode} · ${(item.svg.length / 1024).toFixed(1)} KB`),
                      h('button', { type: 'button', className: 'wt-style-use', onClick: () => insertMotion(item) }, t('motionInsert')),
                      h('button', { type: 'button', className: 'wt-style-use', onClick: () => copyMotionCode(item) }, t('motionCopy')),
                      h('button', { type: 'button', className: 'wt-style-del', onClick: () => removeMotion(item) }, '×'),
                    ),
                  )
                : h('div', { className: 'wt-style-empty' }, t('motionEmpty')),
              h('div', { className: 'wt-motion-foot' }, t('motionF12')),
            )
          : null,

        styleOpen
          ? h(""",
    "motion-pop",
)

# 6) 文案
sub(
    "        style: '文风',",
    "        style: '文风',\n"
    "        motion: '动效',\n"
    "        motionTitle: '动态 SVG',\n"
    "        motionMode: '处理模式',\n"
    "        motionStatic: '静态（剥掉动画）',\n"
    "        motionAuto: '自动播放一遍',\n"
    "        motionLoop: '自动播放 + 循环（推荐）',\n"
    "        motionUpload: '导入 SVG',\n"
    "        motionInsert: '插入正文',\n"
    "        motionCopy: '复制动效代码',\n"
    "        motionEmpty: '还没有动效。导入一个带 SMIL 动画的 SVG 试试。',\n"
    "        motionHint: '微信支持 SVG 动画，但“复制到公众号”这条富文本通道一定会丢动画。动效请用“复制动效代码”，按下面的步骤贴到后台。',\n"
    "        motionF12: '投递步骤：公众号后台按 F12 → 右键正文占位处选 Edit as HTML → 整段选中替换成复制的代码 → 失焦保存 → F5 刷新后复查 animateTransform 还在 → 手机预览确认动画在动。',\n"
    "        motionCopied: '动效代码已复制，按 F12 步骤粘贴',\n"
    "        motionAdded: '已导入动效',\n"
    "        motionBadFile: '这不是有效的 SVG 文件',\n"
    "        motionDeleteConfirm: (name) => `删除动效「${name}」？`,",
    "dict-zh",
)
sub(
    "        style: 'Voice',",
    "        style: 'Voice',\n"
    "        motion: 'Motion',\n"
    "        motionTitle: 'Dynamic SVG',\n"
    "        motionMode: 'Mode',\n"
    "        motionStatic: 'Static (strip animation)',\n"
    "        motionAuto: 'Play once',\n"
    "        motionLoop: 'Play + loop (recommended)',\n"
    "        motionUpload: 'Import SVG',\n"
    "        motionInsert: 'Insert',\n"
    "        motionCopy: 'Copy code',\n"
    "        motionEmpty: 'No motion yet. Import an SVG with SMIL animation.',\n"
    "        motionHint: 'WeChat supports SVG animation, but the rich-text copy path always drops it. Use “Copy code” and paste via the steps below.',\n"
    "        motionF12: 'Delivery: open the WeChat editor, press F12, pick Edit as HTML on the placeholder, replace it with the copied code, blur, save, then reload and verify animateTransform survives.',\n"
    "        motionCopied: 'Motion code copied',\n"
    "        motionAdded: 'Motion imported',\n"
    "        motionBadFile: 'That is not a valid SVG file',\n"
    "        motionDeleteConfirm: (name) => `Delete motion “${name}”?`,",
    "dict-en",
)

# 7) 样式
sub(
    ".wt-drafts-pop{",
    ".wt-motion-pop{position:absolute;right:12px;top:48px;z-index:9;width:min(560px,calc(100% - 24px));\n"
    "background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;\n"
    "box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}\n"
    ".wt-motion-row{display:flex;align-items:center;gap:8px;margin:6px 0 8px}\n"
    ".wt-motion-label{font-size:12px;color:var(--wt-muted)}\n"
    ".wt-motion-item{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--wt-border);font-size:12.5px}\n"
    ".wt-motion-meta{flex:none;font-size:11px;color:var(--wt-caption)}\n"
    ".wt-motion-item b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".wt-motion-foot{margin-top:10px;padding-top:8px;border-top:1px solid var(--wt-border);font-size:11.5px;color:var(--wt-muted);line-height:1.7}\n"
    ".wt-drafts-pop{",
    "css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s))
