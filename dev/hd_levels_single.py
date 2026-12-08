# -*- coding: utf-8 -*-
"""1.7.0：标题面板支持 h3/h4 预览、按单个标题应用（不再全篇替换）。"""
import io
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
P = os.path.join(ROOT, "src", "shell.js")
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. 预览按所选级别画
sub(
    """      const hdConfig = buildHdeco()
      const hdPreviewHtml = (() => {
        try {
          const cfgJson = JSON.stringify(hdConfig)
          const src = '::: hdeco\\n' + cfgJson + '\\n:::\\n\\n## 这一节讲什么\\n'
          const out = vendor.render.render(src, themeObj, {})
          return out || ''
        } catch {
          return ''
        }
      })()""",
    """      const hdConfig = buildHdeco()
      // 预览要按当前选中的级别画：只选 h3 时还画 h2，就会「看起来没反应」
      const hdPreviewHtml = (() => {
        try {
          const cfgJson = JSON.stringify(hdConfig)
          const levels = hdLevels.length ? hdLevels : ['h2']
          const sample = levels.map((lv) => '#'.repeat(Number(lv.slice(1))) + ' 这一节讲什么').join('\\n\\n')
          const src = '::: hdeco\\n' + cfgJson + '\\n:::\\n\\n' + sample + '\\n'
          const out = vendor.render.render(src, themeObj, {})
          return out || ''
        } catch {
          return ''
        }
      })()

      /** 文稿里的标题清单（用于「只改一个标题」） */
      const hdHeadings = (() => {
        const list = []
        const lines = markdown.split('\\n')
        let inFence = false
        for (let i = 0; i < lines.length; i += 1) {
          const line = lines[i]
          if (/^\\s*```/.test(line)) {
            inFence = !inFence
            continue
          }
          if (inFence) continue
          const m = /^(#{1,6})\\s+(.*)$/.exec(line)
          if (m) {
            list.push({
              line: i,
              level: m[1].length,
              text: m[2].replace(/\\s*:h\\[[^\\]]*\\]:\\s*/g, '').trim(),
            })
          }
        }
        return list
      })()""",
    "preview-levels",
)

# ---------------------------------------------------------------- 2. 应用到文稿：级别不存在时提醒 + 单个标题应用
sub(
    """      /** 写入文稿：替换已有 hdeco 块，或插到最前面 */
      const applyHdeco = () => {
        const block = '::: hdeco\\n' + JSON.stringify(hdConfig, null, 2) + '\\n:::\\n'
        const re = /^::: hdeco[\\s\\S]*?^:::[ \\t]*$/m
        const next = re.test(markdown) ? markdown.replace(re, block.replace(/\\n$/, '')) : block + '\\n' + markdown
        commit(next)
        setPop('')
        flash(t('hdApplied'))
      }""",
    """      /** 读取文稿里已有的 hdeco 配置（没有就返回空壳） */
      const readHdeco = () => {
        const re = /^::: hdeco[\\s\\S]*?^:::[ \\t]*$/m
        const hit = re.exec(markdown)
        if (!hit) return { levels: {}, recipes: {} }
        const body = hit[0].replace(/^::: hdeco\\s*/, '').replace(/\\n?:::\\s*$/, '')
        try {
          const parsed = JSON.parse(body)
          return parsed && typeof parsed === 'object' ? parsed : { levels: {}, recipes: {} }
        } catch {
          return { levels: {}, recipes: {} }
        }
      }

      /** 把配置块写回文稿（替换已有块，或插到最前面） */
      const writeHdeco = (cfg) => {
        const block = '::: hdeco\\n' + JSON.stringify(cfg, null, 2) + '\\n:::\\n'
        const re = /^::: hdeco[\\s\\S]*?^:::[ \\t]*$/m
        return re.test(markdown) ? markdown.replace(re, block.replace(/\\n$/, '')) : block + '\\n' + markdown
      }

      /** 写入文稿：替换已有 hdeco 块，或插到最前面 */
      const applyHdeco = () => {
        const next = writeHdeco(hdConfig)
        const missing = hdLevels.filter(
          (lv) => !new RegExp('^' + '#'.repeat(Number(lv.slice(1))) + '\\\\s+', 'm').test(markdown),
        )
        commit(next)
        setPop('')
        if (missing.length) flash(t('hdNoHeading', missing.join(' / ')))
        else flash(t('hdApplied'))
      }

      /** 只给某一个标题应用（自定义配方 + :h[id]: 覆盖），其余标题不动 */
      const applyHdecoToOne = () => {
        const idx = Number(hdSingle)
        const heading = hdHeadings[idx]
        if (!heading) {
          flash(t('hdPickHeading'))
          return
        }
        const rid = 'one' + Date.now().toString(36).slice(-5)
        const cfg = readHdeco()
        cfg.recipes = cfg.recipes || {}
        cfg.recipes[rid] = hdConfig.recipes.cur
        cfg.levels = cfg.levels || {}

        const lines = writeHdeco(cfg).split('\\n')
        // 配置块插入后行号会平移，重新定位目标标题
        const target = lines.findIndex(
          (line, i) => i > 0 && new RegExp('^' + '#'.repeat(heading.level) + '\\\\s+').test(line) && line.includes(heading.text.slice(0, 12)),
        )
        if (target < 0) {
          flash(t('hdPickHeading'))
          return
        }
        const marker = ' :h[' + rid + ']:'
        lines[target] = lines[target].replace(/\\s*:h\\[[^\\]]*\\]:\\s*/g, '').replace(/\\s*$/, '') + marker
        commit(lines.join('\\n'))
        setPop('')
        flash(t('hdOneApplied', heading.text.slice(0, 16)))
      }""",
    "apply-single",
)

