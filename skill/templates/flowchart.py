# -*- coding: utf-8 -*-
"""模板 41：通用流程图（判定分支）。

改哪里：
* NODES 里每行一个节点：(id, 标题, 副标题, x, y, 宽, 高, 样式)
  样式：start / end（起止胶囊）、proc（处理步骤）、ok（正向分支）、risk（异常分支）
* EDGES 里每行一条连线：(起点 id, 终点 id, [(折点 x, y), ...], 标签, (标签 x, y))
  折点必须正交：先横后竖或先竖后横，两个坐标都写清楚，避免斜穿方框
* 判定菱形在 DIAMOND 里改中心点与半径
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, arrow, box, edge_label, footnote, frame, path,  # noqa: E402
                         svg_close, svg_open, text)

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1500, 900

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '通用流程图示例'
SUBTITLE = '主干竖直、分支左右分开；判定用菱形，连线一律正交折线'
NOTE = '说明：节点 6 个 + 判定 1 个；分支标签写在折线中段上方，回环/异常走画布外侧。'

# 节点：id -> (标题, 副标题, x, y, 宽, 高, 样式)
NODES = {
    'start': ('收到客服工单', '渠道：在线 / 电话', 610, 110, 280, 54, 'start'),
    'triage': ('自动归类与摘要', '意图 · 产品线 · 一句话摘要', 610, 206, 280, 86, 'proc'),
    'ok': ('直接生成答复草稿', '引用知识库原文片段', 170, 556, 300, 90, 'ok'),
    'risk': ('转人工补充资料', '挂起工单并通知坐席', 1030, 556, 300, 90, 'risk'),
    'qa': ('统一合规质检', '敏感词 · 引用可追溯', 610, 672, 280, 86, 'proc'),
    'end': ('回复客户', '留痕进工单系统', 610, 794, 280, 54, 'end'),
}

# 判定菱形：中心点 + 半宽 / 半高
DIAMOND = (750, 404, 160, 78)
DECISION = ('命中知识库？', '相似度 ≥ 0.85')

# 连线：(from, to, 折点, 标签, 标签位置)
EDGES = [
    ('start', 'triage', [], None, None),
    ('triage', 'diamond', [], None, None),
    ('diamond', 'ok', [(320, 404), (320, 556)], '命中', (455, 392)),
    ('diamond', 'risk', [(1180, 404), (1180, 556)], '未命中', (1045, 392)),
    ('ok', 'qa', [(320, 714), (610, 714)], None, None),
    ('risk', 'qa', [(1180, 714), (890, 714)], None, None),
    ('qa', 'end', [], None, None),
]

STYLE = {
    'start': (C['green'], C['green_soft']),
    'end': (C['green'], C['green_soft']),
    'proc': (C['blue'], C['light']),
    'ok': (C['green'], C['green_soft']),
    'risk': (C['orange'], C['orange_soft']),
}


def attachment(node_id, side):
    """连线端点：节点四边中点；判定菱形取四个顶点。"""
    if node_id == 'diamond':
        cx, cy, hw, hh = DIAMOND
        return {'top': (cx, cy - hh), 'bottom': (cx, cy + hh),
                'left': (cx - hw, cy), 'right': (cx + hw, cy)}[side]
    _title, _sub, x, y, w, h, _kind = NODES[node_id]
    return {'top': (x + w / 2, y), 'bottom': (x + w / 2, y + h),
            'left': (x, y + h / 2), 'right': (x + w, y + h / 2)}[side]


def draw_edge(a, b, via, label, lpos) -> str:
    """正交连线：箭头颜色由 diagram_lib.marker_for() 按线色自动匹配。"""
    if a == 'diamond':
        start = attachment('diamond', 'left' if b == 'ok' else 'right')
        color = C['green'] if b == 'ok' else C['orange']
    else:
        start = attachment(a, 'bottom')
        color = C['blue']

    pts = [start, *via] if via else [start, attachment(b, 'top')]
    out = ''
    if len(pts) == 2:
        out += arrow(pts[0][0], pts[0][1], pts[1][0], pts[1][1], color)
    else:
        d = ' '.join(('M' if i == 0 else 'L') + f'{x:.0f},{y:.0f}'
                     for i, (x, y) in enumerate(pts))
        out += path(d, color, width=1.8, dash=None)   # None = 实线
    if label and lpos:
        out += edge_label(lpos[0], lpos[1], label, 12, C['grey'])
    return out


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    # 先画连线，再画节点：节点压住线头更干净
    for a, b, via, label, lpos in EDGES:
        s += draw_edge(a, b, via, label, lpos)

    for node_id, (title, sub, x, y, w, h, kind) in NODES.items():
        stroke, fill = STYLE[kind]
        if kind in ('start', 'end'):
            s += box(x, y, w, h, title, None, fill, stroke, size=16, rx=h / 2)
        else:
            s += box(x, y, w, h, title, sub, fill, stroke, size=15.5, sub_size=11.5)

    cx, cy, hw, hh = DIAMOND
    pts = f'{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}'
    s += (f'<polygon points="{pts}" fill="{C["light"]}" stroke="{C["blue"]}" '
          f'stroke-width="1.8"/>\n')
    s += text(cx, cy - 4, DECISION[0], 15.5, C['dark'], 'bold')
    s += text(cx, cy + 19, DECISION[1], 11.5, C['grey'])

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
