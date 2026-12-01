# -*- coding: utf-8 -*-
"""0.18.0 阶段二：日历视图 + 拖拽排期 + 管理浮层加日期。"""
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


# ---------------------------------------------------------------- 1. 日历浮层
sub(
    "        pop === 'drafts'\n          ? h(",
    """        pop === 'calendar'
          ? h(
              'div',
              { className: 'wt-cal-pop' },
              h(
                'div',
                { className: 'wt-cal-head' },
                h('button', { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => shiftMonth(-1), title: t('prevMonth') }, '‹'),
                h('span', { className: 'wt-cal-title' }, `${calMonth.year} 年 ${calMonth.month + 1} 月`),
                h('button', { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => shiftMonth(1), title: t('nextMonth') }, '›'),
                h('div', { className: 'wt-spacer' }),
                h(
                  'button',
                  {
                    type: 'button',
                    className: 'wt-btn',
                    onClick: () => {
                      const now = new Date()
                      setCalMonth({ year: now.getFullYear(), month: now.getMonth() })
                    },
                  },
                  t('today'),
                ),
                h('button', { type: 'button', className: 'wt-btn', onClick: () => setPop('') }, t('close')),
              ),
              h('div', { className: 'wt-cal-hint' }, t('scheduleHint')),
              h(
                'div',
                { className: 'wt-cal-week' },
                WEEK_LABELS.map((label) => h('span', { key: label }, label)),
              ),
              h(
                'div',
                { className: 'wt-cal-grid' },
                buildMonthCells(calMonth).map((cell) =>
                  h(
                    'div',
                    {
                      key: cell.key,
                      className: `wt-cal-cell${cell.inMonth ? '' : ' is-out'}${cell.isToday ? ' is-today' : ''}`,
                      onDragOver: (event) => event.preventDefault(),
                      onDrop: (event) => {
                        event.preventDefault()
                        const id = event.dataTransfer.getData('text/plain')
                        if (id) setDraftDate(id, cell.iso)
                      },
                    },
                    h('div', { className: 'wt-cal-day' }, String(cell.day)),
                    cell.items.map((item) =>
                      h(
                        'button',
                        {
                          type: 'button',
                          key: item.id,
                          className: drafts.activeId === item.id ? 'wt-cal-draft is-on' : 'wt-cal-draft',
                          draggable: true,
                          onDragStart: (event) => {
                            event.dataTransfer.setData('text/plain', item.id)
                            event.dataTransfer.effectAllowed = 'move'
                          },
                          onClick: () => {
                            switchDraft(item.id)
                            setPop('')
                          },
                          onDoubleClick: () => setDraftDate(item.id, ''),
                          title: t('scheduleChipHint'),
                        },
                        item.name,
                      ),
                    ),
                  ),
                ),
              ),
              h(
                'div',
                { className: 'wt-cal-foot' },
                h('span', { className: 'wt-cal-foot-label' }, t('unscheduled')),
                drafts.items.filter((item) => !item.date).length
                  ? drafts.items
                      .filter((item) => !item.date)
                      .map((item) =>
                        h(
                          'button',
                          {
                            type: 'button',
                            key: item.id,
                            className: 'wt-cal-draft',
                            draggable: true,
                            onDragStart: (event) => {
                              event.dataTransfer.setData('text/plain', item.id)
                              event.dataTransfer.effectAllowed = 'move'
                            },
                            onClick: () => switchDraft(item.id),
                          },
                          item.name,
                        ),
                      )
                  : h('span', { className: 'wt-cal-empty' }, t('allScheduled')),
              ),
            )
          : null,

        pop === 'drafts'
          ? h(""",
    "calendar-pop",
)

# ---------------------------------------------------------------- 2. 月份切换 + 生成格子
sub(
    "      /** 给文稿排期（date 传空字符串即取消）。 */",
    """      const shiftMonth = (delta) => {
        setCalMonth((current) => {
          const base = new Date(current.year, current.month + delta, 1)
          return { year: base.getFullYear(), month: base.getMonth() }
        })
      }

      /** 生成月视图格子：周一开头，补齐前后空位，标出今天。 */
      const buildMonthCells = (month) => {
        const first = new Date(month.year, month.month, 1)
        const offset = (first.getDay() + 6) % 7
        const todayISO = dateKey(new Date())
        const cells = []
        for (let i = 0; i < 42; i += 1) {
          const date = new Date(month.year, month.month, 1 - offset + i)
          const iso = dateKey(date)
          cells.push({
            key: iso,
            iso,
            day: date.getDate(),
            inMonth: date.getMonth() === month.month,
            isToday: iso === todayISO,
            items: drafts.items.filter((item) => item.date === iso),
          })
        }
        return cells
      }

      /** 给文稿排期（date 传空字符串即取消）。 */""",
    "month-helpers",
)

