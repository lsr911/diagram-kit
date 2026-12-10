# -*- coding: utf-8 -*-
"""模板 28：优先级散点矩阵（价值 × 工作量，四象限）。

改哪里：ITEMS = [(名称, 价值 0-100, 工作量 0-100, 颜色), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1300, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '优先级散点矩阵示例'
SUBTITLE = '横轴工作量、纵轴价值；左上角是“先做”，右下角是“先别做”'
NOTE = '说明：价值/工作量先各自打分再落点；一张图 ≤ 8 个事项，否则按主题拆成多张。'
ITEMS = [
    ('兜底改异步', 92, 38, C['green']),
    ('识别加澄清', 86, 52, C['green']),
    ('语料流水线', 78, 66, C['blue']),
    ('评测接 CI', 70, 74, C['blue']),
    ('多轮记忆', 52, 82, C['grey']),
    ('知识图谱化', 88, 92, C['orange']),
]
PX, PY, PW, PH = 200, 170, 800, 520


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    # 四象限底色与名称
    quads = [
        (PX, PY, '高价值 · 低投入\n先做（Quick Win）', C['green_soft']),
        (PX + PW / 2, PY, '高价值 · 高投入\n立项排期', C['orange_soft']),
        (PX, PY + PH / 2, '低价值 · 低投入\n顺手补', C['lighter']),
        (PX + PW / 2, PY + PH / 2, '低价值 · 高投入\n暂不做', C['red_soft']),
    ]
    for x, y, label, fill in quads:
        s += f'<rect x="{x}" y="{y}" width="{PW / 2}" height="{PH / 2}" fill="{fill}"/>\n'
        first, second = label.split('\n')
        s += text(x + 18, y + 30, first, 12.5, C['dark'], 'bold', 'start')
        s += text(x + 18, y + 52, second, 11.5, C['grey'], 'normal', 'start')

    # 坐标轴
    s += f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="none" stroke="{C["line"]}" stroke-width="1.6"/>\n'
    s += f'<line x1="{PX + PW / 2}" y1="{PY}" x2="{PX + PW / 2}" y2="{PY + PH}" stroke="{C["grey"]}" stroke-width="1.2" stroke-dasharray="6 5"/>\n'
    s += f'<line x1="{PX}" y1="{PY + PH / 2}" x2="{PX + PW}" y2="{PY + PH / 2}" stroke="{C["grey"]}" stroke-width="1.2" stroke-dasharray="6 5"/>\n'
    s += text(PX + PW / 2, PY + PH + 42, '实施工作量  →', 13, C['dark'], 'bold')
    s += text(PX - 26, PY + PH / 2, '价\n值', 13, C['dark'], 'bold')

    # 点
    for name, value, effort, color in ITEMS:
        x = PX + PW * effort / 100
        y = PY + PH * (1 - value / 100)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="{color}" opacity="0.9"/>\n'
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3.4" fill="{CARD}"/>\n'
        s += text(x + 16, y + 5, name, 12, C['dark'], 'bold', 'start')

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
