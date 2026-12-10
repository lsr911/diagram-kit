# -*- coding: utf-8 -*-
"""模板 12：热力图（矩阵密度 / 分布）。

改哪里：ROWS = 行标签；COLS = 列标签；DATA = 二维数值列表（会自动归一化到 0~1 上色）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1300, 720

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '热力图示例'
SUBTITLE = '矩阵数值 → 颜色深浅；数值直接写在格子里，避免只靠颜色判断'
NOTE = '说明：行 ≤ 8、列 ≤ 6；数值写进格子，深色底上用白字；色阶只做辅助。'
ROWS = ['云帆', '星河', '潮汐', '磐石', '森语']
COLS = ['产品识别', '知识覆盖', '检索召回', '答案质量', '兜底能力']
DATA = [
    [27, 12, 8, 22, 6],
    [6, 3, 4, 7, 2],
    [15, 5, 3, 9, 4],
    [3, 7, 2, 5, 1],
    [1, 6, 2, 5, 1],
]


def mix(a: str, b: str, t: float) -> str:
    """在两色之间插值（t=0 取 a，t=1 取 b）。"""
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{int(x + (y - x) * t):02X}' for x, y in zip(pa, pb))


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    left, top = 200, 170
    cell_w, cell_h = 190, 84
    flat = [v for row in DATA for v in row]
    lo, hi = min(flat), max(flat)

    # 列标题
    for j, col in enumerate(COLS):
        s += text(left + j * cell_w + cell_w / 2, top - 16, col, 14, C['dark'], 'bold')

    for i, row_name in enumerate(ROWS):
        s += text(left - 20, top + i * cell_h + cell_h / 2 + 5, row_name, 15, C['dark'], 'bold', 'end')
        for j, value in enumerate(DATA[i]):
            t = 0 if hi == lo else (value - lo) / (hi - lo)
            fill = mix(C['lighter'], C['blue'], 0.15 + 0.85 * t)
            x, y = left + j * cell_w, top + i * cell_h
            s += rect(x + 3, y + 3, cell_w - 6, cell_h - 6, fill, fill, 6, 0)
            color = C['white'] if t > 0.55 else C['dark']
            s += text(x + cell_w / 2, y + cell_h / 2 + 7, value, 20, color, 'bold')

    # 色阶图例
    lx, ly, lw = 940, 660, 260
    for k in range(lw):
        s += f'<rect x="{lx + k}" y="{ly}" width="1" height="14" fill="{mix(C["lighter"], C["blue"], k / lw)}"/>\n'
    s += text(lx - 12, ly + 12, f'{lo}', 11.5, C['grey'], 'normal', 'end')
    s += text(lx + lw + 12, ly + 12, f'{hi}', 11.5, C['grey'], 'normal', 'start')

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
