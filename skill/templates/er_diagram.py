# -*- coding: utf-8 -*-
"""模板 29：ER 数据模型（实体 + 字段 + 关系）。

改哪里：ENTITIES = [(实体名, [(字段, 类型, 是否主键)], x, y), ...]；RELATIONS = [(左索引, 右索引, '1:N', '关系说明'), ...]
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
TITLE = 'ER 数据模型示例'
SUBTITLE = '矩形是实体、行是字段、PK 标主键；连线标基数，适合讲数据模型与埋点'
NOTE = '说明：实体 ≤ 6 个、每实体字段 ≤ 7 行；只画关键字段，完整 DDL 放附录。'
EW, ROW_H, HEAD_H = 280, 26, 38
ENTITIES = [
    ('qa_session', [('id', 'bigint', True), ('product_id', 'varchar', False),
                    ('question', 'text', False), ('answer', 'text', False),
                    ('score', 'tinyint', False)], 120, 200),
    ('qa_message', [('id', 'bigint', True), ('session_id', 'bigint', False),
                    ('role', 'varchar', False), ('content', 'text', False),
                    ('cost_ms', 'int', False)], 700, 200),
    ('kb_chunk', [('id', 'bigint', True), ('doc_id', 'bigint', False),
                  ('vector_id', 'varchar', False), ('text', 'text', False)], 1180, 200),
]
RELATIONS = [(0, 1, '1:N', '一次会话多条消息'), (1, 2, 'N:M', '消息引用知识片段')]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    pos = {}
    for i, (name, fields, x, y) in enumerate(ENTITIES):
        h = HEAD_H + len(fields) * ROW_H + 8
        pos[i] = (x, y, EW, h)
        s += (f'<rect x="{x}" y="{y}" width="{EW}" height="{h}" rx="8" fill="{CARD}" '
              f'stroke="{C["blue"]}" stroke-width="1.8"/>\n')
        s += (f'<rect x="{x}" y="{y}" width="{EW}" height="{HEAD_H}" rx="8" fill="{C["light"]}"/>\n')
        s += text(x + 14, y + 25, name, 14.5, C['dark'], 'bold', 'start')
        for k, (fname, ftype, pk) in enumerate(fields):
            top = y + HEAD_H + k * ROW_H
            mid_y = top + ROW_H / 2 + 4
            s += f'<line x1="{x}" y1="{top}" x2="{x + EW}" y2="{top}" stroke="{C["line"]}"/>\n'
            if pk:
                s += text(x + 12, mid_y, 'PK', 9.5, C['orange'], 'bold', 'start')
            s += text(x + (42 if pk else 16), mid_y, fname, 12, C['dark'], 'normal', 'start')
            s += text(x + EW - 14, mid_y, ftype, 10.5, C['grey'], 'normal', 'end')

    for a, b, card, label in RELATIONS:
        ax, ay, aw, ah = pos[a]
        bx, by, bw, bh = pos[b]
        y1 = ay + ah / 2
        y2 = by + bh / 2
        x1 = ax + aw
        x2 = bx
        mid = (x1 + x2) / 2
        s += (f'<path d="M{x1},{y1} L{mid},{y1} L{mid},{y2} L{x2},{y2}" fill="none" '
              f'stroke="{C["green"]}" stroke-width="1.8" marker-end="url(#arrowG)"/>\n')
        s += text(mid, y1 - 18, card, 12, C['green'], 'bold')
        s += text(mid, y1 + 26, label, 10.5, C['grey'])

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
