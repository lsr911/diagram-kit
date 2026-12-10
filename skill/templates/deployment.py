# -*- coding: utf-8 -*-
"""模板 18：部署拓扑图（分区 + 节点 + 网络链路）。

改哪里：ZONES=[(区名, x, y, w, h, 颜色), ...]；NODES=[(区索引, 名称, 副标题, 颜色), ...]
LINKS=[(节点索引, 节点索引, '链路文字'), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1520, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '部署拓扑图示例'
SUBTITLE = '按网络分区摆放节点，标出实例数与关键链路；适合架构评审与容量评估'
NOTE = '说明：节点数 ≤ 10；只画关键链路，同区内部调用可省略；实例数与规格写进副标题。'
ZONES = [
    ('接入区（DMZ）', 80, 150, 400, 520, C['blue']),
    ('应用区', 520, 150, 470, 520, C['green']),
    ('数据区', 1030, 150, 410, 520, C['orange']),
]
NODES = [
    (0, 'LB / Nginx', '双活 · 4C8G ×2', C['blue']),
    (0, 'API 网关', '鉴权 / 限流', C['blue']),
    (1, '问答服务 ×3', '无状态 · 自动扩缩', C['green']),
    (1, '识别服务 ×2', '产品路由', C['green']),
    (1, '异步 Worker', '评测 / 归因', C['green']),
    (2, 'MySQL 主从', '会话与配置', C['orange']),
    (2, 'Redis 集群', '缓存 / 会话', C['orange']),
    (2, 'ES / 向量库', '知识检索', C['orange']),
]
LINKS = [(0, 1, 'HTTPS'), (1, 2, 'HTTP'), (2, 3, 'gRPC'),
         (2, 5, 'TCP'), (2, 6, 'TCP'), (2, 7, 'HTTP')]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    for name, x, y, w, h, color in ZONES:
        s += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{C["lighter"]}" '
              f'stroke="{color}" stroke-width="1.6" stroke-dasharray="7 5"/>\n')
        s += text(x + 20, y + 32, name, 15, color, 'bold', 'start')

    NW, NH = 250, 84
    pos = {}
    counts = {}
    for zi, name, sub, color in NODES:
        counts[zi] = counts.get(zi, 0) + 1
    filled = {}
    for zi, (_, x, y, w, h, _) in enumerate(ZONES):
        n = counts.get(zi, 0)
        gap = (h - 70 - n * NH) / max(n + 1, 1)
        filled[zi] = y + 56 + gap
    for i, (zi, name, sub, color) in enumerate(NODES):
        x0 = ZONES[zi][1] + (ZONES[zi][3] - NW) / 2
        y0 = filled[zi]
        filled[zi] += NH + 24
        pos[i] = (x0, y0)
        s += (f'<rect x="{x0}" y="{y0}" width="{NW}" height="{NH}" rx="9" fill="{CARD}" '
              f'stroke="{color}" stroke-width="1.8"/>\n')
        s += text(x0 + NW / 2, y0 + 34, name, 14.5, C['dark'], 'bold')
        s += text(x0 + NW / 2, y0 + 58, sub, 11.5, C['grey'])

    for k, (a, b, label) in enumerate(LINKS):
        xa, ya = pos[a]
        xb, yb = pos[b]
        if abs(xa - xb) < 5:
            # 同列：竖线连接上下两个节点
            down = yb > ya
            y1 = ya + NH if down else ya
            y2 = yb if down else yb + NH
            s += (f'<line x1="{xa + NW / 2}" y1="{y1}" x2="{xa + NW / 2}" y2="{y2}" '
                  f'stroke="{C["blue"]}" stroke-width="1.6" marker-end="url(#arrow)"/>\n')
            s += text(xa + NW / 2 + 14, (y1 + y2) / 2 + 4, label, 11, C['grey'], 'normal', 'start')
            continue

        to_right = xb > xa
        x1 = xa + NW if to_right else xa
        x2 = xb if to_right else xb + NW
        y1 = ya + NH * (0.28 + 0.22 * (k % 3))
        y2 = yb + NH / 2
        # 每条链路一个独立走廊，避免竖线段重叠
        corridor = (x1 + x2) / 2 + (k % 3 - 1) * 20
        tip = x2 - 6 if to_right else x2 + 6
        s += (f'<path d="M{x1},{y1} L{corridor},{y1} L{corridor},{y2} L{tip},{y2}" fill="none" '
              f'stroke="{C["blue"]}" stroke-width="1.6" marker-end="url(#arrow)"/>\n')
        s += text(x1 + (12 if to_right else -12), y1 - 8, label, 11, C['grey'],
                  'normal', 'start' if to_right else 'end')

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
