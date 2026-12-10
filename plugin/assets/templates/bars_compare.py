# -*- coding: utf-8 -*-
"""模板 3：分组柱状图（前后对比）+ 堆叠占比条。

改哪里：
* COMPARE：[('产品', 前值, 后值), ...]
* SHARE：[('名称', [(占比, 颜色, 文字色), ...]), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, legend, stacked, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1500, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '柱状对比 + 堆叠占比示例'
SUBTITLE = '上半区：前后对比柱状图；下半区：分数结构堆叠条'
NOTE = '说明：柱状图两组颜色固定（浅色=优化前，深蓝=优化后）；堆叠条窄段不标数值，统一在右侧列出。'
COMPARE = [('星河', 77.0, 94.0), ('潮汐', 74.0, 88.0), ('磐石', 74.2, 95.0),
           ('森语', 77.0, 98.0), ('云帆', 79.0, 90.0)]

SHARE = [('优化前', [(77.0, C['blue'], '#FFFFFF'), (18.0, C['orange'], '#3D2A00'), (5.0, C['red'], '#FFFFFF')]),
         ('优化后', [(94.0, C['blue'], '#FFFFFF'), (3.0, C['orange'], '#3D2A00'), (3.0, C['red'], '#FFFFFF')])]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)
    s += legend(900, 108, [('优化前', C['base_bar']), ('优化后', C['blue'])])

    base_y, top_y = 470, 170
    lo, hi = 60, 100
    scale = (base_y - top_y) / (hi - lo)
    for v in range(60, 101, 10):
        y = base_y - (v - lo) * scale
        s += f'<line x1="120" y1="{y}" x2="1360" y2="{y}" stroke="{C["line"]}"/>\n'
        s += text(104, y + 5, f'{v}%', 12.5, C['grey'], 'normal', 'end')

    x = 200
    for name, before, after in COMPARE:
        for idx, (val, color) in enumerate(((before, C['base_bar']), (after, C['blue']))):
            bh = (val - lo) * scale
            bx = x + idx * 84
            s += f'<rect x="{bx}" y="{base_y - bh:.1f}" width="72" height="{bh:.1f}" fill="{color}"/>\n'
            s += text(bx + 36, base_y - bh - 10, f'{val:.1f}%', 13.5, C['dark'], 'bold')
        s += text(x + 80, base_y + 28, name, 16, C['dark'], 'bold')
        s += text(x + 80, base_y + 50, f'+{after - before:.1f}pt', 12.5, C['green'], 'bold')
        x += 232
    s += f'<line x1="120" y1="{base_y}" x2="1360" y2="{base_y}" stroke="{C["grey"]}" stroke-width="1.6"/>\n'

    # 堆叠条
    s += text(60, 560, '分数结构（2 分以上 / 1 分 / 0 分）', 15, C['dark'], 'bold', 'start')
    y = 590
    for name, segs in SHARE:
        s += text(200, y + 24, name, 14, C['dark'], 'bold', 'end')
        s += stacked(220, y, 900, 34, segs)
        detail = ' ｜ '.join(f'{v:g}%' for v, _, _ in segs)
        s += text(1140, y + 24, detail, 12.5, C['grey'], 'normal', 'start')
        y += 56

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
