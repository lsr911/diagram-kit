# -*- coding: utf-8 -*-
"""模板 21：组件依赖图（服务/模块之间的调用与依赖强弱）。

改哪里：NODES = [(名称, 副标题, x, y, 颜色), ...]；EDGES = [(起点索引, 终点索引, '标注', 'solid'|'dashed'), ...]
坐标用绝对像素，改节点位置直接改 x/y。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, edge_label, frame, footnote, svg_close, svg_open, text,
                         theme_from_argv)  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 780

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '组件依赖图示例'
SUBTITLE = '节点是服务、箭头是调用方向；实线=强依赖（同步），虚线=弱依赖（异步/可选）'
NOTE = '说明：节点 ≤ 8；只画跨服务的依赖，服务内部模块调用省略；环路是重点治理对象。'
NW, NH = 208, 76
NODES = [
    ('Web 前端', '静态资源 + BFF', 120, 200, C['blue']),
    ('API 网关', '鉴权 / 限流', 430, 200, C['blue']),
    ('问答服务', '核心编排', 760, 200, C['green']),
    ('评测服务', '跑批 / 归因', 760, 420, C['green']),
    ('知识库', '向量 + 全文', 1100, 200, C['orange']),
    ('消息队列', '异步削峰', 430, 420, C['grey']),
    ('监控告警', '指标 / 日志', 1100, 420, C['grey']),
]
EDGES = [
    (0, 1, 'HTTPS', 'solid'),
    (1, 2, 'RPC', 'solid'),
    (2, 4, '检索', 'solid'),
    (2, 5, '投递任务', 'dashed'),
    (3, 5, '消费', 'dashed'),
    (3, 4, '回写样本', 'solid'),
    (2, 6, '', 'dashed', 1012),
    (3, 6, '上报', 'dashed'),
]


def center(i):
    _, _, x, y, _ = NODES[i]
    return x + NW / 2, y + NH / 2


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    # 先画线，后画块，避免线压住文字
    for edge in EDGES:
        a, b, label, style = edge[:4]
        corridor_x = edge[4] if len(edge) > 4 else None
        xa, ya = NODES[a][2], NODES[a][3]
        xb, yb = NODES[b][2], NODES[b][3]
        if abs(xa - xb) < 5:            # 同列上下
            x = xa + NW / 2
            y1, y2 = (ya + NH, yb) if yb > ya else (ya, yb + NH)
            dash = ' stroke-dasharray="6 5"' if style == 'dashed' else ''
            s += (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{C["blue"]}" '
                  f'stroke-width="1.8" marker-end="url(#arrow)"{dash}/>\n')
            if label:
                s += edge_label(x - 16, (y1 + y2) / 2 + 4, label, 11, anchor='end')
        elif abs(ya - yb) < 5:          # 同一行左右
            y = ya + NH / 2
            x1, x2 = (xa + NW, xb) if xb > xa else (xa, xb + NW)
            dash = ' stroke-dasharray="6 5"' if style == 'dashed' else ''
            s += (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{C["blue"]}" '
                  f'stroke-width="1.8" marker-end="url(#arrow)"{dash}/>\n')
            if label:
                s += edge_label((x1 + x2) / 2, y - 26, label, 11)
        else:                            # 斜向：折线绕行
            x1 = xa + NW if xb > xa else xa
            x2 = xb if xb > xa else xb + NW
            y1 = ya + NH / 2
            y2 = yb + NH / 2
            corner = corridor_x if corridor_x is not None else x1 + (x2 - x1) * 0.5
            dash = ' stroke-dasharray="6 5"' if style == 'dashed' else ''
            s += (f'<path d="M{x1},{y1} L{corner},{y1} L{corner},{y2} L{x2},{y2}" fill="none" '
                  f'stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arrow)"{dash}/>\n')
            if label:
                s += edge_label(corner + 18, (y1 + y2) / 2 + 14, label, 11, anchor='start')

    for name, sub, x, y, color in NODES:
        s += (f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="10" fill="{CARD}" '
              f'stroke="{color}" stroke-width="1.8"/>\n')
        s += text(x + NW / 2, y + 32, name, 14.5, C['dark'], 'bold')
        s += text(x + NW / 2, y + 56, sub, 11.5, C['grey'])

    # 图例
    s += f'<line x1="120" y1="640" x2="180" y2="640" stroke="{C["blue"]}" stroke-width="2"/>\n'
    s += text(190, 645, '强依赖（同步调用）', 12.5, C['dark'], 'normal', 'start')
    s += (f'<line x1="380" y1="640" x2="440" y2="640" stroke="{C["blue"]}" stroke-width="2" '
          f'stroke-dasharray="6 5"/>\n')
    s += text(450, 645, '弱依赖（异步 / 可选）', 12.5, C['dark'], 'normal', 'start')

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
