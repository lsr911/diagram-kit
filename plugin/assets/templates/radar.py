# -*- coding: utf-8 -*-
"""模板 11：雷达图（多维评分对比）。

改哪里：AXES = 维度名列表；SERIES = [(系列名, [各维度 0-100 的值], 颜色, 填充透明度), ...]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, legend, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1200, 900

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '雷达图示例'
SUBTITLE = '同一组维度上比较两个方案的相对强弱（0–100）'
NOTE = '说明：维度 4~7 个最佳；两个以上系列时只给最后一个标数值，避免重叠。'
CX, CY, R = 600, 470, 280

AXES = ['产品识别', '知识覆盖', '检索召回', '答案质量', '兜底能力', '稳定性']
SERIES = [
    ('优化前', [58, 62, 64, 70, 55, 60], C['grey'], 0.10),
    ('优化后', [88, 90, 86, 92, 78, 84], C['blue'], 0.18),
]


def point(i: int, value: float):
    angle = -math.pi / 2 + 2 * math.pi * i / len(AXES)
    r = R * value / 100.0
    return CX + r * math.cos(angle), CY + r * math.sin(angle)


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)
    s += legend(760, 108, [(name, color) for name, _, color, _ in SERIES], gap=170)

    # 网格环
    for ring in (20, 40, 60, 80, 100):
        pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y in (point(i, ring) for i in range(len(AXES))))
        s += f'<polygon points="{pts}" fill="none" stroke="{C["line"]}" stroke-width="1"/>\n'
        s += text(CX + 6, CY - R * ring / 100 + 14, f'{ring}', 10.5, C['grey'], 'normal', 'start')

    # 轴线 + 维度名
    for i, name in enumerate(AXES):
        x, y = point(i, 100)
        s += f'<line x1="{CX}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}" stroke="{C["line"]}" stroke-width="1"/>\n'
        lx, ly = point(i, 118)
        anchor = 'middle'
        if lx > CX + 20:
            anchor = 'start'
        elif lx < CX - 20:
            anchor = 'end'
        s += text(lx, ly + 5, name, 14, C['dark'], 'bold', anchor)

    # 系列多边形
    for name, values, color, alpha in SERIES:
        pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y in (point(i, v) for i, v in enumerate(values)))
        s += f'<polygon points="{pts}" fill="{color}" fill-opacity="{alpha}" stroke="{color}" stroke-width="2"/>\n'
        for i, v in enumerate(values):
            x, y = point(i, v)
            s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}"/>\n'
            if name == SERIES[-1][0]:
                # 数值沿半径方向外移，避免压住网格刻度
                dx, dy = x - CX, y - CY
                norm = max((dx * dx + dy * dy) ** 0.5, 1e-6)
                tx, ty = x + dx / norm * 22, y + dy / norm * 22
                anchor = 'middle'
                if dx > norm * 0.4:
                    anchor = 'start'
                elif dx < -norm * 0.4:
                    anchor = 'end'
                s += text(tx, ty + 4, f'{v}', 12, color, 'bold', anchor)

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
