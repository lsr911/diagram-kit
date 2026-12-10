# -*- coding: utf-8 -*-
"""模板 14：分组柱状图（多系列横向对比）。

改哪里：GROUPS = ['一期', '二期', ...]；SERIES = [(系列名, [各组的值], 颜色), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()

W, H = 1500, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '分组柱状图示例'
SUBTITLE = '同一组里并列多个系列，回答“各模块在多期迭代中分别提升了多少”'
NOTE = '说明：系列 ≤ 4，组数 ≤ 6；三档颜色由弱到强表示时间推进，数值标在柱顶。'
GROUPS = ['网关', '路由', '检索', '生成', '兜底']
SERIES = [
    ('改造前', [71.0, 68.0, 74.0, 79.0, 66.0], C['base_bar']),
    ('一期', [82.0, 79.0, 83.0, 85.0, 75.0], C['mid_bar']),
    ('二期', [88.0, 92.0, 90.0, 93.0, 85.0], C['blue']),
]
LO, HI = 60, 100
BASE_Y, TOP_Y = 560, 175


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    scale = (BASE_Y - TOP_Y) / (HI - LO)
    for v in range(LO, HI + 1, 10):
        y = BASE_Y - (v - LO) * scale
        s += f'<line x1="120" y1="{y:.0f}" x2="1380" y2="{y:.0f}" stroke="{C["line"]}"/>\n'
        s += text(104, y + 5, f'{v}%', 12.5, C['grey'], 'normal', 'end')

    # 图例
    lx = 780
    for name, _, color in SERIES:
        s += f'<rect x="{lx}" y="118" width="18" height="13" fill="{color}"/>\n'
        s += text(lx + 26, 130, name, 12.5, C['dark'], 'normal', 'start')
        lx += 170

    group_w = (1380 - 120) / len(GROUPS)
    bar_w = 34
    inner_gap = 8
    for gi, gname in enumerate(GROUPS):
        cx = 120 + group_w * gi + group_w / 2
        total_w = len(SERIES) * bar_w + (len(SERIES) - 1) * inner_gap
        x0 = cx - total_w / 2
        for si, (_, values, color) in enumerate(SERIES):
            v = values[gi]
            bh = (v - LO) * scale
            bx = x0 + si * (bar_w + inner_gap)
            s += f'<rect x="{bx:.0f}" y="{BASE_Y - bh:.0f}" width="{bar_w}" height="{bh:.0f}" fill="{color}"/>\n'
            s += text(bx + bar_w / 2, BASE_Y - bh - 8, f'{v:.0f}', 11.5, C['dark'], 'bold')
        s += text(cx, BASE_Y + 28, gname, 15, C['dark'], 'bold')

    s += f'<line x1="120" y1="{BASE_Y}" x2="1380" y2="{BASE_Y}" stroke="{C["grey"]}" stroke-width="1.6"/>\n'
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
