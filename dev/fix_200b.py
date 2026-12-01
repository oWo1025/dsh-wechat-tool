# -*- coding: utf-8 -*-
"""0.20.0 第二批：启动仲裁、配额可见、预览白底与窄窗、Esc 优先级、清空确认、长文本上限、正则有界。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"
SHELL = ROOT + r"\src\shell.js"
s = open(SHELL, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: expected {count} got {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. saveDrafts 返回结果
sub(
    """    function saveDrafts(data) {
      try {
        if (window.localStorage) window.localStorage.setItem(DRAFTS_KEY, JSON.stringify(data))
      } catch {
        /* 写不下不影响编辑 */
      }
    }""",
    """    function saveDrafts(data) {
      try {
        if (window.localStorage) window.localStorage.setItem(DRAFTS_KEY, JSON.stringify(data))
        return true
      } catch (error) {
        // 配额写满时不能再假装成功：调用方会把结果反映到页脚
        console.error('[dsh-wechat-tool] 草稿写入失败：', error)
        return false
      }
    }""",
    "saveDrafts",
)

sub(
    """        const data = draftsRef.current
        if (data.activeId) {
          const items = data.items.map((item) => (item.id === data.activeId ? { ...item, markdown, updatedAt: Date.now() } : item))
          const next = { ...data, items }
          setDrafts(next)
          saveDrafts(next)
        }""",
    """        const data = draftsRef.current
        if (data.activeId) {
          const items = data.items.map((item) => (item.id === data.activeId ? { ...item, markdown, updatedAt: Date.now() } : item))
          const next = { ...data, items }
          setDrafts(next)
          setQuotaFull(!saveDrafts(next))
        }""",
    "saveDrafts-result",
)

# ---------------------------------------------------------------- 2. 启动按 updatedAt 仲裁
sub(
    "            if (typeof state.doc?.markdown === 'string' && state.doc.markdown !== '') setMarkdown(state.doc.markdown)",
    """            // 两处存储可能不同步：以 updatedAt 为准，别让旧的 state.json 覆盖更新的本地草稿
            const localSnap = loadDrafts()
            const localActive = localSnap.items.find((item) => item.id === localSnap.activeId)
            const hostMarkdown = typeof state.doc?.markdown === 'string' ? state.doc.markdown : ''
            const hostAt = typeof state.doc?.updatedAt === 'number' ? state.doc.updatedAt : 0
            if (localActive && localActive.updatedAt > hostAt) setMarkdown(localActive.markdown)
            else if (hostMarkdown) setMarkdown(hostMarkdown)""",
    "startup-merge",
)

# ---------------------------------------------------------------- 3. 预览白底 + 窄窗高度
sub(
    ".wt-paper{",
    ".wt-paper{background:#fff!important;",
    "paper-white",
)

sub(
    "@media (max-width:1240px){",
    "@media (max-width:1240px){\n"
    "  .wt-pane-preview{flex:1 1 auto;min-height:320px}\n"
    "  .wt-preview-scroll{height:100%;min-height:0}",
    "narrow-height",
)

# ---------------------------------------------------------------- 4. Esc 优先关弹窗
sub(
    """            if (pop) setPop('')
            else closePanel()""",
    """            // 优先级：确认弹窗 > 其它浮层 > 关闭面板
            if (ask) {
              const resolve = ask.resolve
              setAsk(null)
              resolve(false)
            } else if (clipConflict) setClipConflict(null)
            else if (profileView) setProfileView(null)
            else if (pop) setPop('')
            else closePanel()""",
    "esc-order",
)

sub("      }, [pop, markdown])", "      }, [pop, markdown, ask, clipConflict, profileView])", "esc-deps")

# ---------------------------------------------------------------- 5. 清空文稿：独立 key + 二次确认
OLD_CLEAR = "onClick: () => { commit(''); setLook(null); setPop('') } }, t('reset'))"
NEW_CLEAR = (
    "onClick: async () => {\n"
    "                  const proceed = await askConfirm({ title: t('clearDraft'), message: t('clearDraftConfirm'), primary: t('clearDraft'), danger: true })\n"
    "                  if (proceed) { commit(''); setLook(null) }\n"
    "                  setPop('')\n"
    "                } }, t('clearDraft'))"
)
assert s.count(OLD_CLEAR) == 1, s.count(OLD_CLEAR)
s = s.replace(OLD_CLEAR, NEW_CLEAR)
print('ok clear-draft')

# ---------------------------------------------------------------- 6. 长文本上限
sub(
    "      const rendered = useMemo(() => renderArticle(markdown, themeObj), [markdown, themeObj])",
    "      // 解析是 O(n)~O(n^2)：超长正文先不渲染，避免打字卡死（复制/导出仍然可用）\n"
    "      const tooLong = markdown.length > 200000\n"
    "      const rendered = useMemo(\n"
    "        () => (tooLong ? { html: '', issues: [], error: t('tooLong') } : renderArticle(markdown, themeObj)),\n"
    "        [markdown, themeObj, tooLong],\n"
    "      )",
    "too-long",
)

# ---------------------------------------------------------------- 7. 字典
sub(
    "        locate: '定位',",
    "        locate: '定位',\n"
    "        quotaFull: '存储已满，改动未保存',\n"
    "        quotaHint: '浏览器本地存储写满，最近的改动没存进去。请导出备份，再删掉几篇文稿。',\n"
    "        saveFailed: '保存失败',\n"
    "        clearDraft: '清空文稿',\n"
    "        clearDraftConfirm: '清空当前文稿？内容会一起删掉，且无法撤销。',\n"
    "        tooLong: '正文超过 20 万字，预览已暂停（复制与导出仍然可用）。建议拆成多篇文稿。',",
    "dict-zh",
)
sub(
    "        locate: 'Locate',",
    "        locate: 'Locate',\n"
    "        quotaFull: 'Storage full — changes not saved',\n"
    "        quotaHint: 'Local storage is full. Export a backup and delete some drafts.',\n"
    "        saveFailed: 'Save failed',\n"
    "        clearDraft: 'Clear draft',\n"
    "        clearDraftConfirm: 'Clear the current draft? Its content is deleted and cannot be undone.',\n"
    "        tooLong: 'Over 200k characters — preview paused (copy and export still work).',",
    "dict-en",
)

sub(
    ".wt-badge-btn{border:0;",
    ".wt-badge-bad{color:var(--dsw-alias-state-error,#f04438)}\n.wt-badge-btn{border:0;",
    "badge-css",
)

open(SHELL, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))

# ---------------------------------------------------------------- 8. 正则有界（防二次方）
V = ROOT + r"\vendor\markdown.js"
v = open(V, encoding="utf-8").read()
v2 = v.replace(r"/^!\[([^\]]*)\]\(\s*([^)\s]*)/", r"/^!\[([^\]\n]{0,300})\]\(\s*([^)\s]{0,2000})/")
v2 = v2.replace(r"/^\[([^\]]*)\]\(\s*([^)\s]*)/", r"/^\[([^\]\n]{0,300})\]\(\s*([^)\s]{0,2000})/")
assert v2 != v, "vendor 正则未替换"
open(V, "w", encoding="utf-8", newline="\n").write(v2)
print("ok vendor 链接正则加界")

S = ROOT + r"\src\style.js"
st = open(S, encoding="utf-8").read()
st2 = st.replace(r"/!\[[^\]]*\]\([^)]*\)/g", r"/!\[[^\]\n]{0,300}\]\([^)\n]{0,2000}\)/g")
st2 = st2.replace(r"/\[([^\]]*)\]\([^)]*\)/g", r"/\[([^\]\n]{0,300})\]\([^)\n]{0,2000}\)/g")
st2 = st2.replace(r"/:([a-zA-Z]+)\[([^\]]*)\]:/g", r"/:([a-zA-Z]+)\[([^\]\n]{0,300})\]:/g")
assert st2 != st, "style 正则未替换"
# 分析前限长，避免 40 万字冻结
st2 = st2.replace(
    "  var src = stripMarkdown(text)",
    "  // 文风分析只需要代表性样本，限长 2 万字，避免长文把界面卡住\n  var src = stripMarkdown(String(text || '').slice(0, 20000))",
)
open(S, "w", encoding="utf-8", newline="\n").write(st2)
print("ok style 正则加界 + 限长")