# ---------------------------------------------------------------- 3. 管理浮层：日期行
sub(
    """                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-deco-del',
                      title: t('remove'),""",
    """                  h('input', {
                    type: 'date',
                    className: 'wt-input wt-draft-date',
                    value: item.date || '',
                    onChange: (event) => setDraftDate(item.id, event.target.value),
                    title: t('schedule'),
                  }),
                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-deco-del',
                      title: t('remove'),""",
    "date-input",
)

# ---------------------------------------------------------------- 4. 字典
sub(
    "        draft: '文稿',",
    "        draft: '文稿',\n"
    "        schedule: '排期',\n"
    "        scheduleHint: '把文稿拖到日期格子里排期；双击格子里的文稿可取消排期。',\n"
    "        scheduleChipHint: '拖到别的日期可改期，双击取消排期',\n"
    "        unscheduled: '未排期',\n"
    "        allScheduled: '全部已排期',\n"
    "        prevMonth: '上个月',\n"
    "        nextMonth: '下个月',\n"
    "        today: '回到本月',",
    "dict-zh",
)
sub(
    "        draft: 'Draft',",
    "        draft: 'Draft',\n"
    "        schedule: 'Schedule',\n"
    "        scheduleHint: 'Drag a draft into a day cell to schedule it; double-click a chip to clear.',\n"
    "        scheduleChipHint: 'Drag to reschedule, double-click to clear',\n"
    "        unscheduled: 'Unscheduled',\n"
    "        allScheduled: 'All scheduled',\n"
    "        prevMonth: 'Previous month',\n"
    "        nextMonth: 'Next month',\n"
    "        today: 'This month',",
    "dict-en",
)

# 周标题常量
sub(
    "    /** 排期：日历。 */",
    "    const WEEK_LABELS = ['一', '二', '三', '四', '五', '六', '日']\n\n    /** 排期：日历。 */",
    "week-labels",
)

# ---------------------------------------------------------------- 5. 样式
sub(
    ".wt-drafts-pop{position:absolute;right:12px;top:48px;",
    ".wt-cal-pop{position:absolute;right:12px;top:48px;z-index:9;width:min(560px,calc(100% - 24px));\n"
    "background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;\n"
    "box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}\n"
    ".wt-cal-head{display:flex;align-items:center;gap:6px;margin-bottom:4px}\n"
    ".wt-cal-title{font-size:13px;font-weight:650;min-width:96px}\n"
    ".wt-cal-hint{font-size:11.5px;color:var(--wt-muted);margin-bottom:8px}\n"
    ".wt-cal-week{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-bottom:4px}\n"
    ".wt-cal-week span{font-size:11px;color:var(--wt-caption);text-align:center}\n"
    ".wt-cal-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}\n"
    ".wt-cal-cell{min-height:64px;border:1px solid var(--wt-border);border-radius:8px;padding:3px 4px;\n"
    "display:flex;flex-direction:column;gap:2px;background:var(--wt-surface)}\n"
    ".wt-cal-cell.is-out{opacity:.42}\n"
    ".wt-cal-cell.is-today{border-color:var(--wt-accent);box-shadow:0 0 0 1px color-mix(in srgb,var(--wt-accent) 30%,transparent)}\n"
    ".wt-cal-day{font-size:10.5px;color:var(--wt-caption);font-variant-numeric:tabular-nums}\n"
    ".wt-cal-draft{display:block;width:100%;text-align:left;padding:1px 4px;border:0;border-radius:5px;\n"
    "background:color-mix(in srgb,var(--wt-accent) 10%,transparent);color:var(--wt-accent);\n"
    "font:inherit;font-size:10.5px;line-height:1.5;cursor:pointer;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".wt-cal-draft.is-on{background:var(--wt-accent);color:#fff}\n"
    ".wt-cal-foot{display:flex;align-items:center;flex-wrap:wrap;gap:6px;margin-top:10px;\n"
    "border-top:1px solid var(--wt-border);padding-top:8px}\n"
    ".wt-cal-foot-label{font-size:11px;color:var(--wt-muted);font-weight:600}\n"
    ".wt-cal-foot .wt-cal-draft{width:auto;max-width:130px;background:var(--wt-hover);color:var(--wt-ink)}\n"
    ".wt-cal-empty{font-size:11.5px;color:var(--wt-caption)}\n"
    ".wt-draft-date{flex:none;width:118px;height:26px;font-size:11.5px;padding:0 4px}\n"
    ".wt-drafts-pop{position:absolute;right:12px;top:48px;",
    "cal-css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stage2 ->", len(s), "chars")
