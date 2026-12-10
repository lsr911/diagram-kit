# -*- coding: utf-8 -*-
"""模板 48：日历热力图（GitHub 贡献格风格）。

一屏看完一个季度：每格一天，颜色越深代表数值越大；适合"故障按天分布""稳定性概览"。

改哪里：
* DAYS：从 START 起连续 N 天的数值（N = 7 的整数倍，默认 91 = 13 周）
* LEVELS：数值 -> 颜色档位的分界（按自己的量纲改）
* START：第一天必须写清是星期几对应的日期（默认周一）
"""
import os
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 780, 560

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '日历热力图示例'
NOTE = '说明：一格 = 一天，颜色四档按 LEVELS 分档；空格表示当天无数据或为零。'

START = date(2026, 9, 7)          # 周一
DAYS = [
    1, 2, 4, 3, 5, 2, 0, 3, 6, 9, 4, 2, 1, 0, 2, 3, 5, 7, 3, 1, 0,
    1, 2, 3, 2, 4, 1, 0, 2, 2, 3, 8, 3, 1, 0, 1, 3, 4, 6, 4, 2, 0,
    2, 3, 5, 4, 6, 2, 0, 1, 2, 3, 2, 3, 1, 0, 3, 5, 8, 12, 5, 2, 1,
    2, 4, 5, 3, 2, 1, 0, 3, 4, 3, 6, 2, 1, 0, 2, 2, 4, 3, 5, 2, 0,
    1, 3, 6, 8, 4, 2, 1,
]

# 数值区间 -> 等级（0 = 空/无数据，1~4 由浅到深）
LEVELS = [(1, 2), (3, 5), (6, 9), (10, 10 ** 9)]
OPACITY = [0.0, 0.18, 0.38, 0.62, 0.92]

GRID_X, GRID_Y = 130, 190
CELL, GAP = 30, 8
COL_W = CELL + GAP


def level_of(value: int) -> int:
    for i, (lo, hi) in enumerate(LEVELS):
        if lo <= value <= hi:
            return i + 1
    return 0


def build() -> str:
    days = len(DAYS)
    weeks = (days + 6) // 7
    s = svg_open(W, H)
    s += frame(W, TITLE,
               f'{START.isoformat()} 起 {days} 天：每格一天，颜色越深表示当天问题数越多')

    # 星期标签（一 / 三 / 五）
    for row, label in ((0, '一'), (2, '三'), (4, '五')):
        s += text(GRID_X - 18, GRID_Y + row * COL_W + CELL / 2 + 5, label, 11.5, C['grey'], 'normal', 'end')

    # 月份标签：这一列的首 day 换了月，或列里包含 1 号
    prev_month = None
    for week in range(weeks):
        dates = [START + timedelta(days=week * 7 + r) for r in range(7) if week * 7 + r < days]
        first = dates[0]
        month = first.month
        if any(d.day == 1 for d in dates):
            month = next(d.month for d in dates if d.day == 1)
        if month != prev_month:
            s += text(GRID_X + week * COL_W, GRID_Y - 14, f'{month} 月', 11.5, C['grey'], 'normal', 'start')
            prev_month = month

    # 格子
    for i, value in enumerate(DAYS):
        week, row = i // 7, i % 7
        x = GRID_X + week * COL_W
        y = GRID_Y + row * COL_W
        lv = level_of(value)
        if lv == 0:
            s += rect(x, y, CELL, CELL, C['card'], C['line'], rx=4, sw=1)
        else:
            s += (f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="4" '
                  f'fill="{C["blue"]}" fill-opacity="{OPACITY[lv]}" '
                  f'stroke="{C["line"]}" stroke-width="1"/>\n')

    # 图例：少 ▢▢▢▢ 多
    lx, ly = GRID_X, GRID_Y + 7 * COL_W + 26
    s += text(lx - 18, ly + CELL / 2 + 5, '少', 11.5, C['grey'], 'normal', 'end')
    for lv in range(5):
        x = lx + lv * (CELL - 4)
        if lv == 0:
            s += rect(x, ly, CELL - 4, CELL - 4, C['card'], C['line'], rx=3, sw=1)
        else:
            s += (f'<rect x="{x}" y="{ly}" width="{CELL - 4}" height="{CELL - 4}" rx="3" '
                  f'fill="{C["blue"]}" fill-opacity="{OPACITY[lv]}" stroke="{C["line"]}" stroke-width="1"/>\n')
    s += text(lx + 5 * (CELL - 4) + 6, ly + CELL / 2 + 5, '多', 11.5, C['grey'], 'normal', 'start')

    # 统计
    total = sum(DAYS)
    peak_i = max(range(days), key=lambda i: DAYS[i])
    peak_day = START + timedelta(days=peak_i)
    zero_days = sum(1 for v in DAYS if v == 0)
    s += text(GRID_X + 5 * (CELL - 4) + 60, ly + CELL / 2 + 5,
              f'合计 {total} 次 · 峰值 {DAYS[peak_i]} 次（{peak_day.month}/{peak_day.day}）'
              f' · 零问题 {zero_days} 天', 12, C['dark'], 'bold', 'start')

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
