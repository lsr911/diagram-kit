# -*- coding: utf-8 -*-
"""模板 57：错误预算燃尽图（30 天窗口 + 预算耗尽日预测）。

SRE 评审的标准一页：本月还剩多少错误预算、按当前速度哪天烧完。
和 line_trend 的区别：趋势图看数值，燃尽图看**余量**——涨的线是"预算被花掉"，
所以 y 轴是"剩余百分比"，理想线是匀速花完的那条斜线。

改哪里：
* BURN：按天的已用预算百分比（累计，长度即已过天数）
* WINDOW：窗口天数；IDEAL 由窗口推出来，不用手填
* ANNOTATIONS：关键日期上的事件标注 [(第几天, 文字), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W = 1500

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '错误预算燃尽图示例'
NOTE = '说明：数值为示例；预算 = 1 − SLO，比如 99.9% 的 SLO 对应每月 43 分钟不可用。斜率突然变陡就是该冻结发布的时候。'

WINDOW = 30                       # 预算窗口天数
# 已用预算（累计百分比），每天一个点；长度 = 已过天数
BURN = [
    0.4, 0.9, 1.5, 2.0, 2.6, 3.1, 3.6, 4.0, 4.6, 5.2,
    6.0, 6.6, 7.4, 8.0, 8.8, 14.5, 20.6, 24.8, 28.2, 31.0,
    33.4, 35.6, 37.8, 39.6,
]

ANNOTATIONS = [
    (15, '故障 A：检索超时 22 分钟'),
    (23, '反例：14 天前就应预警'),
]

PLOT_L, PLOT_R = 150, 1330
PLOT_T, PLOT_B = 250, 620
Y_MAX = 100


def xpos(day: float) -> float:
    return PLOT_L + day / WINDOW * (PLOT_R - PLOT_L)


def ypos(pct: float) -> float:
    return PLOT_B - pct / Y_MAX * (PLOT_B - PLOT_T)


def build() -> str:
    used = BURN[-1]
    left_pct = 100 - used
    days_passed = len(BURN)
    per_day = used / max(days_passed, 1)
    days_to_zero = (100 - used) / per_day if per_day > 0 else float('inf')
    H = 740

    s = svg_open(W, H)
    s += frame(W, TITLE,
               f'{WINDOW} 天窗口，已过 {days_passed} 天；灰斜线是"匀速花完"的理想节奏')

    # y 轴刻度（剩余预算）
    for pct in (0, 25, 50, 75, 100):
        y = ypos(pct)
        s += (f'<line x1="{PLOT_L}" y1="{y:.0f}" x2="{PLOT_R}" y2="{y:.0f}" '
              f'stroke="{C["line"]}" stroke-width="1" stroke-dasharray="3 5"/>\n')
        s += text(PLOT_L - 16, y + 4, f'{pct}%', 11, C['grey'], 'normal', 'end')

    # x 轴天数
    for day in range(0, WINDOW + 1, 5):
        s += text(xpos(day), PLOT_B + 26, f'{day}', 11, C['grey'], 'normal', 'middle')
    s += text((PLOT_L + PLOT_R) / 2, PLOT_B + 46, '天（窗口内）', 11.5, C['grey'])

    # 理想斜线：从 100% 匀速降到 0%（只画已过区间，避免"未来"干扰）
    s += (f'<line x1="{xpos(0):.0f}" y1="{ypos(100):.0f}" '
          f'x2="{xpos(days_passed):.0f}" y2="{ypos(100 - used):.0f}" '
          f'stroke="{C["grey"]}" stroke-width="1.6" stroke-dasharray="7 5"/>\n')
    s += text(xpos(days_passed) + 10, ypos(100 - used) - 10, '理想节奏', 11, C['grey'], 'normal', 'start')

    # 预算余量（实线 + 填充）
    pts = ' '.join(f'{xpos(i + 1):.1f},{ypos(100 - v):.1f}' for i, v in enumerate(BURN))
    s += (f'<polyline points="{xpos(1):.1f},{ypos(100):.1f} {pts}" fill="none" '
          f'stroke="{C["blue"]}" stroke-width="2.4"/>\n')
    area = (f'M{xpos(1):.1f},{ypos(100):.1f} L' +
            ' L'.join(f'{xpos(i + 1):.1f},{ypos(100 - v):.1f}' for i, v in enumerate(BURN)) +
            f' L{xpos(days_passed):.1f},{ypos(0):.1f} L{xpos(1):.1f},{ypos(0):.1f} Z')
    s += f'<path d="{area}" fill="{C["blue"]}" fill-opacity="0.10"/>\n'

    # 耗尽预测：按当前速度外推
    if days_to_zero < WINDOW - days_passed:
        fx = xpos(days_passed + days_to_zero)
        s += (f'<line x1="{xpos(days_passed):.0f}" y1="{ypos(100 - used):.0f}" '
              f'x2="{fx:.0f}" y2="{ypos(0):.0f}" stroke="{C["red"]}" stroke-width="1.8" '
              f'stroke-dasharray="6 4"/>\n')
        s += rect(fx - 96, ypos(0) - 46, 192, 26, C['red_soft'], C['red'], rx=6, sw=1.2)
        s += text(fx, ypos(0) - 28, f'第 {days_passed + days_to_zero:.0f} 天烧完', 11, C['red'], 'bold')

    # 事件标注
    for day, label in ANNOTATIONS:
        if not 1 <= day <= len(BURN):
            raise ValueError(
                f'ANNOTATIONS 里的第 {day} 天超出已记录的 {len(BURN)} 天；'
                '标注只能落在已经发生的那段曲线上。')
        x = xpos(day)
        yy = ypos(100 - BURN[day - 1])
        s += (f'<line x1="{x:.0f}" y1="{yy:.0f}" x2="{x:.0f}" y2="{yy - 34:.0f}" '
              f'stroke="{C["orange"]}" stroke-width="1.4"/>\n')
        s += (f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="4.5" fill="{C["card"]}" '
              f'stroke="{C["orange"]}" stroke-width="2"/>\n')
        anchor = 'start' if day < WINDOW * 0.7 else 'end'
        dx = 8 if anchor == 'start' else -8
        s += text(x + dx, yy - 40, label, 11, C['orange'], 'bold', anchor)

    # 三个关键数字卡：耗尽日若落在窗口外，就别报"第 61 天"这种超出窗口的数字
    if days_to_zero >= WINDOW - days_passed:
        exhaust_label = f'预计耗尽（约 {days_to_zero / 7:.1f} 周后）'
        exhaust_value = '窗口内不耗尽'
        exhaust_color = C['orange']
    else:
        exhaust_label = '预计耗尽'
        exhaust_value = f'第 {days_passed + days_to_zero:.0f} 天'
        exhaust_color = C['red']

    cards = [
        ('剩余预算', f'{left_pct:.0f}%', C['blue']),
        ('当前燃尽速率', f'{per_day * 7:.1f}% / 周', C['orange']),
        (exhaust_label, exhaust_value, exhaust_color),
    ]
    cw, gap = 380, 40
    for i, (label, value, color) in enumerate(cards):
        x = PLOT_L + i * (cw + gap)
        s += rect(x, 120, cw, 84, C['card'], C['line'], rx=8, sw=1.2)
        s += text(x + 20, 148, label, 11.5, C['grey'], 'normal', 'start')
        s += text(x + 20, 182, value, 26, color, 'bold', 'start')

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
