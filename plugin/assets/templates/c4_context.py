# -*- coding: utf-8 -*-
"""模板 17：C4 系统上下文图（本系统 + 外部角色/系统）。

改哪里：SYSTEM=本系统名；EXTERNAL=[(名称, 说明, 侧别 'L'/'R', 颜色), ...]；
LINKS=[(外部索引, '箭头文字', 方向 '->' / '<-'), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, edge_label, frame, footnote, svg_close, svg_open, text,
                         theme_from_argv)  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'C4 系统上下文图示例'
SUBTITLE = '中间是本系统，四周是使用它的人与它依赖的外部系统；一张图讲清边界'
NOTE = '说明：只画与本系统直接交互的人与系统，内部模块放进 C4 容器图；箭头文字写清协议或动作。'
SYSTEM = '智能问答平台'
EXTERNAL = [
    ('客户（C 端）', '网页 / App 提问', 'L', '#4C8FD6'),
    ('坐席人员', '人工接管与复核', 'L', '#4C8FD6'),
    ('运营后台', '语料与标注管理', 'L', '#5FA3E0'),
    ('外部知识库', '向量检索与答案', 'R', '#2E8B57'),
    ('检索助手（兜底）', '深度检索兜底', 'R', '#C55A11'),
    ('工单系统', '问题转单与跟踪', 'R', '#6B7280'),
]
LINKS = [(0, '提问 / 追问', '->'), (1, '接管会话', '->'), (2, '下发语料', '<-'),
         (3, '检索请求', '->'), (3, '返回答案', '<-'), (4, '兜底调用', '->'),
         (5, '转工单', '->')]

SYS_W, SYS_H = 300, 150
NODE_W, NODE_H = 260, 84


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    cx, cy = W / 2, 430
    # 外部节点
    lefts = [e for e in EXTERNAL if e[2] == 'L']
    rights = [e for e in EXTERNAL if e[2] == 'R']
    pos = {}
    for side, items, x0 in (('L', lefts, 90), ('R', rights, W - 90 - NODE_W)):
        step = 140
        top = cy - (len(items) - 1) * step / 2
        for i, item in enumerate(items):
            y = top + i * step - NODE_H / 2
            pos[EXTERNAL.index(item)] = (x0, y)
            s += (f'<rect x="{x0}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="10" fill="{CARD}" '
                  f'stroke="{item[3]}" stroke-width="1.8"/>\n')
            s += text(x0 + NODE_W / 2, y + 36, item[0], 14.5, C['dark'], 'bold')
            s += text(x0 + NODE_W / 2, y + 60, item[1], 11.5, C['grey'])

    # 本系统
    sx, sy = cx - SYS_W / 2, cy - SYS_H / 2
    s += (f'<rect x="{sx}" y="{sy}" width="{SYS_W}" height="{SYS_H}" rx="14" '
          f'fill="{C["light"]}" stroke="{C["dark"]}" stroke-width="2.5"/>\n')
    s += text(cx, sy + 60, SYSTEM, 20, C['dark'], 'bold')
    s += text(cx, sy + 92, '产品识别 / 知识检索 / 答案生成', 12, C['grey'])
    s += text(cx, sy + 114, '标准集评测 / 根因归类', 12, C['grey'])

    # 连线
    for idx, label, direction in LINKS:
        x0, y0 = pos[idx]
        if x0 < cx:
            x1, y1 = x0 + NODE_W, y0 + NODE_H / 2
            x2, y2 = sx, y1 if abs(y1 - cy) < 60 else (sy + 40 if y1 < cy else sy + SYS_H - 40)
        else:
            x1, y1 = x0, y0 + NODE_H / 2
            x2, y2 = sx + SYS_W, y1 if abs(y1 - cy) < 60 else (sy + 40 if y1 < cy else sy + SYS_H - 40)
        if direction == '->':
            s += (f'<path d="M{x1},{y1} L{(x1 + x2) / 2},{y1} L{(x1 + x2) / 2},{y2} L{x2},{y2}" '
                  f'fill="none" stroke="{C["blue"]}" stroke-width="1.6" marker-end="url(#arrow)"/>\n')
            tx, ty = (x1 + x2) / 2, (y1 + y2) / 2 - 8
        else:
            s += (f'<path d="M{x2},{y2} L{(x1 + x2) / 2},{y2} L{(x1 + x2) / 2},{y1} L{x1},{y1}" '
                  f'fill="none" stroke="{C["blue"]}" stroke-width="1.6" marker-end="url(#arrow)"/>\n')
            tx, ty = (x1 + x2) / 2, (y1 + y2) / 2 - 8
        if abs(y1 - y2) < 6:                       # 水平线：标签上移
            s += edge_label((x1 + x2) / 2, y1 - 12, label, 11.5)
        else:                                      # 竖直走廊：标签放右侧
            s += edge_label((x1 + x2) / 2 + 12, (y1 + y2) / 2 + 4, label, 11.5, anchor='start')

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
