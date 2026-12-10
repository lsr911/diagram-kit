# -*- coding: utf-8 -*-
"""模板 32：鱼骨图（根因分析）。

改哪里：EFFECT = 结果；CATEGORIES = [(类别, [(原因, 权重 1-3), ...]), ...]（上下交替挂在主干上）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()

W, H = 1560, 860

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '鱼骨图示例'
SUBTITLE = '主干是结果，斜骨是原因类别，细刺是具体原因；右侧箭头指向要解释的现象'
NOTE = '说明：类别 4~6 个、每类原因 2~3 条；圆点表示影响权重（1~3），便于排优先级。'
EFFECT = '低分答案占比偏高'
CATEGORIES = [
    ('产品识别', [('型号未匹配', 3), ('别名不全', 2)]),
    ('语料', [('FAQ 过期', 2), ('切分过长', 1)]),
    ('检索', [('召回条数少', 2), ('向量未更新', 2)]),
    ('兜底', [('超时即空答', 3), ('话术过短', 1)]),
]

SPINE_Y = 440
SPINE_X0, SPINE_X1 = 90, 1210
BONE_DX, BONE_DY = 110, 250       # 鱼骨斜向长度
TICK_W, TICK_H = 78, 30           # 细刺长度


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    # 主干 + 结果框
    s += (f'<line x1="{SPINE_X0}" y1="{SPINE_Y}" x2="{SPINE_X1}" y2="{SPINE_Y}" '
          f'stroke="{C["dark"]}" stroke-width="3"/>\n')
    s += f'<path d="M{SPINE_X1},{SPINE_Y - 12} l26,12 l-26,12 z" fill="{C["dark"]}"/>\n'
    s += (f'<rect x="{SPINE_X1 + 30}" y="{SPINE_Y - 46}" width="220" height="92" rx="10" '
          f'fill="{C["light"]}" stroke="{C["dark"]}" stroke-width="2"/>\n')
    s += text(SPINE_X1 + 140, SPINE_Y - 10, '结果', 11, C['grey'], 'bold')
    s += text(SPINE_X1 + 140, SPINE_Y + 20, EFFECT, 14, C['dark'], 'bold')

    # 上下交替：上 2 个、下 2 个
    slots = [(360, True), (700, True), (530, False), (900, False)]

    for i, ((cat, causes), (x_spine, up)) in enumerate(zip(CATEGORIES, slots)):
        sign = -1 if up else 1
        tip = (x_spine - BONE_DX, SPINE_Y + sign * BONE_DY)
        s += (f'<line x1="{x_spine}" y1="{SPINE_Y}" x2="{tip[0]}" y2="{tip[1]}" '
              f'stroke="{C["blue"]}" stroke-width="2.4"/>\n')
        # 类别标签放在骨端外侧
        ly = tip[1] + (-26 if up else 30)
        s += (f'<rect x="{tip[0] - 78}" y="{ly - 20}" width="156" height="34" rx="8" '
              f'fill="{C["blue"]}" opacity="0.12"/>\n')
        s += text(tip[0], ly + 3, cat, 13.5, C['dark'], 'bold')

        for k, (cause, weight) in enumerate(causes):
            t = 0.40 + k * 0.30
            px = x_spine + (tip[0] - x_spine) * t
            py = SPINE_Y + (tip[1] - SPINE_Y) * t
            ex, ey = px - TICK_W, py + sign * TICK_H
            s += (f'<line x1="{px}" y1="{py}" x2="{ex}" y2="{ey}" '
                  f'stroke="{C["grey"]}" stroke-width="1.4"/>\n')
            s += text(ex - 6, ey - 10, cause, 11.5, C['dark'], 'normal', 'end')
            for w in range(weight):
                s += (f'<circle cx="{px - 16 - w * 11}" cy="{py + sign * 7}" r="3.2" '
                      f'fill="{C["orange"]}"/>\n')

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
