# -*- coding: utf-8 -*-
"""0.20.1：首次打开改为空白 + 引导；修复示例文章复活；备份导入加护栏。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: expected {count} got {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. 引导默认不显示，由首载决定
sub(
    "      const [onboarded, setOnboarded] = useState(true)",
    "      const [onboarded, setOnboarded] = useState(false)",
    "onboarded-init",
)

# ---------------------------------------------------------------- 2. 首载：不再灌示例正文
sub(
    """            // 默认外观用「可爱风」：新用户一进来就看到成品，比空白页有说服力
            const savedTemplate = typeof prefs.template === 'string' && prefs.template ? prefs.template : 'cute'
            const tpl = templateList().find((item) => item.id === savedTemplate)
            if (tpl) {
              setLook(tpl)
              const hasDraft = typeof state.doc?.markdown === 'string' && state.doc.markdown.trim() !== ''
              if (!hasDraft && !prefs.template) {
                setMarkdown(templateMarkdown(tpl))
                setOnboarded(true)
              }
            }
            setOnboarded(prefs.onboarded === true || (!prefs.template && !!tpl))""",
    """            // 默认外观用「可爱风」，但**不再自动灌示例正文**：
            // 新用户应该看到空白 + 三步引导，而不是一篇冒充自己草稿的营销文。
            // prefs.template === '' 表示用户明确选了「默认外观」，不能当成「没选过」。
            const neverChosen = typeof prefs.template !== 'string'
            const savedTemplate = typeof prefs.template === 'string' && prefs.template ? prefs.template : neverChosen ? 'cute' : ''
            const tpl = savedTemplate ? templateList().find((item) => item.id === savedTemplate) : null
            setLook(tpl || null)
            const hasContent = typeof state.doc?.markdown === 'string' && state.doc.markdown.trim() !== ''
            setOnboarded(prefs.onboarded === true || hasContent)""",
    "no-sample",
)

# ---------------------------------------------------------------- 3. 备份导入：确认 + 快照 + 校验
sub(
    "      const importBackup = (file) => {",
    "      const importBackup = async (file) => {",
    "import-async",
)

sub(
    """        const reader = new FileReader()
        reader.onload = () => {
          try {
            const data = JSON.parse(String(reader.result || '{}'))""",
    """        // 导入会整块替换文稿与设置：先问，再把当前数据存一份快照
        const proceed = await askConfirm({
          title: t('importBackupTitle'),
          message: t('importBackupBody'),
          primary: t('importBackupOk'),
          danger: true,
          hint: t('importBackupHint'),
        })
        if (!proceed) return
        try {
          const snapshot = JSON.stringify({ at: Date.now(), drafts: draftsRef.current, palette: customPalette, styles })
          window.localStorage?.setItem(`dsh-wechat-typeset.drafts.v1.bak.${Date.now()}`, snapshot)
        } catch {
          /* 快照存不下不阻断，但下面的校验才是硬门槛 */
        }
        const reader = new FileReader()
        reader.onload = () => {
          try {
            const data = JSON.parse(String(reader.result || '{}'))
            if (data && data.app && data.app !== 'dsh-wechat-typeset' && data.app !== 'dsh-wechat-tool') {
              flash(t('importBackupWrongApp'))
              return
            }""",
    "import-guard",
)

sub(
    """            if (Array.isArray(data.customDecorations)) {
              try {
                vendor.decorations.custom.save(data.customDecorations)""",
    """            if (Array.isArray(data.customDecorations)) {
              try {
                // 备份里的 SVG 同样当不可信输入：逐条归一化 + 校验 + 限量，别把恶意/超大块塞进 localStorage
                const clean = []
                for (const item of data.customDecorations.slice(0, 40)) {
                  if (!item || typeof item.tpl !== 'string') continue
                  const prepared = vendor.decorations.custom.prepare(item.tpl, [], {})
                  const svg = prepared && typeof prepared.svg === 'string' ? prepared.svg : item.tpl
                  if (svg.length > 262144) continue
                  if (vendor.decorations.custom.validate(svg)) continue
                  clean.push({ id: String(item.id || `custom_${clean.length}`), name: String(item.name || '导入').slice(0, 24), tpl: svg })
                }
                vendor.decorations.custom.save(clean)""",
    "import-deco-validate",
)

# ---------------------------------------------------------------- 4. 字典
sub(
    "        clearDraft: '清空文稿',",
    "        importBackupTitle: '导入备份会覆盖当前数据',\n"
    "        importBackupBody: '当前全部文稿、配色、文风档案和自定义装饰都会被备份内容替换。导入前会自动存一份本地快照。',\n"
    "        importBackupOk: '确认导入',\n"
    "        importBackupHint: '快照键名：dsh-wechat-typeset.drafts.v1.bak.<时间戳>',\n"
    "        importBackupWrongApp: '这个文件不是本插件的备份',\n"
    "        clearDraft: '清空文稿',",
    "dict-zh",
)
sub(
    "        clearDraft: 'Clear draft',",
    "        importBackupTitle: 'Importing a backup overwrites everything',\n"
    "        importBackupBody: 'All drafts, palettes, voice profiles and custom decorations will be replaced. A local snapshot is saved first.',\n"
    "        importBackupOk: 'Import',\n"
    "        importBackupHint: 'Snapshot key: dsh-wechat-typeset.drafts.v1.bak.<timestamp>',\n"
    "        importBackupWrongApp: 'That file is not a backup of this plugin',\n"
    "        clearDraft: 'Clear draft',",
    "dict-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
