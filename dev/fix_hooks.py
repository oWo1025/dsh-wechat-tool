# -*- coding: utf-8 -*-
"""修 hooks 顺序：ConfirmDialog 早退 + 新增 useEffect 会让 hook 数量变化，拆成两层组件。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()

old = """function ConfirmDialog(props) {
      if (!props || !props.open) return null
      const zh = currentLang() === 'zh'"""
new = """function ConfirmDialog(props) {
      // 早退放在这里会把 hook 数量搞乱（下面有 useEffect），所以判空后交给内部组件
      if (!props || !props.open) return null
      return React.createElement(ConfirmDialogBox, props)
    }

    /** 对话框实现：只在打开时挂载，钩子数量恒定。 */
    function ConfirmDialogBox(props) {
      const zh = currentLang() === 'zh'"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok ConfirmDialog 拆成两层")