# ---------------------------------------------------------------- 3. 状态
sub(
    "      const [hdImport, setHdImport] = useState('')",
    "      const [hdImport, setHdImport] = useState('')\n      const [hdSingle, setHdSingle] = useState('')",
    "state",
)

# ---------------------------------------------------------------- 4. 面板 UI：单个标题选择
sub(
    """              h('div', { className: 'wt-hd-row' }, t('hdPreview')),""",
    """              h(
                'div',
                { className: 'wt-hd-single' },
                h('div', { className: 'wt-hd-row' }, t('hdSingleTitle')),
                h(
                  'div',
                  { className: 'wt-hd-single-row' },
                  h(
                    'select',
                    { className: 'wt-input', value: hdSingle, onChange: (e) => setHdSingle(e.target.value) },
                    h('option', { value: '' }, t('hdSinglePick')),
                    hdHeadings.map((hd, i) =>
                      h(
                        'option',
                        { key: hd.line, value: String(i) },
                        `${'#'.repeat(hd.level)} ${hd.text.slice(0, 20)}`,
                      ),
                    ),
                  ),
                  h('button', { type: 'button', className: 'wt-btn', onClick: applyHdecoToOne }, t('hdOneApply')),
                ),
              ),
              h('div', { className: 'wt-hd-row' }, t('hdPreview')),""",
    "single-ui",
)

# ---------------------------------------------------------------- 5. 样式
sub(
    ".wt-hd-json{",
    ".wt-hd-single{margin-top:10px;padding-top:8px;border-top:1px dashed var(--wt-border)}\n"
    ".wt-hd-single-row{display:flex;gap:8px;align-items:center}\n"
    ".wt-hd-single-row .wt-input{flex:1;height:28px;font-size:11.5px}\n"
    ".wt-hd-json{",
    "css",
)

# ---------------------------------------------------------------- 6. 文案
sub(
    "        hdApplied: '已写入标题装饰配置',",
    "        hdApplied: '已写入标题装饰配置',\n"
    "        hdNoHeading: (lv) => `已写入配置；但文稿里没有 ${lv} 标题，所以看不到变化`,\n"
    "        hdSingleTitle: '或者：只改一个标题',\n"
    "        hdSinglePick: '把标题插到文稿里再选…',\n"
    "        hdOneApply: '只应用到这个标题',\n"
    "        hdOneApplied: (txt) => `只改了「${txt}」这一行`,\n"
    "        hdPickHeading: '先在下拉里选一个标题',",
    "dict-zh",
)

sub(
    "        hdApplied: 'Heading decoration written',",
    "        hdApplied: 'Heading decoration written',\n"
    "        hdNoHeading: (lv) => `Saved, but the draft has no ${lv} heading yet — that's why nothing changed`,\n"
    "        hdSingleTitle: 'Or: restyle just one heading',\n"
    "        hdSinglePick: 'Add headings first…',\n"
    "        hdOneApply: 'Apply to this heading only',\n"
    "        hdOneApplied: (txt) => `Only \"${txt}\" changed`,\n"
    "        hdPickHeading: 'Pick a heading first',",
    "dict-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))

subprocess.run([os.environ["DSH_NODE_EXECUTABLE"], os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
