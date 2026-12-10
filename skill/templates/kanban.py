# -*- coding: utf-8 -*-
"""模板 36：看板（Kanban，WIP 限制 + 阻塞标记）。

改哪里：COLUMNS = [(列名, WIP 上限, [(卡片标题, 负责人, 是否阻塞), ...]), ...]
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
TITLE = '看板示例'
SUBTITLE = '列是状态、卡是工作项；列头写 WIP 上限，超限和阻塞要用颜色喊出来'
NOTE = '说明：列 ≤ 5、每列卡 ≤ 5；只画“阻塞/超限”两类异常标记，其余状态靠列表达。'
COLUMNS = [
    ('待处理', 6, [('语料补传批次 3', 'A', False), ('识别别名核对', 'B', False),
                  ('低分样本导出', 'A', False)]),
    ('进行中', 3, [('评测脚本重构', 'C', False), ('标注平台联调', 'B', True)]),
    ('待验证', 3, [('FAQ 更新 12 条', 'A', False)]),
    ('已完成', 8, [('监控看板上线', 'C', False), ('根因脚本 V2', 'B', False),
                  ('标准集扩容', 'C', False)]),
]

COL_W, COL_GAP = 330, 26
TOP, HEAD_H = 170, 56
CARD_H, CARD_GAP = 74, 12


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    for i, (name, wip, cards) in enumerate(COLUMNS):
        x = 60 + i * (COL_W + COL_GAP)
        full = len(cards) > wip
        accent = '#C00000' if full else C['blue']
        s += (f'<rect x="{x}" y="{TOP}" width="{COL_W}" height="{HEAD_H}" rx="8" '
              f'fill="{accent}" opacity="0.12"/>\n')
        s += f'<rect x="{x}" y="{TOP}" width="{COL_W}" height="4" rx="2" fill="{accent}"/>\n'
        s += text(x + 18, TOP + 34, name, 15.5, C['dark'], 'bold', 'start')
        s += text(x + COL_W - 18, TOP + 34, f'{len(cards)}/{wip}', 12.5,
                  '#C00000' if full else C['grey'], 'bold', 'end')

        for k, (title, owner, blocked) in enumerate(cards):
            cy = TOP + HEAD_H + 18 + k * (CARD_H + CARD_GAP)
            border = '#C00000' if blocked else C['line']
            s += (f'<rect x="{x}" y="{cy}" width="{COL_W}" height="{CARD_H}" rx="8" '
                  f'fill="{CARD}" stroke="{border}" stroke-width="1.8"/>\n')
            s += text(x + 16, cy + 30, title, 13.5, C['dark'], 'normal', 'start')
            s += f'<circle cx="{x + 26}" cy="{cy + 52}" r="11" fill="{C["light"]}"/>\n'
            s += text(x + 26, cy + 56, owner, 11, C['blue'], 'bold')
            s += text(x + 46, cy + 56, '负责人', 10.5, C['grey'], 'normal', 'start')
            if blocked:
                s += text(x + COL_W - 16, cy + 56, '阻塞', 11, '#C00000', 'bold', 'end')

        if full:
            s += text(x + COL_W / 2, TOP + HEAD_H + 18 + len(cards) * (CARD_H + CARD_GAP) + 6,
                      '超出 WIP 上限，先清空再加', 11, '#C00000', 'bold')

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
