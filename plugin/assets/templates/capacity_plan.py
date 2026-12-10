# -*- coding: utf-8 -*-
"""模板 62：容量规划曲线（可承载 QPS × 月成本，带当前峰值与推荐档位）。

和 capacity_gauge 的区别：水位图只告诉你"现在到哪了"，这张图回答
"再涨到多少该加机器、加几个、每个月多花多少钱"——扩容决策真正要看的东西。

改哪里：
* PLAN：每一档 [(节点数, 可承载 QPS, 月成本元), ...]，按节点数递增
* NOW_QPS：当前峰值 QPS（画成竖线，也是"余量"的基准）
* SLO_QPS：单节点安全承载（按压测结果填，不要用理论值）
* MARGIN：建议保留的余量比例（下面是"推荐档位"的判定依据）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, axis_scale, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W = 1500

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '容量规划曲线示例'
NOTE = '说明：数值为示例；单节点安全承载必须来自压测，不要用理论 QPS。横轴是"可承载"而不是"当前流量"，因为扩容决策买的是上限。'

NOW_QPS = 1800
SLO_QPS = 900
MARGIN = 0.3

# (节点数, 可承载 QPS, 月成本元)
PLAN = [
    (2, 1800, 9600),
    (3, 2700, 14400),
    (4, 3600, 19200),
    (6, 5400, 28800),
]

PLOT_L, PLOT_R = 165, 990
PLOT_T, PLOT_B = 265, 600
ROW_H = 46


def build() -> str:
    # 尺寸全部按数据推导（SKILL.md 布局硬规则第 0 条）
    _q_top, q_step = axis_scale(max(q for _n, q, _c in PLAN) * 1.08)
    qps_max = _q_top
    cost_top, cost_step = axis_scale(max(c for _n, _q, c in PLAN) / 1000 * 1.15)

    table_top = PLOT_T + 4
    table_bottom = table_top + len(PLAN) * ROW_H
    H = max(PLOT_B, table_bottom) + 170

    def xpos(qps: float) -> float:
        return PLOT_L + qps / qps_max * (PLOT_R - PLOT_L)

    def ypos(cost_k: float) -> float:
        return PLOT_B - cost_k / cost_top * (PLOT_B - PLOT_T)

    s = svg_open(W, H)
    s += frame(W, TITLE,
               f'横轴是能扛多少 QPS、纵轴是月成本；竖线是当前峰值，推荐档位按留 {int(MARGIN * 100)}% 余量取')

    # 纵轴：月成本（千元）
    steps = int(cost_top // cost_step) if cost_step else 0
    for i in range(steps + 1):
        cost_k = cost_step * i
        y = ypos(cost_k)
        s += (f'<line x1="{PLOT_L}" y1="{y:.0f}" x2="{PLOT_R}" y2="{y:.0f}" '
              f'stroke="{C["line"]}" stroke-width="1" stroke-dasharray="3 5"/>\n')
        s += text(PLOT_L - 14, y + 4, f'{cost_k:g}', 11, C['grey'], 'normal', 'end')
    s += text(PLOT_L - 14, PLOT_T - 20, '月成本（千元）', 11.5, C['grey'], 'bold', 'end')

    # 横轴刻度
    for i in range(int(qps_max // q_step) + 1):
        q = q_step * i
        s += text(xpos(q), PLOT_B + 22, f'{q}', 10.5, C['grey'], 'normal', 'middle')
    s += text((PLOT_L + PLOT_R) / 2, PLOT_B + 46, '可承载 QPS', 11.5, C['grey'])

    # 推荐档位：第一个满足 峰值 ×(1+余量) 的方案
    need_qps = NOW_QPS * (1 + MARGIN)
    best = next((p for p in PLAN if p[1] >= need_qps), PLAN[-1])

    # 折线
    pts = ' '.join(f'{xpos(q):.1f},{ypos(c / 1000):.1f}' for _n, q, c in PLAN)
    s += f'<polyline points="{pts}" fill="none" stroke="{C["blue"]}" stroke-width="2.4"/>\n'

    for nodes, qps, cost in PLAN:
        x, y = xpos(qps), ypos(cost / 1000)
        chosen = (nodes, qps, cost) == best
        color = C['green'] if chosen else C['blue']
        s += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{7 if chosen else 6}" '
              f'fill="{C["card"] if not chosen else C["green"]}" stroke="{color}" stroke-width="2.2"/>\n')
        # 贴峰值竖线的点，标签放左侧，避免压线（linter 的"文字压线"就是抓这个）
        near_peak = abs(x - xpos(NOW_QPS)) < 90
        anchor = 'end' if near_peak else 'middle'
        dx = -12 if near_peak else 0
        s += text(x + dx, y - 18, f'{nodes} 节点', 11.5, color, 'bold', anchor)
        s += text(x + dx, y + 26, f'¥{cost / 1000:.1f}k', 10.5, C['grey'], 'normal', anchor)

    # 当前峰值竖线
    nx = xpos(NOW_QPS)
    s += (f'<line x1="{nx:.0f}" y1="{PLOT_T - 12}" x2="{nx:.0f}" y2="{PLOT_B + 4}" '
          f'stroke="{C["orange"]}" stroke-width="1.8" stroke-dasharray="6 4"/>\n')
    s += rect(nx - 62, PLOT_T - 42, 124, 26, C['orange_soft'], C['orange'], rx=6, sw=1.2)
    s += text(nx, PLOT_T - 24, f'当前峰值 {NOW_QPS}', 11, C['orange'], 'bold')

    # 右侧方案表
    tx = 1050
    heads = (('节点', 0), ('可承载', 72), ('余量', 184), ('月成本', 262))
    for label, dx in heads:
        s += text(tx + dx, table_top - 12, label, 11, C['grey'], 'bold', 'start')

    for i, (nodes, qps, cost) in enumerate(PLAN):
        y = table_top + i * ROW_H
        headroom = qps / NOW_QPS - 1
        if headroom < 0.1:
            tint, ink, tag = C['red_soft'], C['red'], '无余量'
        elif headroom < MARGIN:
            tint, ink, tag = C['orange_soft'], C['orange'], f'{headroom * 100:.0f}%'
        else:
            tint, ink, tag = C['green_soft'], C['green'], f'{headroom * 100:.0f}%'
        chosen = (nodes, qps, cost) == best
        s += rect(tx - 12, y, W - tx - 28, ROW_H - 8, tint,
                  C['green'] if chosen else C['line'], rx=6, sw=1.8 if chosen else 1.2)
        s += text(tx, y + 24, f'{nodes}', 13, C['dark'], 'bold', 'start')
        s += text(tx + 72, y + 24, f'{qps}', 12, C['grey'], 'normal', 'start')
        s += text(tx + 184, y + 24, tag, 12, ink, 'bold', 'start')
        s += text(tx + 262, y + 24, f'¥{cost:,}', 12, C['grey'], 'normal', 'start')
        if chosen:
            s += text(W - 44, y + 24, '推荐', 11, C['green'], 'bold', 'end')

    # 结论
    cy = table_bottom + 22
    s += rect(tx - 12, cy, W - tx - 28, 118, C['lighter'], C['blue'], rx=8, sw=1.4)
    s += text(tx + 4, cy + 30,
              f'峰值 {NOW_QPS} × (1+{int(MARGIN * 100)}%) = {need_qps:.0f} QPS → 推荐 {best[0]} 节点',
              12.5, C['blue'], 'bold', 'start')
    s += text(tx + 4, cy + 58,
              f'月成本 ¥{best[2]:,}，比只满足峰值多花 ¥{best[2] - PLAN[0][2]:,}；'
              f'余量 {best[1] / NOW_QPS - 1:.0%}。', 11.5, C['grey'], 'normal', 'start')
    s += text(tx + 4, cy + 82,
              f'注意：{PLAN[0][0]} 节点刚好卡在 {PLAN[0][1]} QPS——峰值再涨一点就是事故。',
              11.5, C['red'], 'normal', 'start')
    s += text(tx + 4, cy + 104,
              '成本随节点数近似线性，所以决策看的是"余量够不够"，不是"单价便宜"。',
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
