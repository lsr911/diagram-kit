# -*- coding: utf-8 -*-
"""模板 5：竖向时间轴（里程碑 / 优化历程）。

改哪里：EVENTS = [(时间, 标题, 说明, 颜色), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1400, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '时间轴示例'
SUBTITLE = '左侧时间，右侧事件卡；轴线上圆点用颜色区分阶段状态'
NOTE = '说明：时间轴事件一般 4~7 条；每条说明控制在一句话内，细节放到正文表格里。'
EVENTS = [
    ('2026-07', '基线摸底', '普通 RAG + 大模型兜底，2-4 分 76.24%', C['grey']),
    ('2026-09', '链路升级', '深度思考 RAG + 检索助手兜底，2-4 分 85.81%', C['blue']),
    ('2026-10', '持续优化', 'FAQ 干扰治理 + 语料补传，2-4 分 93.16%', C['green']),
    ('2026-11', '能力沉淀', '标准集评测脚本化 + 六类根因归类 + 标注平台', C['orange']),
]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)
    axis_x = 320
    y = 170
    s += f'<line x1="{axis_x}" y1="{y - 10}" x2="{axis_x}" y2="{y + len(EVENTS) * 140 - 60}" stroke="{C["line"]}" stroke-width="3"/>\n'

    for i, (when, title, desc, color) in enumerate(EVENTS):
        cy = y + i * 140
        s += text(axis_x - 40, cy + 6, when, 15, C['dark'], 'bold', 'end')
        s += f'<circle cx="{axis_x}" cy="{cy}" r="10" fill="{color}"/>\n'
        if i < len(EVENTS) - 1:
            s += f'<line x1="{axis_x}" y1="{cy + 10}" x2="{axis_x}" y2="{cy + 130}" stroke="{C["line"]}" stroke-width="3"/>\n'
        s += rect(axis_x + 40, cy - 34, 900, 84, C['lighter'], color, 10, 1.6)
        s += text(axis_x + 60, cy - 6, title, 16, C['dark'], 'bold', 'start')
        s += text(axis_x + 60, cy + 26, desc, 13, C['grey'], 'normal', 'start')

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
