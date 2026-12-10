# -*- coding: utf-8 -*-
"""模板 37：用户旅程图（阶段 × 行为 / 触点 / 情绪 / 痛点）。

改哪里：STAGES = 阶段名；ROWS = [(行名, [每阶段文字], 类型)，类型：text/emotion]
情绪行用分值 1-5 画曲线。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()

W, H = 1500, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '用户旅程图示例'
SUBTITLE = '横向是阶段、纵向是行为/触点/情绪/痛点；情绪用折线，一眼看出高峰与低谷'
NOTE = '说明：阶段 ≤ 6、行 ≤ 5；只写用户能看到/感受到的，内部系统名不要出现在这张图上。'
STAGES = ['发现问题', '自助查询', '提问', '得到答案', '复盘 / 反馈']
ROWS = [
    ('用户行为', ['报障群求助', '搜索知识库', '对话框提问', '阅读答案', '点踩或追问'], 'text'),
    ('触点', ['IM 群', '帮助中心', '问答机器人', '答案卡片', '评价按钮'], 'text'),
    ('情绪', [3, 2, 3, 4, 3], 'emotion'),
    ('痛点', ['找不到入口', '文档过期', '识别错产品', '答案太笼统', '反馈无人跟'], 'text'),
]

LEFT, TOP = 190, 200
COL_W = 240
ROW_H = 118


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    # 阶段表头
    for i, stage in enumerate(STAGES):
        x = LEFT + i * COL_W
        s += (f'<rect x="{x}" y="{TOP - 56}" width="{COL_W - 12}" height="42" rx="8" '
              f'fill="{C["light"]}" stroke="{C["blue"]}" stroke-width="1.2"/>\n')
        s += text(x + (COL_W - 12) / 2, TOP - 28, stage, 14, C['dark'], 'bold')

    for r, (row_name, values, kind) in enumerate(ROWS):
        y = TOP + r * ROW_H
        s += text(LEFT - 24, y + ROW_H / 2, row_name, 13.5, C['dark'], 'bold', 'end')
        s += (f'<line x1="{LEFT - 10}" y1="{y}" x2="{LEFT + len(STAGES) * COL_W - 12}" y2="{y}" '
              f'stroke="{C["line"]}"/>\n')

        if kind == 'text':
            for i, v in enumerate(values):
                s += text(LEFT + i * COL_W + (COL_W - 12) / 2, y + ROW_H / 2, v, 12,
                          C['dark'] if row_name == '用户行为' else C['grey'])
        else:
            pts = []
            for i, score in enumerate(values):
                px = LEFT + i * COL_W + (COL_W - 12) / 2
                py = y + 22 + (5 - score) * 16
                pts.append((px, py))
            line = ' '.join(f'{x:.0f},{yy:.0f}' for x, yy in pts)
            s += f'<polyline points="{line}" fill="none" stroke="{C["orange"]}" stroke-width="2.4"/>\n'
            for i, ((px, py), score) in enumerate(zip(pts, values)):
                color = C['green'] if score >= 4 else (C['grey'] if score >= 3 else '#C00000')
                s += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="7" fill="{color}"/>\n'
                s += text(px, py + 4, str(score), 10.5, '#FFFFFF', 'bold')
                if score <= 2:
                    s += text(px, py + 28, '低谷', 10.5, '#C00000', 'bold')

    # 阶段分隔线
    for i in range(len(STAGES) + 1):
        x = LEFT + i * COL_W - 12
        s += (f'<line x1="{x}" y1="{TOP - 56}" x2="{x}" y2="{TOP + len(ROWS) * ROW_H}" '
              f'stroke="{C["line"]}" stroke-width="1"/>\n')

    s += text(60, TOP + len(ROWS) * ROW_H + 42, '情绪分：1 = 很糟　3 = 一般　5 = 很顺；连续两个低谷就是优先改造点。',
              12.5, C['grey'], 'normal', 'start')
    s += footnote(NOTE, W, H)
    s += svg_close()
    return s


if __name__ == '__main__':
    from render_svg import render
    from diagram_lib import theme_from_argv as tf
    theme, _ = tf()
    stem = os.path.splitext(os.path.basename(__file__))[0]
    suffix = '' if theme == 'blue' else f'-{theme}'
    out = os.path.join(HERE, f'{stem}{suffix}.svg')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(build())
    render(out, out.replace('.svg', '.png'))
