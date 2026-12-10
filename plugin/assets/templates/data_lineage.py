# -*- coding: utf-8 -*-
"""模板 56：数据血缘（源表 → 加工 → 指标，含影响面标注）。

讲清"这个指标是从哪几张表算出来的""改这张表会炸哪些看板"。
和 sankey 的区别：sankey 画流量大小，血缘画的是**依赖关系与层级**，
重点是那条"影响面"链路，而不是宽度。

改哪里：
* LAYERS：从左到右每一层 [(层名, [节点...]), ...]
* EDGES：[(源层序号, 源节点序号, 目标层序号, 目标节点序号), ...]
* IMPACT：受影响的节点下标集合（会被标成红色并连成一条醒目链路）
* ROOT：本次改动的源头名（写在底部结论卡里，换场景时一起改）
"""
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
TITLE = '数据血缘示例'
SUBTITLE = '改上游一张表，右边哪些看板会跟着变？红色链路就是影响面'
NOTE = '说明：节点名用真实表名更省沟通成本；红色只画"本次改动"的那条链路，其余保持灰线，避免整张图都在喊。'

# 每层：层名 + 节点（第一个是"源头"，如改了它，右边的红色链路都会受影响）
LAYERS = [
    ('源系统', ['订单库 ods_order', '用户库 ods_user']),
    ('明细层', ['dwd_order_detail', 'dwd_user_profile']),
    ('汇总层', ['dws_user_gmv', 'dws_channel_daily']),
    ('应用层', ['看板：用户价值分层', '报表：渠道日报', '接口：推荐特征']),
]

# 层内节点 → 层内节点 的连线
EDGES = [
    (0, 0, 1, 0),   # 订单库 → 订单明细
    (0, 1, 1, 1),   # 用户库 → 用户画像
    (1, 0, 2, 0),   # 订单明细 → 用户 GMV
    (1, 1, 2, 0),   # 用户画像 → 用户 GMV
    (1, 0, 2, 1),   # 订单明细 → 渠道每日
    (2, 0, 3, 0),   # 用户 GMV → 用户价值看板
    (2, 0, 3, 2),   # 用户 GMV → 推荐特征
    (2, 1, 3, 1),   # 渠道每日 → 渠道日报
]

# 改 ROOT 会波及的节点：(层, 下标)
IMPACT = {(0, 0), (1, 0), (2, 0), (2, 1), (3, 0), (3, 1), (3, 2)}
ROOT = 'ods_order'

NODE_W, NODE_H = 268, 62
COL_GAP = 96
X0 = 70
Y_TOP = 220
ROW_GAP = 26

# 行数按"节点最多的那一列"推导：加一层节点是页面变高，不是压出画布
MAX_ROWS = max(len(nodes) for _layer, nodes in LAYERS)
BLOCK_BOTTOM = Y_TOP + MAX_ROWS * NODE_H + (MAX_ROWS - 1) * ROW_GAP
H = BLOCK_BOTTOM + 214


def node_rect(col: int, idx: int) -> tuple[float, float]:
    """每列都从同一高度起排（顶部对齐）：血缘图重在追溯，列起点一致才好扫读。"""
    return X0 + col * (NODE_W + COL_GAP), Y_TOP + idx * (NODE_H + ROW_GAP)


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    # 层标题：紧贴本列的块顶，不画多余的竖线
    for col, (layer, _nodes) in enumerate(LAYERS):
        x, _ = node_rect(col, 0)
        s += text(x + NODE_W / 2, Y_TOP - 26, layer, 13, C['grey'], 'bold')

    # 先画连线（在节点下面一层）
    for c0, i0, c1, i1 in EDGES:
        x0, y0 = node_rect(c0, i0)
        x1, y1 = node_rect(c1, i1)
        hit = (c0, i0) in IMPACT and (c1, i1) in IMPACT
        color = C['red'] if hit else C['line']
        width = 2.0 if hit else 1.4
        sx, sy = x0 + NODE_W, y0 + NODE_H / 2
        ex, ey = x1, y1 + NODE_H / 2
        mid = (sx + ex) / 2
        s += (f'<path d="M{sx:.0f},{sy:.0f} L{mid:.0f},{sy:.0f} L{mid:.0f},{ey:.0f} '
              f'L{ex:.0f},{ey:.0f}" fill="none" stroke="{color}" stroke-width="{width}" '
              f'marker-end="url(#{"arrowR" if hit else "arrow"})"/>\n')

    # 节点
    for col, (_layer, nodes) in enumerate(LAYERS):
        for idx, name in enumerate(nodes):
            x, y = node_rect(col, idx)
            hit = (col, idx) in IMPACT
            stroke = C['red'] if hit else C['blue']
            fill = C['red_soft'] if hit else C['card']
            s += rect(x, y, NODE_W, NODE_H, fill, stroke, rx=8, sw=1.8)
            # 影响面节点写两行：名字 + 表名/说明
            s += text(x + 18, y + 26, name, 13, C['red'] if hit else C['dark'], 'bold', 'start')
            s += text(x + 18, y + 46, '受影响' if hit else '正常链路', 10.5,
                      C['red'] if hit else C['grey'], 'normal', 'start')

    # 影响面说明：张数从 IMPACT 数出来，避免手写的数字与图不符
    tables = sum(1 for col, _i in IMPACT if col in (1, 2))
    apps = sum(1 for col, _i in IMPACT if col == 3)
    block_bottom = Y_TOP + 4 * NODE_H + 3 * ROW_GAP
    cy = BLOCK_BOTTOM + 40
    s += rect(X0, cy, 620, 62, C['red_soft'], C['red'], rx=8, sw=1.4)
    s += text(X0 + 20, cy + 26,
              f'改 {ROOT}：影响 {tables} 张明细/汇总表 + {apps} 个下游应用',
              12.5, C['red'], 'bold', 'start')
    s += text(X0 + 20, cy + 48,
              f'上线前先跑一遍这 {apps} 个应用的口径校验，再动上游字段。',
              11.5, C['grey'], 'normal', 'start')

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
