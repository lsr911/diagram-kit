# -*- coding: utf-8 -*-
"""模板 43：斜率图（改造前后变化）。

改哪里：ITEMS 里每行 (名称, 改造前, 改造后)；VMIN / VMAX 是共用的取值区间。
只强调两处——最大提升（绿）与最大回退（红），其余连线保持灰色，避免整张图花掉。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1400, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '斜率图示例'
SUBTITLE = '左改造前、右改造后，同一条线看一名指标的变化；线越陡，变化越大'
NOTE = '说明：6 个监控指标，同批 200 条用例前后对比；绿/红是重点，其余灰色用于看整体位移。'

# 名称, 改造前, 改造后（同口径，越高越好）
ITEMS = [('问答准确率', 68.4, 78.2), ('检索命中率', 74.2, 81.5), ('文档覆盖率', 61.0, 72.8),
         ('评分一致性', 79.5, 80.1), ('响应时延达标', 74.0, 66.0), ('多轮稳定性', 58.5, 69.2)]

VMIN, VMAX = 50, 90
AXIS_L, AXIS_R = 430, 970
TOP, BOTTOM = 170, 690


def y_of(v: float) -> float:
    return BOTTOM - (v - VMIN) / (VMAX - VMIN) * (BOTTOM - TOP)


def spread(values, gap=20.0):
    """把标签纵向拉开，避免相邻标签压在一起（保持原顺序）。"""
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = list(values)
    prev = None
    for i in order:
        y = out[i]
        if prev is not None and y - prev < gap:
            y = prev + gap
        out[i] = y
        prev = y
    return out


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    deltas = [after - before for _, before, after in ITEMS]
    up_i = max(range(len(ITEMS)), key=lambda i: deltas[i])
    down_i = min(range(len(ITEMS)), key=lambda i: deltas[i])

    # 两条竖轴 + 轴标题
    for x in (AXIS_L, AXIS_R):
        s += f'<line x1="{x}" y1="{TOP}" x2="{x}" y2="{BOTTOM}" stroke="{C["line"]}" stroke-width="1.4"/>\n'
    s += text(AXIS_L, TOP - 26, '改造前', 13.5, C['grey'], 'bold')
    s += text(AXIS_R, TOP - 26, '改造后', 13.5, C['grey'], 'bold')

    # 连线：先灰后彩，避免强调色被普通线条盖住
    for i, (name, before, after) in enumerate(ITEMS):
        if i == up_i and deltas[i] > 0:
            color, width = C['green'], 2.6
        elif i == down_i and deltas[i] < 0:
            color, width = C['red'], 2.6
        else:
            color, width = C['grey'], 1.5
        y1, y2 = y_of(before), y_of(after)
        s += (f'<path d="M{AXIS_L},{y1:.1f} L{AXIS_R},{y2:.1f}" fill="none" '
              f'stroke="{color}" stroke-width="{width}" opacity="0.9"/>\n')
        for x, y in ((AXIS_L, y1), (AXIS_R, y2)):
            s += (f'<circle cx="{x}" cy="{y:.1f}" r="4.4" fill="{C["bg"]}" '
                  f'stroke="{color}" stroke-width="2"/>\n')

    # 左侧名称（纵向拉开）
    left_ys = spread([y_of(b) for _, b, _ in ITEMS])
    for i, (name, before, _after) in enumerate(ITEMS):
        s += text(AXIS_L - 18, left_ys[i] + 5, name, 13.5, C['dark'], 'bold', 'end')

    # 右侧数值 + 变化量（纵向拉开）
    right_ys = spread([y_of(a) for _, _, a in ITEMS])
    for i, (name, before, after) in enumerate(ITEMS):
        y = right_ys[i] + 5
        d = deltas[i]
        color = C['green'] if d > 0 else (C['red'] if d < 0 else C['grey'])
        s += text(AXIS_R + 18, y, f'{after:.1f}', 13.5, C['dark'], 'bold', 'start')
        s += text(AXIS_R + 78, y, f'{d:+.1f}', 12.5, color, 'bold', 'start')

    # 两处强调卡：有提升才画「最大提升」，有回退才画「最大回退」，全平时如实说“无”
    cards = []
    if deltas[up_i] > 0:
        cards.append((60, C['green'], C['green_soft'], f'最大提升 {deltas[up_i]:+.1f}',
                      ITEMS[up_i][0]))
    else:
        cards.append((60, C['grey'], C['lighter'], '无指标提升', '全部指标持平或下降'))
    if deltas[down_i] < 0:
        cards.append((1000, C['red'], C['red_soft'], f'最大回退 {deltas[down_i]:+.1f}',
                      ITEMS[down_i][0]))
    else:
        cards.append((1000, C['grey'], C['lighter'], '无指标回退', '全部指标改善或持平'))
    for x, color, fill, title, sub in cards:
        s += rect(x, 108, 300, 58, fill, color, rx=8, sw=1.4)
        s += text(x + 16, 132, title, 13.5, color, 'bold', 'start')
        s += text(x + 16, 154, sub, 12, C['grey'], 'normal', 'start')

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
