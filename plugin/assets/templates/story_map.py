# -*- coding: utf-8 -*-
"""模板 59：用户故事地图（横轴旅程阶段 × 纵轴发布切片）。

和 user_journey 的区别：旅程图画"用户在每步的感受与痛点"，
故事地图画**我们打算分几次做完**——横轴是用户走过的阶段，纵轴是第 1 版 / 第 2 版。

改哪里：
* COLUMNS：每个旅程阶段 [(阶段名, [(切片序号, 任务名), ...]), ...]
* SLICES：切片的显示名与颜色（序号从 0 开始，0 通常是最小可用版本）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W = 1660

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '用户故事地图示例'
SUBTITLE = '横轴是用户走过的阶段，纵轴是分几次做完；同一列自上而下就是优先级'
NOTE = '说明：一条竖线 = 一个阶段要做的全部故事；一条横线 = 一次发布的范围。MVP 那条虚线以上必须是"能独立跑通的最小闭环"。'

SLICES = [
    ('第 1 版 · MVP', C['blue']),
    ('第 2 版', C['green']),
    ('后续', C['grey']),
]

# (阶段名, [(切片序号, 任务名), ...])
COLUMNS = [
    ('发现', [(0, '关键词搜索'), (0, '类目浏览'), (1, '筛选与排序'), (2, '个性化推荐')]),
    ('对比', [(0, '价格与库存'), (1, '参数并排'), (2, '历史价格曲线')]),
    ('下单', [(0, '加入购物车'), (0, '下单支付'), (1, '优惠券'), (2, '拼单')]),
    ('履约', [(1, '物流跟踪'), (2, '售后自助')]),
]

X0, Y0 = 70, 185
COL_W, GAP = 372, 22
CARD_H = 54
CARD_GAP = 12
BAND_PAD = 34
HEAD_H = 58


def build() -> str:
    bad = sorted({sl for _name, tasks in COLUMNS for sl, _t in tasks
                  if not 0 <= sl < len(SLICES)})
    if bad:
        raise ValueError(
            f'任务里的切片序号 {bad} 超出 SLICES 范围 0..{len(SLICES) - 1}；'
            '越界的任务会被静默丢掉，先补 SLICES 或改序号。')

    n = len(COLUMNS)
    # 每个切片带的高度 = 该带内最多的任务数
    band_counts = []
    for si in range(len(SLICES)):
        rows = max(sum(1 for s, _t in col[1] if s == si) for col in COLUMNS)
        band_counts.append(max(rows, 1))
    # 34 = 标签区（第一张卡片的起点）；14 = 底部留白
    band_h = [BAND_PAD + c * CARD_H + (c - 1) * CARD_GAP + 14 for c in band_counts]
    total_h = sum(band_h) + (len(SLICES) - 1) * 10
    H = Y0 + HEAD_H + 30 + total_h + 120

    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    # 阶段头（backbone）
    for i, (name, _tasks) in enumerate(COLUMNS):
        x = X0 + i * (COL_W + GAP)
        s += rect(x, Y0, COL_W, HEAD_H, C['blue'], C['blue'], rx=8, sw=0)
        s += text(x + COL_W / 2, Y0 + 36, name, 17, C['white'], 'bold')

    # 阶段之间的箭头
    for i in range(n - 1):
        ax = X0 + i * (COL_W + GAP) + COL_W + 2
        s += (f'<path d="M{ax},{Y0 + HEAD_H / 2} L{ax + GAP - 4},{Y0 + HEAD_H / 2}" '
              f'stroke="{C["grey"]}" stroke-width="1.6" marker-end="url(#arrow)"/>\n')

    # 切片带
    y = Y0 + HEAD_H + 30
    for si, (sname, scolor) in enumerate(SLICES):
        bh = band_h[si]
        # 带背景 + 左侧标签
        s += rect(X0 - 4, y - 8, n * (COL_W + GAP) - GAP + 8, bh, C['lighter'], C['line'], rx=10, sw=1)
        s += text(X0 + 8, y + 18, sname, 13, scolor, 'bold', 'start')

        for ci, (_cname, tasks) in enumerate(COLUMNS):
            in_band = [t for sl, t in tasks if sl == si]
            x = X0 + ci * (COL_W + GAP)
            cy = y + BAND_PAD
            for task in in_band:
                s += rect(x, cy, COL_W, CARD_H, C['card'], scolor, rx=8, sw=1.4)
                s += text(x + 18, cy + 33, task, 13, C['dark'], 'normal', 'start')
                cy += CARD_H + CARD_GAP
        y += bh + 10

    # 说明：把"最小可用"那条线标出来
    y_line = Y0 + HEAD_H + 30 + band_h[0] + 5
    band_right = X0 + n * (COL_W + GAP) - GAP + 4
    s += (f'<line x1="{X0 - 12}" y1="{y_line}" x2="{band_right}" y2="{y_line}" '
          f'stroke="{C["orange"]}" stroke-width="1.6" stroke-dasharray="8 5"/>\n')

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
