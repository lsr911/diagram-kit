# -*- coding: utf-8 -*-
"""模板 24：容量水位图（当前值 vs 阈值带）。

改哪里：ROWS = [(资源名, 当前百分比, 说明), ...]；WARN / CRIT 为黄/红阈值
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()

W, H = 1400, 640

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '容量水位图示例'
SUBTITLE = '条形是当前水位，背景三色是阈值带；一眼看出哪个先到瓶颈'
NOTE = '说明：阈值按业务 SLA 设定，不要把 100% 当阈值；一条资源一行，最多 6 行。'
ROWS = [('CPU 使用率', 68, '8 核'), ('内存占用', 82, '32G'), ('磁盘使用', 54, '500G'),
        ('接口 QPS', 91, '限流 2000'), ('平均时延', 42, '阈值 3s')]
WARN, CRIT = 70, 85

BX, BY, BW, BH = 320, 160, 760, 300
ROW_H = 62


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    # 阈值背景带
    for x0, x1, color, label in ((0, WARN, C['green_soft'], '正常'),
                                 (WARN, CRIT, C['orange_soft'], '预警'),
                                 (CRIT, 100, C['red_soft'], '告警')):
        s += (f'<rect x="{BX + BW * x0 / 100}" y="{BY - 30}" width="{BW * (x1 - x0) / 100}" '
              f'height="{BH + 40}" fill="{color}"/>\n')
        s += text(BX + BW * (x0 + x1) / 200, BY - 42, label, 12, C['grey'], 'bold')

    for v in (0, 25, 50, 75, 100):
        x = BX + BW * v / 100
        s += f'<line x1="{x}" y1="{BY - 30}" x2="{x}" y2="{BY + BH + 10}" stroke="{C["bg"]}" stroke-width="1.5"/>\n'
        s += text(x, BY + BH + 34, f'{v}%', 12, C['grey'])

    for i, (name, value, note) in enumerate(ROWS):
        y = BY + i * ROW_H
        s += text(BX - 20, y + 30, name, 14.5, C['dark'], 'bold', 'end')
        w = BW * value / 100
        color = C['green'] if value < WARN else (C['orange'] if value < CRIT else C['red'])
        s += f'<rect x="{BX}" y="{y + 12}" width="{w:.1f}" height="30" rx="4" fill="{color}"/>\n'
        s += text(BX + w + 12, y + 33, f'{value}%', 14, color, 'bold', 'start')
        s += text(BX + w + 66, y + 33, note, 12, C['grey'], 'normal', 'start')

    # 阈值竖线标注
    for v, label in ((WARN, f'预警 {WARN}%'), (CRIT, f'告警 {CRIT}%')):
        x = BX + BW * v / 100
        s += (f'<line x1="{x}" y1="{BY - 30}" x2="{x}" y2="{BY + BH + 10}" '
              f'stroke="{C["orange"] if v == WARN else C["red"]}" stroke-width="1.6" stroke-dasharray="6 5"/>\n')
        s += text(x, BY + BH + 62, label, 11.5, C['grey'])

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
