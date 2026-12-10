# -*- coding: utf-8 -*-
"""模板 9：指标卡片（数字大屏）。

适合：效果页开头放 4~6 个关键数字（准确率、0 分率、耗时、覆盖数）。
改哪里：CARDS = [(标题, 主数字, 说明, 变化文字, 颜色), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1500, 620

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '指标卡片示例'
SUBTITLE = '四个数字讲完一页效果；主数字最大，变化用小三角 + 颜色'
NOTE = '说明：主数字不超过 6 个字符；变化百分比与主数字口径必须一致，脚注写清分母。'
CARDS = [
    ('2-4 分准确率', '93.16%', '优化前 76.24%', '▲ +16.92pp', C['green']),
    ('1-4 分准确率', '97.18%', '优化前 91.40%', '▲ +5.78pp', C['green']),
    ('0 分用例', '14 条', '占 497 题的 2.8%', '▼ −72 条', C['blue']),
    ('标准集覆盖', '5 × 100', '星河 / 潮汐 / 磐石 / 森语 / 云帆', '全覆盖', C['orange']),
]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    gap, margin = 30, 60
    card_w = (W - margin * 2 - gap * (len(CARDS) - 1)) / len(CARDS)
    for i, (title, value, sub, delta, color) in enumerate(CARDS):
        x = margin + i * (card_w + gap)
        s += rect(x, 160, card_w, 300, C['lighter'], color, 14, 2)
        s += f'<rect x="{x}" y="160" width="{card_w}" height="8" rx="4" fill="{color}"/>\n'
        s += text(x + card_w / 2, 226, title, 15, C['grey'], 'bold')
        s += text(x + card_w / 2, 316, value, 42, C['dark'], 'bold')
        s += text(x + card_w / 2, 360, sub, 13, C['grey'])
        s += f'<line x1="{x + 24}" y1="392" x2="{x + card_w - 24}" y2="392" stroke="{C["line"]}"/>\n'
        s += text(x + card_w / 2, 428, delta, 15, color, 'bold')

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
