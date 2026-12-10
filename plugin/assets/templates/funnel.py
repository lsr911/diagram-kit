# -*- coding: utf-8 -*-
"""模板 31：漏斗 / 转化率图（逐级流失）。

改哪里：STAGES = [(阶段名, 数值, 说明), ...]；从大到小，自动算保留率
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()

W, H = 1300, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '漏斗 / 转化率图示例'
SUBTITLE = '每一级都比上一级窄，两侧标数量与转化率；一眼看出流失最狠的一步'
NOTE = '说明：级数 ≤ 6；每级只留一个关键判定，转化率按“相邻两级相除”计算。'
STAGES = [
    ('提问进入', 10000, '会话入口'),
    ('产品识别成功', 8600, '识别率 86%'),
    ('检索命中', 7200, '命中率 84%'),
    ('答案被采纳', 6100, '采纳率 85%'),
    ('无追问/无点踩', 5400, '满意度 89%'),
]

TOP_Y, ROW_H = 170, 96
MAX_W = 760


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    base = STAGES[0][1]
    cx = 640
    for i, (name, value, note) in enumerate(STAGES):
        w_top = MAX_W * (value / base)
        w_bottom = MAX_W * (STAGES[i + 1][1] / base) if i + 1 < len(STAGES) else w_top * 0.86
        y = TOP_Y + i * ROW_H
        s += (f'<path d="M{cx - w_top / 2},{y} L{cx + w_top / 2},{y} '
              f'L{cx + w_bottom / 2},{y + ROW_H - 12} L{cx - w_bottom / 2},{y + ROW_H - 12} Z" '
              f'fill="{C["blue"]}" opacity="{0.85 - i * 0.12:.2f}"/>\n')
        s += text(cx, y + 34, name, 15, '#FFFFFF', 'bold')
        s += text(cx, y + 58, f'{value:,}', 13, '#FFFFFF')
        # 右侧转化率
        if i > 0:
            rate = value / STAGES[i - 1][1] * 100
            s += text(cx + MAX_W / 2 + 40, y + 34, f'{rate:.0f}%', 15, C['dark'], 'bold', 'start')
            s += text(cx + MAX_W / 2 + 100, y + 34, '本步转化', 11, C['grey'], 'normal', 'start')
        s += text(60, y + 34, f'第 {i + 1} 级', 12, C['grey'], 'normal', 'start')
        s += text(60, y + 56, note, 11, C['grey'], 'normal', 'start')

    s += text(60, TOP_Y + len(STAGES) * ROW_H + 24,
              f'整体转化：{STAGES[-1][1] / base * 100:.0f}%（{STAGES[-1][1]:,} / {base:,}）',
              13, C['dark'], 'bold', 'start')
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
