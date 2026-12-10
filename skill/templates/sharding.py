# -*- coding: utf-8 -*-
"""模板 61：一致性哈希环（节点定位 + 扩容只迁移 1/N）。

讲分库分表 / 缓存集群扩容时最需要的一张图：为什么加一个节点不用全量重刷。
左边是哈希环，右边是"加节点前后，同一个 key 落到哪个节点"的对照。

改哪里：
* NODES：环上的节点 [(名字, 角度, 颜色), ...]，角度 0~360，0 在 12 点方向
* KEYS：示例键 [(键名, 角度), ...]
* NEW_NODE：扩容新增的节点（名字, 角度）；设为 None 表示只画当前状态
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W = 1500

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '一致性哈希示例'
NOTE = '说明：角度为示例位置；真实实现每个物理节点会挂 100+ 个虚拟节点来均衡负载。'

NODES = [
    ('node-A', 20, C['blue']),
    ('node-B', 120, C['green']),
    ('node-C', 230, C['orange']),
    ('node-D', 320, C['grey']),
]

KEYS = [
    ('user:1024', 55),
    ('order:88', 96),
    ('doc:7f2a', 150),
    ('sess:9c', 205),
    ('cart:31', 262),
    ('cfg:main', 340),
]

NEW_NODE = ('node-E（新）', 160, C['red'])

CX, CY, R = 400, 400, 190
TABLE_X = 800
TABLE_Y = 240
ROW_STEP = 52

# 画布高度跟着"示例键行数"走：多写两个键是页面变高，不是把结论卡切掉
_TABLE_BOTTOM = TABLE_Y + 16 + len(KEYS) * ROW_STEP
H = max(CY + R + 120, _TABLE_BOTTOM + 18 + 96 + 70)


def polar(r: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg - 90)
    return CX + r * math.cos(a), CY + r * math.sin(a)


def owner(deg: float, nodes) -> str:
    """顺时针找到第一个角度 ≥ deg 的节点（哈希环的归属规则）。"""
    ring = sorted(nodes, key=lambda n: n[1])
    for name, ndeg, *_ in ring:
        if ndeg >= deg:
            return name
    return ring[0][0]


def build() -> str:
    ring_nodes = [(n, d) for n, d, _c in NODES]
    if NEW_NODE:
        ring_nodes = ring_nodes + [(NEW_NODE[0], NEW_NODE[1])]
    base_nodes = [(n, d) for n, d, _c in NODES]

    moved = sum(1 for _k, d in KEYS if owner(d, ring_nodes) != owner(d, base_nodes))

    s = svg_open(W, H)
    s += frame(W, TITLE,
               f'顺时针找第一个节点；加一个节点后，只有 {moved}/{len(KEYS)} 个示例键换了归属')

    # 环
    s += (f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" '
          f'stroke="{C["line"]}" stroke-width="1.6"/>\n')
    s += (f'<circle cx="{CX}" cy="{CY}" r="{R - 62}" fill="none" '
          f'stroke="{C["line"]}" stroke-width="1" stroke-dasharray="3 6"/>\n')

    # 顺时针方向提示
    ax, ay = polar(R - 31, 300)
    s += (f'<path d="M{ax:.0f},{ay:.0f} A{R - 31},{R - 31} 0 0 1 '
          f'{polar(R - 31, 330)[0]:.0f},{polar(R - 31, 330)[1]:.0f}" fill="none" '
          f'stroke="{C["grey"]}" stroke-width="1.4" marker-end="url(#arrow)"/>\n')
    lx, ly = polar(R - 52, 322)
    s += text(lx, ly, '顺时针', 10.5, C['grey'], 'normal', 'end')
    s += text(CX, CY - 6, '哈希环 0 ~ 2³²', 13, C['grey'], 'bold')
    s += text(CX, CY + 18, '顺时针归属', 11.5, C['grey'])

    # 节点
    for name, deg, color in NODES:
        x, y = polar(R, deg)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{color}" stroke="{C["card"]}" stroke-width="2"/>\n'
        lx, ly = polar(R + 30, deg)
        s += text(lx, ly + 4, name, 12, color, 'bold')

    # 新节点（虚线）
    if NEW_NODE:
        name, deg, color = NEW_NODE
        x, y = polar(R, deg)
        s += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{C["card"]}" '
              f'stroke="{color}" stroke-width="2.4" stroke-dasharray="3 3"/>\n')
        lx, ly = polar(R + 34, deg)
        s += text(lx, ly + 4, name, 12, color, 'bold')

    # 键
    for key, deg in KEYS:
        x, y = polar(R, deg)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4.5" fill="{C["dark"]}"/>\n'
        lx, ly = polar(R - 26, deg)
        s += text(lx, ly + 4, key, 10.5, C['grey'])

    # 右侧对照表
    s += text(TABLE_X, TABLE_Y - 26, '加节点前后：同一个键落到哪', 13.5, C['dark'], 'bold', 'start')
    heads = ('键', '当前归属', '扩容后', '是否迁移')
    cols = (TABLE_X, TABLE_X + 190, TABLE_X + 340, TABLE_X + 490)
    for h, x in zip(heads, cols):
        s += text(x, TABLE_Y, h, 11.5, C['grey'], 'bold', 'start')

    ry = TABLE_Y + 16
    for key, deg in KEYS:
        before = owner(deg, base_nodes)
        after = owner(deg, ring_nodes)
        changed = before != after
        s += rect(TABLE_X - 12, ry, 640, 44, C['red_soft'] if changed else C['card'],
                  C['red'] if changed else C['line'], rx=6, sw=1.2)
        s += text(cols[0], ry + 28, key, 12, C['dark'], 'normal', 'start')
        s += text(cols[1], ry + 28, before, 12, C['grey'], 'normal', 'start')
        s += text(cols[2], ry + 28, after, 12,
                  C['red'] if changed else C['grey'], 'bold' if changed else 'normal', 'start')
        s += text(cols[3], ry + 28, '迁移' if changed else '不动', 11.5,
                  C['red'] if changed else C['green'], 'bold', 'start')
        ry += ROW_STEP

    # 结论
    cy2 = ry + 18
    s += rect(TABLE_X - 12, cy2, 640, 96, C['lighter'], C['blue'], rx=8, sw=1.4)
    s += text(TABLE_X + 4, cy2 + 30, f'只有 {moved} 个键需要迁移，其余原地不动', 13, C['blue'], 'bold', 'start')
    s += text(TABLE_X + 4, cy2 + 56, f'理想情况下新增 1 个节点只迁移 1/{len(NODES) + 1} 的数据；'
                                     '这就是不用全量重刷的原因。', 11.5, C['grey'], 'normal', 'start')
    s += text(TABLE_X + 4, cy2 + 78, '代价：节点分布靠虚拟节点打散，否则容易倾斜。', 11.5, C['grey'], 'normal', 'start')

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
