# -*- coding: utf-8 -*-
"""模板 42：帕累托图（降序柱 + 累计占比线）。

改哪里：CAUSES 里每行一个原因（数量会自动降序排列，并重算累计占比）；
VITAL 是"关键少数"的累计阈值（默认 80%，柱子上色与虚线都跟它走）。
左轴上限由数据自动取整，不用手调。
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, edge_label, footnote, frame, legend, rect,  # noqa: E402
                         svg_close, svg_open, text)

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1500, 820

# 原始数据：原因 -> 缺陷数（不必有序，脚本会降序并算累计占比）
CAUSES = [('产品未识别', 38), ('语料缺失', 27), ('检索超时', 15),
          ('评分口径', 9), ('多轮丢上下文', 6), ('其他', 5)]

PLOT_L, PLOT_R = 150, 1210
BASELINE, TOP = 640, 180
VITAL = 80          # 累计到多少算“关键少数”


def axis_scale(max_value: float) -> tuple[int, int]:
    """左轴上限与刻度步长：按 1/2/2.5/5 档取整，刻度落在 3~5 个且上限包住最大值。

    全程用 int 返回：range() 只吃整数，数据写成浮点（38.5）时也不能崩。
    """
    max_value = float(max_value)
    if max_value <= 0:
        return 10, 5
    raw = max_value / 4.0
    mag = 10 ** math.floor(math.log10(raw))
    step = None
    for mult in (1, 2, 2.5, 5, 10):
        if mult * mag >= raw:
            step = mult * mag
            break
    step = max(1, int(step or mag))
    top = -(-max_value // step) * step          # 向上取整到 step 的整数倍
    return max(int(top), step), step


def prepare(causes):
    """由原始数据推出去重后的行、合计、累计占比与轴刻度（build 内调用，便于改数/测试）。"""
    rows = sorted(causes, key=lambda r: -r[1])
    total = sum(v for _, v in rows)
    if not rows or total <= 0:
        raise SystemExit('CAUSES 不能为空，且数量之和必须大于 0')
    cum, acc = [], 0
    for _name, v in rows:
        acc += v
        cum.append(acc / total * 100)
    axis_max, axis_step = axis_scale(max(v for _, v in rows))
    return rows, total, cum, axis_max, axis_step


def y_pct(p: float) -> float:
    return BASELINE - p / 100 * (BASELINE - TOP)


def vital_summary(cum) -> str:
    """前几类能覆盖到 VITAL% —— 第一类就超过阈值时不能只说"前 0 类"。"""
    covered = [c for c in cum if c <= VITAL]
    if not covered:
        return f'第一类就占 {cum[0]:.0f}%，直接攻它'
    return f'前 {len(covered)} 类累计到 {covered[-1]:.0f}%，优先治理'


def build() -> str:
    rows, total, cum, axis_max, axis_step = prepare(CAUSES)

    def y_count(v: float) -> float:
        return BASELINE - v / axis_max * (BASELINE - TOP)

    s = svg_open(W, H)
    s += frame(W, '帕累托图示例', '柱按缺陷数降序，折线是累计占比；前几类到 80% 就是该先动手的地方')

    # 左轴 + 网格 + 刻度
    s += f'<line x1="{PLOT_L}" y1="{TOP}" x2="{PLOT_L}" y2="{BASELINE}" stroke="{C["line"]}" stroke-width="1.4"/>\n'
    s += f'<line x1="{PLOT_L}" y1="{BASELINE}" x2="{PLOT_R}" y2="{BASELINE}" stroke="{C["line"]}" stroke-width="1.4"/>\n'
    for v in range(0, axis_max + 1, axis_step):
        y = y_count(v)
        s += f'<line x1="{PLOT_L}" y1="{y:.1f}" x2="{PLOT_R}" y2="{y:.1f}" stroke="{C["line"]}" stroke-width="1"/>\n'
        s += text(PLOT_L - 14, y + 4, f'{v:g}', 12.5, C['grey'], 'normal', 'end')

    # 右轴：累计占比
    for p in (0, 25, 50, 75, 100):
        s += text(PLOT_R + 18, y_pct(p) + 4, f'{p}%', 12, C['grey'], 'normal', 'start')

    # VITAL% 参考线
    y_ref = y_pct(VITAL)
    s += (f'<line x1="{PLOT_L}" y1="{y_ref:.1f}" x2="{PLOT_R}" y2="{y_ref:.1f}" '
          f'stroke="{C["orange"]}" stroke-width="1.4" stroke-dasharray="6 5"/>\n')
    s += text(PLOT_R - 6, y_ref - 10, f'{VITAL}% 关键少数线', 12, C['orange'], 'bold', 'end')

    n = len(rows)
    slot = (PLOT_R - PLOT_L) / n
    bar_w = 96
    centers = []
    for i, (name, v) in enumerate(rows):
        cx = PLOT_L + slot * i + slot / 2
        centers.append(cx)
        x = cx - bar_w / 2
        y = y_count(v)
        fill = C['blue'] if cum[i] <= VITAL else C['base_bar']
        s += rect(x, y, bar_w, BASELINE - y, fill, C['blue'], rx=4, sw=1.2)
        s += text(cx, y - 12, f'{v:g}', 13, C['dark'], 'bold')
        s += text(cx, BASELINE + 28, name, 12.5, C['dark'], 'bold')

    # 累计占比折线
    pts = [(centers[i], y_pct(cum[i])) for i in range(n)]
    d = ' '.join(('M' if i == 0 else 'L') + f'{x:.1f},{y:.1f}' for i, (x, y) in enumerate(pts))
    s += (f'<path d="{d}" fill="none" stroke="{C["green"]}" stroke-width="2.2" '
          f'stroke-linejoin="round"/>\n')
    for i, ((name, v), (x, y)) in enumerate(zip(rows, pts)):
        s += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="{C["bg"]}" '
              f'stroke="{C["green"]}" stroke-width="2"/>\n')
        # 早期几档累计点会落在柱子内部/紧贴柱顶数值，用 edge_label 铺底衬，
        # 并在与柱顶数值重叠时改到点的右侧，避免"27"和"65%"叠在一起。
        bar_label_y = y_count(v) - 12
        if abs((y - 14) - bar_label_y) < 22:
            s += edge_label(x + 14, y + 4, f'{cum[i]:.0f}%', 11.5, C['green'], anchor='start')
        else:
            s += edge_label(x, y - 14, f'{cum[i]:.0f}%', 11.5, C['green'])

    s += legend(900, 132, [('缺陷数（左轴）', C['blue']), ('累计占比（右轴）', C['green'])],
                gap=190, size=12.5)

    s += footnote(f'说明：共 {total} 条问题，按原因降序；{vital_summary(cum)}。', W, H)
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
