# -*- coding: utf-8 -*-
"""模板 54：延迟箱线图（P25/P50/P75/P95/P99 + SLO 线）。

柱状图只能表达"一个数"，而延迟是分布：中位数好看不代表尾延迟能看。
这张图横着排每个服务的分位箱，再用一条 SLO 竖线标出谁越界。

改哪里：
* ROWS：每行 (服务名, P25, P50, P75, P95, P99)，单位毫秒
* SLO：服务目标（毫秒）；越过它的行会标红
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, axis_scale, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W = 1400

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '延迟箱线图示例'
NOTE = '说明：数值为示例；箱体是 P25~P75、竖线是中位数、须到 P95、圆点是 P99。'
SLO = 2000                        # 毫秒

# (服务名, P25, P50, P75, P95, P99)
ROWS = [
    ('兜底服务', 40, 60, 90, 160, 240),
    ('重排服务', 80, 110, 150, 280, 520),
    ('检索服务', 120, 180, 260, 620, 1100),
    ('生成服务', 900, 1400, 2100, 3600, 5200),
]

LABEL_W = 180                     # 左侧服务名列
PLOT_X0 = 280
PLOT_W = 740                      # 绘图区宽度（右侧留数字列）
NUM_X = (1060, 1150, 1240)        # P50 / P95 / P99 数字列
Y0 = 210
ROW_H = 92
BOX_H = 30


def build() -> str:
    # 量程要同时包住最大 P99 与 SLO，否则 SLO 标尺会跑到画布外
    axis_max, tick_step = axis_scale(max(max(r[5] for r in ROWS) * 1.06, SLO * 1.1))
    ticks = axis_max // tick_step
    plot_h = len(ROWS) * ROW_H
    H = Y0 + plot_h + 190

    def xpos(value: float) -> float:
        return PLOT_X0 + value / axis_max * PLOT_W

    s = svg_open(W, H)
    s += frame(W, TITLE,
               f'横条是分位区间、竖线是 SLO={SLO} ms；柱状图只给一个数，看不出尾延迟')

    # 刻度与网格
    for i in range(ticks + 1):
        value = tick_step * i
        x = xpos(value)
        s += (f'<line x1="{x:.0f}" y1="{Y0 - 16}" x2="{x:.0f}" y2="{Y0 + plot_h}" '
              f'stroke="{C["line"]}" stroke-width="1" stroke-dasharray="3 5"/>\n')
        s += text(x, Y0 + plot_h + 26, f'{value / 1000:.1f}s' if value >= 1000 else f'{value:.0f}ms',
                  11, C['grey'], 'normal', 'middle')

    # 数字列表头
    for x, label in zip(NUM_X, ('P50', 'P95', 'P99')):
        s += text(x, Y0 - 26, label, 11.5, C['grey'], 'bold', 'start')

    for i, (name, p25, p50, p75, p95, p99) in enumerate(ROWS):
        cy = Y0 + i * ROW_H + ROW_H / 2
        breach = p75 > SLO
        color = C['red'] if breach else C['blue']
        s += text(PLOT_X0 - 28, cy - 2, name, 13.5, C['dark'], 'bold', 'end')
        s += text(PLOT_X0 - 28, cy + 18, '越过 SLO' if breach else '达标', 10.5,
                  color if breach else C['grey'], 'normal', 'end')

        # 须：P25 → P95
        s += (f'<line x1="{xpos(p25):.0f}" y1="{cy}" x2="{xpos(p95):.0f}" y2="{cy}" '
              f'stroke="{color}" stroke-width="1.6"/>\n')
        # 箱：P25 → P75
        s += (f'<rect x="{xpos(p25):.0f}" y="{cy - BOX_H / 2}" width="{xpos(p75) - xpos(p25):.0f}" '
              f'height="{BOX_H}" rx="4" fill="{color}" fill-opacity="0.18" '
              f'stroke="{color}" stroke-width="1.6"/>\n')
        # 中位线
        s += (f'<line x1="{xpos(p50):.0f}" y1="{cy - BOX_H / 2}" x2="{xpos(p50):.0f}" '
              f'y2="{cy + BOX_H / 2}" stroke="{color}" stroke-width="2.4"/>\n')
        # P99 圆点
        s += (f'<circle cx="{xpos(p99):.0f}" cy="{cy}" r="4.5" fill="{C["card"]}" '
              f'stroke="{color}" stroke-width="1.8"/>\n')

        # 数字列
        for x, value in zip(NUM_X, (p50, p95, p99)):
            s += text(x, cy + 5, f'{value}', 12.5,
                      color if breach else C['dark'], 'bold' if breach else 'normal', 'start')

    # SLO 竖线（画在盒子之上，标注在顶部）
    sx = xpos(SLO)
    s += (f'<line x1="{sx:.0f}" y1="{Y0 - 40}" x2="{sx:.0f}" y2="{Y0 + plot_h + 4}" '
          f'stroke="{C["orange"]}" stroke-width="1.8" stroke-dasharray="6 4"/>\n')
    s += rect(sx - 44, Y0 - 62, 88, 24, C['orange_soft'], C['orange'], rx=6, sw=1.2)
    s += text(sx, Y0 - 45, f'SLO {SLO}ms', 11, C['orange'], 'bold')

    # 判据
    ny = Y0 + plot_h + 58
    s += rect(60, ny, W - 120, 56, C['red_soft'], C['red'], rx=8, sw=1.2)
    s += text(84, ny + 24, '判据：P75 已经越过 SLO 的服务，说明不是"偶发长尾"，而是常态性超时——'
                           '先扩容或加缓存，而不是继续优化均值。', 12, C['red'], 'bold', 'start')
    s += text(84, ny + 44, '尾延迟（P99）与中位数（P50）差 5 倍以上时，优先查慢查询、冷缓存与重试风暴。',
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
