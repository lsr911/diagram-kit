# -*- coding: utf-8 -*-
"""模板 7：状态机（节点 + 有向边 + 边上标签）。

要点：**边的路径要显式写**（自动布点在斜向/回环时一定会穿框），所以模板给的是
`EDGES = [(起点, 终点, 路径点列表, 标签, 标签位置), ...]`，改的时候只动坐标。

改哪里：STATES 的 (x, y) 与 EDGES 的路径点。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, edge_label, frame, footnote, svg_close, svg_open,  # noqa: E402
                         text)

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()
CARD = C['card']

W, H = 1620, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '状态机示例'
SUBTITLE = '节点=状态，边=触发条件；斜向/回环的边显式给折点，避免穿框'
NOTE = '说明：节点 ≤ 8 个；斜向/回环的边用折点绕开方块，标签放在折线中段。'
NW, NH = 210, 78

# 节点：id -> (x, y, 标题, 颜色)
STATES = {
    'start': (80, 330, '开始', C['grey']),
    'route': (330, 330, '产品识别', C['blue']),
    'retrieve': (700, 190, '检索知识库', C['blue']),
    'answer': (1060, 190, '生成答案', C['green']),
    'fallback': (700, 480, '走兜底（深搜）', C['orange']),
    'timeout': (1060, 480, '兜底超时', C['red']),
    'fixed': (1330, 480, '固定话术', C['red']),
}

# 边：(起点, 终点, 完整路径点列表（含起止点）, 标签, (标签x, 标签y))
# 路径点为空时自动走"左侧节点右边中点 → 右侧节点左边中点"的直线；
# 斜向/回环/上下走的边，把完整折点写出来（第一个点是起点，最后一个是终点）。
EDGES = [
    ('start', 'route', [], '用户提问', (250, 358)),
    ('route', 'retrieve', [(540, 369), (620, 369), (620, 229), (694, 229)], '识别成功', (642, 262)),
    ('route', 'fallback', [(540, 369), (620, 369), (620, 519), (694, 519)], '识别失败', (642, 492)),
    ('retrieve', 'answer', [], '命中', (985, 218)),
    ('retrieve', 'fallback', [(805, 268), (805, 474)], '未命中', (848, 372)),
    ('fallback', 'timeout', [], '120s 超时', (985, 498)),
    ('timeout', 'fixed', [], '无答案', (1255, 498)),
]


def edge_path(a, b, points):
    if not points:
        ax, ay, _, _ = STATES[a]
        bx, by, _, _ = STATES[b]
        x1, y1 = ax + NW, ay + NH / 2
        x2, y2 = bx, by + NH / 2
        pts = [(x1, y1), (x2, y2)]
    else:
        pts = points
    d = ' '.join(('M' if i == 0 else 'L') + f'{x:.0f},{y:.0f}' for i, (x, y) in enumerate(pts))
    return f'<path d="{d}" fill="none" stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arrow)"/>\n'


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    for _, (x, y, title, color) in STATES.items():
        s += (f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="10" fill="{CARD}" '
              f'stroke="{color}" stroke-width="1.8"/>\n')
        s += text(x + NW / 2, y + NH / 2 + 6, title, 15.5, C['dark'], 'bold')

    for a, b, points, label, (lx, ly) in EDGES:
        s += edge_path(a, b, points)
        s += edge_label(lx, ly, label, 12)

    s += footnote(NOTE, W, H)
    s += svg_close()
    return s


if __name__ == '__main__':
    from render_svg import render
    from diagram_lib import theme_from_argv
    theme, _ = theme_from_argv()
    stem = os.path.splitext(os.path.basename(__file__))[0]
    suffix = '' if theme == 'blue' else f'-{theme}'
    out = os.path.join(HERE, f'{stem}{suffix}.svg')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(build())
    render(out, out.replace('.svg', '.png'))
