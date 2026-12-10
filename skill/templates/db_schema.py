# -*- coding: utf-8 -*-
"""模板 40：数据库表结构（字段 / 类型 / 索引 / 约束）。

改哪里：TABLES = [(表名, [(字段, 类型, 约束), ...], 颜色), ...]（横向排布，1~3 张表）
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
TITLE = '数据库表结构示例'
SUBTITLE = '比 ER 更细一层：字段类型、索引与约束；适合评审数据模型落地细节'
NOTE = '说明：表 ≤ 3 张、每表字段 ≤ 7 行；完整 DDL 放附录，这里只讲“为什么这么设计”。'
TW, HEAD_H, ROW_H = 420, 44, 30
TABLES = [
    ('qa_session', [
        ('id', 'bigint PK', 'auto_increment'),
        ('product_id', 'varchar(32)', 'idx_product'),
        ('question', 'text', 'not null'),
        ('score', 'tinyint', 'default 0'),
        ('created_at', 'datetime', 'idx_created'),
    ], C['blue']),
    ('kb_chunk', [
        ('id', 'bigint PK', 'auto_increment'),
        ('doc_id', 'bigint', 'fk → kb_doc.id'),
        ('vector_id', 'varchar(64)', 'unique'),
        ('text', 'text', 'fulltext'),
    ], C['green']),
]
NOTES = [
    '索引：product_id + created_at 联合索引，支撑“按产品按时间”查询',
    '分区：qa_session 按月分区，历史数据归档到冷库',
    '约束：kb_chunk.doc_id 外键指向 kb_doc，删除文档级联清理片段',
]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    x = 120
    for name, rows, color in TABLES:
        h = HEAD_H + len(rows) * ROW_H + 10
        s += (f'<rect x="{x}" y="190" width="{TW}" height="{h}" rx="8" fill="{CARD}" '
              f'stroke="{color}" stroke-width="1.8"/>\n')
        s += f'<rect x="{x}" y="190" width="{TW}" height="{HEAD_H}" rx="8" fill="{C["light"]}"/>\n'
        s += text(x + 16, 218, name, 14.5, C['dark'], 'bold', 'start')
        s += text(x + TW - 16, 218, f'{len(rows)} 字段', 11, C['grey'], 'normal', 'end')
        for k, (fname, ftype, note) in enumerate(rows):
            ry = 190 + HEAD_H + k * ROW_H
            s += f'<line x1="{x}" y1="{ry}" x2="{x + TW}" y2="{ry}" stroke="{C["line"]}"/>\n'
            s += text(x + 16, ry + 21, fname, 12, C['dark'], 'normal', 'start')
            s += text(x + 150, ry + 21, ftype, 11, C['blue'], 'normal', 'start')
            s += text(x + 290, ry + 21, note, 10.5, C['grey'], 'normal', 'start')
        x += TW + 120

    # 说明区
    s += (f'<rect x="120" y="540" width="1260" height="150" rx="10" fill="{C["lighter"]}" '
          f'stroke="{C["line"]}"/>\n')
    s += text(144, 578, '设计说明', 14, C['dark'], 'bold', 'start')
    ny = 606
    for note in NOTES:
        s += f'<circle cx="150" cy="{ny - 5}" r="3.4" fill="{C["blue"]}"/>\n'
        s += text(164, ny, note, 12, C['grey'], 'normal', 'start')
        ny += 30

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
