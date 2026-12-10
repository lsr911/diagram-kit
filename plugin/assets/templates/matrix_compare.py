# -*- coding: utf-8 -*-
"""模板 8：对比矩阵（方案 × 维度，单元格用 ✓ / ✗ / 文字）。

改哪里：COLS = 列标题；ROWS = [(维度, [单元格, ...]), ...]
单元格：'✓' / '✗' / '△' 会自动上色；其它文字按普通文本画。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1400, 640

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '对比矩阵示例'
SUBTITLE = '行是维度、列是方案；✓ / ✗ / △ 三种符号自动上色'
NOTE = '说明：列数 ≤ 4，行数 ≤ 6；数字类结论放最后一列并加粗，不要塞整段话。'
COLS = ['对比维度', '改造前（人工）', '改造后（skill / 脚本）', '提升']
ROWS = [
    ('单批处理耗时', '2 人天', '≤1 小时', '−94%'),
    ('机器人配置', '0.5 小时/个', '约 3 分钟/个', '−90%'),
    ('输出规范', '✗ 各人写法不一', '✓ 统一模板', '可控'),
    ('失败重试', '✗ 人工重跑', '✓ 自动重试 + 断点续跑', '省事'),
    ('过程留痕', '△ 手工登记', '✓ 自动回传登记页', '可追溯'),
]
COL_W = [280, 340, 380, 220]
ROW_H = 74


def cell(x, y, w, value):
    color = C['dark']
    if value.startswith('✓'):
        color = C['green']
    elif value.startswith('✗'):
        color = C['red']
    elif value.startswith('△'):
        color = C['orange']
    return text(x + w / 2, y + ROW_H / 2 + 6, value, 14, color, 'bold' if color != C['dark'] else 'normal')


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    x0, y0 = 60, 150
    # 表头
    x = x0
    for i, col in enumerate(COLS):
        s += rect(x, y0, COL_W[i], 56, C['blue'], C['blue'], 6, 0)
        s += text(x + COL_W[i] / 2, y0 + 35, col, 14.5, C['white'], 'bold')
        x += COL_W[i]

    y = y0 + 56
    for r, row in enumerate(ROWS):
        label, cells = row[0], list(row[1:])
        fill = C['row_alt'] if r % 2 == 0 else C['card']
        s += rect(x0, y, sum(COL_W), ROW_H, fill, C['line'], 0, 1)
        s += text(x0 + 24, y + ROW_H / 2 + 6, label, 14.5, C['dark'], 'bold', 'start')
        x = x0 + COL_W[0]
        for i, value in enumerate(cells):
            s += cell(x, y, COL_W[i + 1], value)
            if i < len(cells) - 1:
                s += f'<line x1="{x + COL_W[i + 1]}" y1="{y}" x2="{x + COL_W[i + 1]}" y2="{y + ROW_H}" stroke="{C["line"]}"/>\n'
            x += COL_W[i + 1]
        y += ROW_H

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
