# -*- coding: utf-8 -*-
"""模板 20：趋势折线图（性能 / 准确率随时间变化）。

改哪里：X = 横轴刻度；SERIES = [(系列名, [值...], 颜色, 是否标注数值), ...]；Y_LO / Y_HI 为纵轴范围
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '趋势折线图示例'
SUBTITLE = '横轴时间、纵轴指标；两条线一起看“主指标升、辅助指标降”的配合关系'
NOTE = '说明：纵轴不从 0 开始时必须在轴头注明；只给主系列标数值，避免两条线数字打架。'
X = ['7 月', '8 月', '9 月', '10 月', '11 月', '12 月']
SERIES = [
    ('问答准确率', [76.2, 78.5, 85.8, 91.4, 93.2, 94.0], C['blue'], True),
    ('人工兜底率', [24.0, 22.5, 18.0, 12.6, 9.4, 7.2], C['orange'], False),
]
Y_LO, Y_HI = 0, 100

PLOT_X, PLOT_Y, PLOT_W, PLOT_H = 150, 180, 1180, 440


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    def y_of(v):
        return PLOT_Y + PLOT_H - (v - Y_LO) / (Y_HI - Y_LO) * PLOT_H

    def x_of(i):
        return PLOT_X + PLOT_W * i / (len(X) - 1)

    # 网格
    for v in range(Y_LO, Y_HI + 1, 10):
        y = y_of(v)
        s += f'<line x1="{PLOT_X}" y1="{y:.0f}" x2="{PLOT_X + PLOT_W}" y2="{y:.0f}" stroke="{C["line"]}"/>\n'
        s += text(PLOT_X - 16, y + 5, f'{v}%', 12.5, C['grey'], 'normal', 'end')
    for i, label in enumerate(X):
        s += text(x_of(i), PLOT_Y + PLOT_H + 28, label, 13, C['grey'])

    # 折线 + 点 + 数值
    for name, values, color, show in SERIES:
        pts = ' '.join(f'{x_of(i):.0f},{y_of(v):.0f}' for i, v in enumerate(values))
        s += f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.6"/>\n'
        for i, v in enumerate(values):
            s += f'<circle cx="{x_of(i):.0f}" cy="{y_of(v):.0f}" r="5" fill="{CARD}" stroke="{color}" stroke-width="2.4"/>\n'
            if show:
                s += text(x_of(i), y_of(v) - 14, f'{v:g}', 12, color, 'bold')

    # 图例
    lx = 900
    for name, _, color, _ in SERIES:
        s += f'<line x1="{lx}" y1="124" x2="{lx + 34}" y2="124" stroke="{color}" stroke-width="2.6"/>\n'
        s += text(lx + 44, 129, name, 13, C['dark'], 'normal', 'start')
        lx += 250

    s += footnote(NOTE, W, H)
    s += svg_close()
    return s


if __name__ == '__main__':
    from render_svg import render
    from diagram_lib import theme_from_argv as tf
    theme, _ = tf()
    stem = os.path.splitext(os.path.basename(__file__))[0]
    suffix = '' if theme == 'blue' else f'-{theme}'
    out = os.path.join(HERE, f'{stem}{suffix}.svg')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(build())
    render(out, out.replace('.svg', '.png'))
