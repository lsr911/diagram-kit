# -*- coding: utf-8 -*-
"""模板 4：瀑布图（起点 → 各贡献项 → 终点）。

改哪里：
* BASE：起点数值（百分比）
* STEPS：[(名称, 增量, 说明), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, waterfall  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1500, 700

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '瀑布图示例'
SUBTITLE = '起点 + 各贡献项 = 终点；虚线把上一段顶部连到下一段底部'
NOTE = '说明：单段贡献 = 该项变化 × 该项权重；合计与实测值的尾差来自四舍五入，脚注里写明即可。'
BASE = 76.24
STEPS = [('星河', 3.42, '2-4 分 +17.0pt'),
         ('潮汐', 2.82, '+14.0pt'),
         ('磐石', 4.18, '+20.8pt'),
         ('森语', 4.22, '+21.0pt'),
         ('云帆', 2.21, '+11.0pt')]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)
    s += waterfall(170, 170, 1150, 380, BASE, STEPS, lo=70, hi=100, bar_w=80, gap=190)
    s += footnote(NOTE, W, H)
    s += text(60, 640, '', 12, C['grey'])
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
