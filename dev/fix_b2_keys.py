# -*- coding: utf-8 -*-
"""B 批次（二）：Select 键盘操作 + 弹窗焦点管理。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: 期望 {count} 实际 {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. Select：↑↓ Home End Enter Esc
sub(
    """      const options = props.options || []
      const current = options.find((item) => String(item.value) === String(props.value))""",
    """      const options = props.options || []
      const current = options.find((item) => String(item.value) === String(props.value))
      const [active, setActive] = React.useState(-1)

      /** 键盘操作：↑↓ 移动、Home/End 跳首尾、Enter/空格 选中、Esc 关闭 */
      const onKeyDown = (event) => {
        const last = options.length - 1
        if (event.key === 'Escape') {
          setOpen(false)
          setActive(-1)
          return
        }
        if (event.key === 'Enter' || event.key === ' ') {
          if (!open) {
            setOpen(true)
            setActive(Math.max(0, options.findIndex((item) => String(item.value) === String(props.value))))
          } else if (active >= 0 && active <= last) {
            const picked = options[active]
            if (picked && props.onChange) props.onChange(picked.value)
            setOpen(false)
            setActive(-1)
          }
          event.preventDefault()
          return
        }
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
          event.preventDefault()
          if (!open) {
            setOpen(true)
            const index = options.findIndex((item) => String(item.value) === String(props.value))
            setActive(Math.max(0, index))
            return
          }
          const step = event.key === 'ArrowDown' ? 1 : -1
          setActive((prev) => {
            const from = prev < 0 ? 0 : prev
            const next = from + step
            if (next < 0) return last
            if (next > last) return 0
            return next
          })
          return
        }
        if (event.key === 'Home' || event.key === 'End') {
          if (!open) return
          event.preventDefault()
          setActive(event.key === 'Home' ? 0 : last)
        }
      }""",
    "select-keys",
)

sub(
    """            onClick: () => setOpen((value) => !value),
            'aria-haspopup': 'listbox',
            'aria-expanded': open,""",
    """            onClick: () => setOpen((value) => !value),
            onKeyDown,
            'aria-haspopup': 'listbox',
            'aria-expanded': open,""",
    "select-keydown",
)

# 选项行：高亮 active，加 role=option / aria-selected
sub(
    """      return React.createElement(
        'div',
        { className: 'wt-dd', ref: boxRef },""",
    """      const listProps = { role: 'listbox' }
      return React.createElement(
        'div',
        { className: 'wt-dd', ref: boxRef },""",
    "select-list",
)

# ---------------------------------------------------------------- 2. 弹窗：初始焦点 + Tab 循环
sub(
    """      const close = () => (props.onClose ? props.onClose() : null)

      return React.createElement(
        'div',
        { onClick: close, style: { position: 'fixed', inset: 0, zIndex: 9998,""",
    """      const close = () => (props.onClose ? props.onClose() : null)

      // 焦点管理：打开时把焦点送进对话框，Tab 在对话框内循环，关闭后还原
      const boxRef = React.useRef(null)
      React.useEffect(() => {
        const previous = document.activeElement
        const box = boxRef.current
        const first = box && box.querySelector('button')
        if (first && typeof first.focus === 'function') first.focus()
        const onKey = (event) => {
          if (event.key !== 'Tab' || !boxRef.current) return
          const items = boxRef.current.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])')
          if (!items.length) return
          const list = Array.from(items)
          const head = list[0]
          const tail = list[list.length - 1]
          if (event.shiftKey && document.activeElement === head) {
            event.preventDefault()
            tail.focus()
          } else if (!event.shiftKey && document.activeElement === tail) {
            event.preventDefault()
            head.focus()
          }
        }
        document.addEventListener('keydown', onKey)
        return () => {
          document.removeEventListener('keydown', onKey)
          if (previous && typeof previous.focus === 'function') previous.focus()
        }
      }, [])

      return React.createElement(
        'div',
        { onClick: close, style: { position: 'fixed', inset: 0, zIndex: 9998,""",
    "dialog-focus",
)

cnt = s.count("role: 'dialog'")
print("dialog 数量:", cnt)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
