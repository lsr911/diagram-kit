# -*- coding: utf-8 -*-
"""模板 10：甘特条（阶段计划 / 排期）。

改哪里：TASKS = [(任务名, 起始(1-based), 时长(单位), 进度0-1, 颜色), ...]；UNIT = 单位名
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1500, 640

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '甘特图示例'
UNIT = '周'
TOTAL = 16
TASKS = [
    ('需求与方案', 1, 2, 1.0, C['grey']),
    ('标准集建设', 2, 3, 1.0, C['blue']),
    ('评测脚本开发', 4, 3, 1.0, C['blue']),
    ('链路升级（深度 RAG）', 6, 3, 1.0, C['green']),
    ('根因归类与修复', 8, 4, 0.8, C['orange']),
    ('标注平台上线', 10, 3, 0.7, C['orange']),
    ('推广与固化', 13, 3, 0.3, C['grey']),
]
LEFT, TOP, ROW_H = 340, 170, 58


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, f'横轴按{UNIT}排期；深色是已完成进度，浅色是剩余')

    chart_w = W - LEFT - 80
    col_w = chart_w / TOTAL
    # 表头刻度
    for i in range(TOTAL + 1):
        x = LEFT + i * col_w
        s += f'<line x1="{x:.0f}" y1="{TOP - 10}" x2="{x:.0f}" y2="{TOP + len(TASKS) * ROW_H}" stroke="{C["line"]}"/>\n'
        if i < TOTAL:
            s += text(x + col_w / 2, TOP - 20, f'{i + 1}', 12, C['grey'])

    for i, (name, start, dur, progress, color) in enumerate(TASKS):
        y = TOP + i * ROW_H
        s += text(LEFT - 20, y + 26, name, 14, C['dark'], 'bold', 'end')
        x = LEFT + (start - 1) * col_w
        w = dur * col_w
        # 底条（剩余）
        s += f'<rect x="{x:.0f}" y="{y + 8}" width="{w:.0f}" height="30" rx="6" fill="{color}" opacity="0.22"/>\n'
        # 进度条
        s += f'<rect x="{x:.0f}" y="{y + 8}" width="{w * progress:.0f}" height="30" rx="6" fill="{color}"/>\n'
        s += text(x + w / 2, y + 29, f'{int(progress * 100)}%', 12.5,
                  C['white'] if progress > 0.45 else C['dark'], 'bold')

    s += footnote(f'说明：横轴共 {TOTAL} 个{UNIT}；进度条百分比写实际值，不要为了好看虚标。', W, H)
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
