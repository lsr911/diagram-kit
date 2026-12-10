# -*- coding: utf-8 -*-
"""模板 63：值班表（按月网格，主/备双人 + 周一切换）。

发布/大促前要贴群里的那张表：这个月谁主、谁备、什么时候交接。
和 calendar_heatmap 的区别：热力图看数值深浅，值班表看**人和交接点**。

改哪里：
* YEAR / MONTH：要排的月份
* PEOPLE：参与值班的人与配色 [(名字, 颜色), ...]
* WEEKS：每周的主/备（按周一到周日），周数不够会循环
* HANDOFF：交接说明（写在底部，避免每次重写）
"""
import calendar
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402

# ---- 固定文案：要出别的语言版本，只改这几行（不影响布局）----
# ---- chrome text: edit these lines to re-label the figure ----
TITLE = '{year} 年 {month} 月值班表'
SUBTITLE = '主值班负责响应，备值班负责兜底；周一切换，交接清单见底部'
NOTE = '说明：示例姓名与配色；大促周可临时加第三备。值班表要挂在能被搜到的地方（群里滚动会丢）。'
_ACTIVE_THEME, _ = _theme_from_argv()

YEAR, MONTH = 2026, 12

PEOPLE = [
    ('张三', C['blue']),
    ('李四', C['green']),
    ('王五', C['orange']),
]

# 每周 (主, 备)，从当月第 1 个自然周起；不够会被循环使用
WEEKS = [
    ('张三', '李四'),
    ('王五', '张三'),
    ('李四', '王五'),
    ('张三', '王五'),
    ('王五', '李四'),
    ('李四', '张三'),
]

HANDOFF = '每周一 10:00 交接，交接清单：未闭环告警 / 变更窗口 / 值班手机'

CELL_W, CELL_H, GAP = 186, 104, 10
X0, Y0 = 70, 190
HEAD_H = 46


def build() -> str:
    _first_wd, days_in_month = calendar.monthrange(YEAR, MONTH)
    # 当月 1 号是周几（周一=0）；表格固定从周一起排
    first = date(YEAR, MONTH, 1)
    lead = first.weekday()
    weeks = (lead + days_in_month + 6) // 7

    W = X0 * 2 + 7 * CELL_W + 6 * GAP
    grid_h = weeks * CELL_H + (weeks - 1) * GAP
    H = Y0 + HEAD_H + 18 + grid_h + 150

    s = svg_open(W, H)
    s += frame(W, TITLE.format(year=YEAR, month=MONTH),
               SUBTITLE)

    # 星期表头
    for i, name in enumerate(('周一', '周二', '周三', '周四', '周五', '周六', '周日')):
        x = X0 + i * (CELL_W + GAP)
        weekend = i >= 5
        s += text(x + CELL_W / 2, Y0 + 30, name, 13,
                  C['grey'] if weekend else C['dark'], 'bold')

    for i in range(7):
        x = X0 + i * (CELL_W + GAP)
        for w in range(weeks):
            y = Y0 + HEAD_H + 18 + w * (CELL_H + GAP)
            day = w * 7 + i - lead + 1
            if not 1 <= day <= days_in_month:
                continue
            on = WEEKS[w % len(WEEKS)]
            weekday = date(YEAR, MONTH, day).weekday()
            weekend = weekday >= 5
            is_monday = weekday == 0

            s += rect(x, y, CELL_W, CELL_H,
                      C['lighter'] if weekend else C['card'],
                      C['line'], rx=8, sw=1.2)
            s += text(x + 14, y + 26, f'{day}', 15, C['dark'], 'bold', 'start')

            for k, (who, role) in enumerate(zip(on, ('主', '备'))):
                color = next((c for n, c in PEOPLE if n == who), C['grey'])
                ry = y + 52 + k * 26
                s += rect(x + 14, ry - 13, 22, 19, color, color, rx=4, sw=0)
                s += text(x + 25, ry + 1, role, 10, C['white'], 'bold')
                s += text(x + 44, ry + 1, who, 12, C['dark'], 'normal', 'start')

            if is_monday:
                s += text(x + CELL_W - 14, y + 26, '交接', 10, C['orange'], 'bold', 'end')

    # 图例：谁在名单里
    ly = Y0 + HEAD_H + 18 + grid_h + 24
    s += text(X0, ly, '值班名单', 12, C['grey'], 'bold', 'start')
    lx = X0 + 80
    for name, color in PEOPLE:
        s += rect(lx, ly - 12, 14, 14, color, color, rx=4, sw=0)
        s += text(lx + 22, ly, name, 12, C['dark'], 'normal', 'start')
        lx += 110

    # 交接说明
    by = ly + 24
    s += rect(X0, by, 760, 56, C['orange_soft'], C['orange'], rx=8, sw=1.2)
    s += text(X0 + 16, by + 24, '交接约定', 11.5, C['orange'], 'bold', 'start')
    s += text(X0 + 86, by + 24, HANDOFF, 11.5, C['dark'], 'normal', 'start')

    # 覆盖统计（算出来的，不是手写）
    total = days_in_month
    primary = {}
    for w in range(weeks):
        cnt = sum(1 for i in range(7)
                  if 1 <= w * 7 + i - lead + 1 <= days_in_month)
        who = WEEKS[w % len(WEEKS)][0]
        primary[who] = primary.get(who, 0) + cnt
    sx = X0 + 790
    s += text(sx, by + 24, '本人主值班天数', 11.5, C['grey'], 'bold', 'start')
    parts = ' · '.join(f'{n} {c} 天' for n, c in sorted(primary.items(), key=lambda kv: -kv[1]))
    s += text(sx, by + 46, f'共 {total} 天：{parts}', 11.5, C['dark'], 'normal', 'start')

    s += footnote(NOTE, W, H)
    s += svg_close()
    return s


if __name__ == '__main__':
    from render_svg import render
    from diagram_lib import theme_from_argv
    theme, _ = theme_from_argv()
    stem = os.path.splitext(os.path.basename(__file__))[0]
    suffix = '' if theme == 'blue' else f'-{theme}'
    out = os.path.join(HERE, f'{stem}{suffix}.svg')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(build())
    render(out, out.replace('.svg', '.png'))
