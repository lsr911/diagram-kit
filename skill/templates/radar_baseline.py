# -*- coding: utf-8 -*-
"""模板 25：雷达 + 基线对比（当前 vs 基线/目标）。

改哪里：AXES；BASE = 基线值；CURR = 当前值；可再给 TARGET 目标值
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()

W, H = 1200, 900

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '雷达图 + 基线对比示例'
SUBTITLE = '虚线是基线/目标，实心是当前；两者之间的距离就是“还差多少”'
NOTE = '说明：基线用虚线不填充，当前用实线浅填充；两圈数值重合时只给当前标数字。'
CX, CY, R = 600, 470, 270
AXES = ['产品识别', '知识覆盖', '检索召回', '答案质量', '兜底能力', '可运维']
BASE = [55, 60, 62, 58, 52, 50]
CURR = [88, 86, 91, 92, 78, 80]


def point(i, value):
    angle = -math.pi / 2 + 2 * math.pi * i / len(AXES)
    r = R * value / 100.0
    return CX + r * math.cos(angle), CY + r * math.sin(angle)


def poly(values):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in (point(i, v) for i, v in enumerate(values)))


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    for ring in (20, 40, 60, 80, 100):
        s += f'<polygon points="{poly([ring] * len(AXES))}" fill="none" stroke="{C["line"]}"/>\n'
        s += text(CX + 6, CY - R * ring / 100 + 14, str(ring), 10.5, C['grey'], 'normal', 'start')

    for i, name in enumerate(AXES):
        x, y = point(i, 100)
        s += f'<line x1="{CX}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}" stroke="{C["line"]}"/>\n'
        lx, ly = point(i, 120)
        anchor = 'middle'
        if lx > CX + 20:
            anchor = 'start'
        elif lx < CX - 20:
            anchor = 'end'
        s += text(lx, ly + 5, name, 14, C['dark'], 'bold', anchor)

    # 基线：虚线
    s += (f'<polygon points="{poly(BASE)}" fill="{C["grey"]}" fill-opacity="0.08" '
          f'stroke="{C["grey"]}" stroke-width="2" stroke-dasharray="7 5"/>\n')
    # 当前：实线填充
    s += (f'<polygon points="{poly(CURR)}" fill="{C["blue"]}" fill-opacity="0.18" '
          f'stroke="{C["blue"]}" stroke-width="2.4"/>\n')

    for i, v in enumerate(CURR):
        x, y = point(i, v)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{C["blue"]}"/>\n'
        dx, dy = x - CX, y - CY
        norm = max((dx * dx + dy * dy) ** 0.5, 1e-6)
        s += text(x + dx / norm * 22, y + dy / norm * 22 + 4, f'{v}', 12, C['blue'], 'bold')

    # 图例
    s += f'<line x1="880" y1="112" x2="930" y2="112" stroke="{C["grey"]}" stroke-width="2" stroke-dasharray="7 5"/>\n'
    s += text(940, 117, '基线 / 目标', 13, C['dark'], 'normal', 'start')
    s += f'<line x1="880" y1="146" x2="930" y2="146" stroke="{C["blue"]}" stroke-width="2.6"/>\n'
    s += text(940, 151, '当前', 13, C['dark'], 'normal', 'start')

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
