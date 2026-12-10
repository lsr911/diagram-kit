# -*- coding: utf-8 -*-
"""模板 26：版本演进时间线（横向，版本号 + 关键变化）。

改哪里：RELEASES = [(版本, 日期, [变化1, 变化2, ...], 颜色), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 780

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '版本演进时间线示例'
SUBTITLE = '横轴是时间、上下交替放版本卡片，适合讲“每个版本解决了什么”'
NOTE = '说明：版本 ≤ 6 个；每个版本只写 2~3 条“能力/指标变化”，不要写成发版说明。'
RELEASES = [
    ('V1.0', '2026-03', ['统一问答入口', '标准集 100 条'], C['grey']),
    ('V1.5', '2026-06', ['产品识别闭环', '准确率 82%'], C['blue']),
    ('V2.0', '2026-09', ['深度思考 RAG', '兜底可观测'], C['blue']),
    ('V2.5', '2026-11', ['语料飞轮 skill 化', '准确率 93%'], C['green']),
]

AXIS_Y = 400
CARD_W, CARD_H = 300, 150


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    x0, x1 = 150, W - 150
    s += f'<line x1="{x0}" y1="{AXIS_Y}" x2="{x1}" y2="{AXIS_Y}" stroke="{C["line"]}" stroke-width="3"/>\n'
    s += f'<path d="M{x1},{AXIS_Y - 8} l18,8 l-18,8 z" fill="{C["line"]}"/>\n'

    n = len(RELEASES)
    for i, (ver, date, changes, color) in enumerate(RELEASES):
        cx = x0 + (x1 - x0) * (i + 0.5) / n
        up = i % 2 == 0
        s += f'<circle cx="{cx}" cy="{AXIS_Y}" r="11" fill="{color}"/>\n'
        s += f'<circle cx="{cx}" cy="{AXIS_Y}" r="4" fill="{CARD}"/>\n'

        card_y = AXIS_Y - CARD_H - 46 if up else AXIS_Y + 46
        s += (f'<line x1="{cx}" y1="{AXIS_Y + (-12 if up else 12)}" x2="{cx}" '
              f'y2="{card_y + (CARD_H if up else 0)}" stroke="{color}" stroke-width="1.6" stroke-dasharray="5 4"/>\n')
        s += (f'<rect x="{cx - CARD_W / 2}" y="{card_y}" width="{CARD_W}" height="{CARD_H}" rx="12" '
              f'fill="{CARD}" stroke="{color}" stroke-width="2"/>\n')
        s += f'<rect x="{cx - CARD_W / 2}" y="{card_y}" width="{CARD_W}" height="42" rx="12" fill="{color}" opacity="0.14"/>\n'
        s += text(cx - CARD_W / 2 + 18, card_y + 28, ver, 17, C['dark'], 'bold', 'start')
        s += text(cx + CARD_W / 2 - 18, card_y + 28, date, 12, C['grey'], 'normal', 'end')
        ty = card_y + 70
        for c in changes:
            s += f'<circle cx="{cx - CARD_W / 2 + 24}" cy="{ty - 5}" r="3" fill="{color}"/>\n'
            s += text(cx - CARD_W / 2 + 36, ty, c, 12.5, C['dark'], 'normal', 'start')
            ty += 26

    s += text(x0 - 20, AXIS_Y + 6, '时间', 12.5, C['grey'], 'bold', 'end')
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
