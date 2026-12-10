# -*- coding: utf-8 -*-
"""模板 30：UML 类图（类 + 属性/方法 + 继承）。

改哪里：CLASSES = [(类名, [(成员, 'field'|'method')], x, y, 颜色), ...]
EDGES = [(子类索引, 父类索引, '继承')] —— 子类在父类下方，自动折线到父类底边三角。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'UML 类图示例'
SUBTITLE = '上框类名、下框属性与方法；空心三角表示继承，子类从父类底边汇入'
NOTE = '说明：类 ≤ 6 个、每类成员 ≤ 4 行；只画关键方法，构造函数与 getter 省略。'
CW, ROW_H, HEAD_H = 300, 24, 40
CLASSES = [
    ('BaseBot', [('+ id: str', 'field'), ('+ answer(q): str', 'method')], 590, 150, C['grey']),
    ('ProductBot', [('+ classify(q): str', 'method'), ('+ clarify(): str', 'method')], 130, 430, C['blue']),
    ('KnowledgeBot', [('+ retrieve(q): list', 'method'), ('+ cite(): str', 'method')], 590, 430, C['green']),
    ('FallbackBot', [('+ deepSearch(q): str', 'method')], 1050, 430, C['orange']),
]
EDGES = [(1, 0, '继承'), (2, 0, '继承'), (3, 0, '继承')]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    pos = {}
    for i, (name, members, x, y, color) in enumerate(CLASSES):
        h = HEAD_H + len(members) * ROW_H + 12
        pos[i] = (x, y, CW, h)
        s += (f'<rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="6" fill="{CARD}" '
              f'stroke="{color}" stroke-width="1.8"/>\n')
        s += f'<rect x="{x}" y="{y}" width="{CW}" height="{HEAD_H}" rx="6" fill="{C["light"]}"/>\n'
        s += text(x + CW / 2, y + 26, name, 14.5, C['dark'], 'bold')
        s += (f'<line x1="{x}" y1="{y + HEAD_H}" x2="{x + CW}" y2="{y + HEAD_H}" '
              f'stroke="{color}" stroke-width="1.4"/>\n')
        for k, (mtext, kind) in enumerate(members):
            my = y + HEAD_H + k * ROW_H + 18
            s += text(x + 14, my, mtext, 11.5,
                      C['dark'] if kind == 'field' else C['grey'], 'normal', 'start')

    # 继承：子类顶边 → 汇入父类底边（每条一个横向入点，避免共线）
    for k, (child, parent, label) in enumerate(EDGES):
        cx, cy, cw, ch = pos[child]
        px, py, pw, ph = pos[parent]
        sx = cx + cw / 2
        tx = px + pw * (k + 1) / (len(EDGES) + 1)
        y_bus = py + ph + 34 + k * 16
        s += (f'<path d="M{sx},{cy} L{sx},{y_bus} L{tx},{y_bus} L{tx},{py + ph + 10}" '
              f'fill="none" stroke="{C["dark"]}" stroke-width="1.6"/>\n')
        s += (f'<path d="M{tx - 8},{py + ph + 10} L{tx + 8},{py + ph + 10} L{tx},{py + ph} z" '
              f'fill="{CARD}" stroke="{C["dark"]}" stroke-width="1.6"/>\n')
        s += text(tx + 12, y_bus - 6, label, 10.5, C['grey'], 'normal', 'start')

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
