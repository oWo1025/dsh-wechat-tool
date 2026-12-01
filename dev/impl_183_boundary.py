# -*- coding: utf-8 -*-
"""0.18.3：给工作台加错误边界，渲染报错时显示原因而不是空白。"""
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


# 1) 错误边界组件（类组件，React 只给类组件提供 componentDidCatch）
sub(
    "    /**\n     * 通用弹窗：主操作 / 次操作（可选）/ 取消 / 右上角 ×。",
    """    /**
     * 错误边界：渲染期抛错时显示原因，而不是留一片空白。
     * 面板是整页插槽，一旦白屏用户没有任何线索，所以这里必须兜住。
     */
    class PanelBoundary extends React.Component {
      constructor(props) {
        super(props)
        this.state = { error: null }
      }

      static getDerivedStateFromError(error) {
        return { error }
      }

      componentDidCatch(error, info) {
        console.error('[dsh-wechat-typeset] 渲染失败：', error, info)
      }

      render() {
        const error = this.state.error
        if (!error) return this.props.children
        const zh = currentLang() === 'zh'
        const detail = `${String((error && error.message) || error)}\\n\\n${String((error && error.stack) || '').slice(0, 1200)}`
        return React.createElement(
          'div',
          { className: 'wt-crash' },
          React.createElement('div', { className: 'wt-crash-title' }, zh ? '排版工作台渲染失败' : 'The workbench failed to render'),
          React.createElement('pre', { className: 'wt-crash-detail' }, detail),
          React.createElement(
            'div',
            { className: 'wt-crash-actions' },
            React.createElement(
              'button',
              {
                type: 'button',
                className: 'wt-btn',
                onClick: () => {
                  try {
                    navigator.clipboard?.writeText(detail)
                  } catch {
                    /* 复制失败就算了 */
                  }
                },
              },
              zh ? '复制错误信息' : 'Copy error',
            ),
            React.createElement(
              'button',
              { type: 'button', className: 'wt-btn', onClick: () => this.setState({ error: null }) },
              zh ? '重试' : 'Retry',
            ),
            React.createElement('button', { type: 'button', className: 'wt-btn', onClick: () => closePanel() }, zh ? '关闭' : 'Close'),
          ),
          React.createElement(
            'div',
            { className: 'wt-crash-hint' },
            zh ? '把上面的信息贴给 Agent 就能定位。' : 'Paste the text above to the agent to diagnose.',
          ),
        )
      }
    }

    /** 通用弹窗：主操作 / 次操作（可选）/ 取消 / 右上角 ×。""",
    "boundary",
)

# 2) main 面板用边界包一层
sub(
    "          registerInto('main', { name: 'main', key: PANEL_ID, locale: NS }, Workbench),",
    "          registerInto('main', { name: 'main', key: PANEL_ID, locale: NS }, (props) =>\n"
    "            h(PanelBoundary, null, h(Workbench, props)),\n"
    "          ),",
    "wrap",
)

# 3) 样式
sub(
    ".wt-cal-pop{",
    ".wt-crash{padding:24px;max-width:760px;margin:0 auto;color:var(--wt-ink);font-size:13px}\n"
    ".wt-crash-title{font-size:15px;font-weight:650;margin-bottom:10px}\n"
    ".wt-crash-detail{white-space:pre-wrap;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;line-height:1.7;\n"
    "background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:10px;padding:12px;max-height:46vh;overflow:auto}\n"
    ".wt-crash-actions{display:flex;gap:8px;margin-top:12px}\n"
    ".wt-crash-hint{margin-top:10px;font-size:11.5px;color:var(--wt-muted)}\n"
    ".wt-cal-pop{",
    "crash-css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
