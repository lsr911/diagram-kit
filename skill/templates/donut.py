# -*- coding: utf-8 -*-
"""模板 55：环形图（占比 + 焦点段）。

表达"占多少"最朴素的一张图。为了避免常见的"六色饼图"问题，这里：
* 同色阶表达同类，只留**一个**语义焦点色标出要动手的那块；
* 中心放总量，比在每块上挤百分比更好读；
* 扇区超过 5 个、或占比差小于 5% 时，脚注直接给出替代图型。

改哪里：
* SEGMENTS：[(名称, 数值, 是否焦点), ...]，数值可以是百分比也可以是绝对数
* CENTER：中心的主数字与说明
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

W, H = 1200, 700

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '环形图示例'
SUBTITLE = '同色阶排同类、只留一个焦点色；扇区超过 5 个就该换树图或柱状'
NOTE = '说明：数值为示例；扇区 > 5 个改用 treemap，各段差距小时改用横向柱状——人眼比较长度比比较角度准。'

# (名称, 数值, 是否焦点) —— 顺序即绘制顺序，建议手动按大小排好
SEGMENTS = [
    ('长尾问题', 134, True),
    ('知识缺失', 83, False),
    ('检索不准', 58, False),
    ('生成质量', 29, False),
    ('其它', 16, False),
]

CENTER = ('320', '本月工单')
UNIT = '单'

CX, CY = 380, 400
R_OUT, R_IN = 190, 116
GAP_DEG = 0.8             # 扇区之间的缝
LEGEND_X = 690
LEGEND_Y0 = 268
LEGEND_STEP = 52


def polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    """0° 在 12 点方向，顺时针为正。"""
    a = math.radians(deg - 90)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def arc_path(a0: float, a1: float) -> str:
    large = 1 if (a1 - a0) > 180 else 0
    x0o, y0o = polar(CX, CY, R_OUT, a0)
    x1o, y1o = polar(CX, CY, R_OUT, a1)
    x1i, y1i = polar(CX, CY, R_IN, a1)
    x0i, y0i = polar(CX, CY, R_IN, a0)
    return (f'M{x0o:.1f},{y0o:.1f} A{R_OUT},{R_OUT} 0 {large} 1 {x1o:.1f},{y1o:.1f} '
            f'L{x1i:.1f},{y1i:.1f} A{R_IN},{R_IN} 0 {large} 0 {x0i:.1f},{y0i:.1f} Z')


def build() -> str:
    ramp_size = 5
    if len(SEGMENTS) > ramp_size + 1:
        raise ValueError(
            f'扇区 {len(SEGMENTS)} 个，超过色阶能区分的 {ramp_size + 1} 个（1 个焦点 + {ramp_size} 档同色）；'
            '再拆下去会出现两块同色——改用 treemap.py 或分组柱状。')

    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    total = sum(v for _n, v, _f in SEGMENTS) or 1
    # 非焦点段用同一蓝色的四档透明度，焦点段用语义色
    ramp = [0.92, 0.66, 0.46, 0.30, 0.20]

    angle = 0.0
    shade = 0
    legend = []
    for name, value, focus in SEGMENTS:
        span = value / total * 360
        a0, a1 = angle + GAP_DEG / 2, angle + span - GAP_DEG / 2
        if focus:
            fill, op = C['red'], 1.0
        else:
            fill = C['blue']
            op = ramp[min(shade, len(ramp) - 1)]
            shade += 1

        if a1 > a0:
            fill_attr = f'fill="{fill}"'
            if op < 1.0:
                fill_attr += f' fill-opacity="{op:g}"'
            s += (f'<path d="{arc_path(a0, a1)}" {fill_attr} '
                  f'stroke="{C["card"]}" stroke-width="2"/>\n')

        # 扇区够大就把百分比写在弧内；浅色扇区用深字，别用白字压浅蓝
        if span >= 30:
            mid = (a0 + a1) / 2
            lx, ly = polar(CX, CY, (R_OUT + R_IN) / 2, mid)
            color = C['white'] if op >= 0.6 else C['dark']
            s += text(lx, ly + 6, f'{value / total * 100:.0f}%', 15, color, 'bold')

        legend.append((name, value, focus, fill, op))
        angle += span

    # 中心
    s += text(CX, CY - 2, CENTER[0], 40, C['dark'], 'bold')
    s += text(CX, CY + 30, CENTER[1], 13, C['grey'])

    # 右侧图例：名称 + 占比 + 绝对值
    for i, (name, value, focus, color, opacity) in enumerate(legend):
        y = LEGEND_Y0 + i * LEGEND_STEP
        if focus:
            s += rect(LEGEND_X, y, 16, 16, color, color, rx=4, sw=0)
        else:
            s += (f'<rect x="{LEGEND_X}" y="{y}" width="16" height="16" rx="4" '
                  f'fill="{color}" fill-opacity="{opacity}" stroke="{color}" stroke-width="1.2"/>\n')
        s += text(LEGEND_X + 30, y + 13, name, 13.5,
                  C['red'] if focus else C['dark'], 'bold' if focus else 'normal', 'start')
        s += text(LEGEND_X + 300, y + 13, f'{value / total * 100:.0f}%', 13.5,
                  color if focus else C['dark'], 'bold', 'end')
        s += text(LEGEND_X + 400, y + 13, f'{value} {UNIT}', 12, C['grey'], 'normal', 'end')

    # 焦点说明
    fy = LEGEND_Y0 + len(legend) * LEGEND_STEP + 16
    s += text(LEGEND_X, fy, '红色 = 本期要动手的那一块（只标一个，否则读者不知道看哪）',
              12, C['grey'], 'normal', 'start')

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
