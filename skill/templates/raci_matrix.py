# -*- coding: utf-8 -*-
"""模板 49：RACI 矩阵（任务 × 角色 的责任分配）。

RACI = 谁执行（R）、谁最终负责（A）、咨询谁（C）、知会谁（I）。
项目启动或交接时最常被要的一张表；用矩阵符号自动上色，比 Excel 表直观。

改哪里：
* TASKS：行（任务/交付物）
* ROLES：列（角色）
* MATRIX：每行一组标记，取值 R / A / C / I（大小写都行）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1240, 620

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'RACI 矩阵示例'
SUBTITLE = '每行一个任务：R 执行 / A 最终负责 / C 咨询 / I 知会；每行应当有且只有一个 A'
NOTE = '说明：A 必须唯一（多人 A 等于没人负责）；R 可以多人；C/I 只是沟通成本，不要滥用。'

TASKS = ['需求评审', '方案设计', '开发联调', '验收发布']
ROLES = ['PM', '架构', '开发', '测试']
MATRIX = [
    ['A', 'C', 'I', 'I'],
    ['C', 'A', 'R', 'I'],
    ['I', 'C', 'A', 'R'],
    ['A', 'I', 'C', 'R'],
]

# 标记 -> (说明, 文字色, 底色)
STYLE = {
    'R': ('执行', C['blue'], C['light']),
    'A': ('最终负责', C['red'], C['red_soft']),
    'C': ('咨询', C['orange'], C['orange_soft']),
    'I': ('知会', C['grey'], C['card']),
}

X0, Y0 = 70, 180
COL_W, ROW_H = 190, 72
LABEL_W = 220
HEAD_H = 56


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    # 表头
    s += rect(X0, Y0, LABEL_W, HEAD_H, C['blue'], C['blue'], rx=6, sw=0)
    s += text(X0 + LABEL_W / 2, Y0 + HEAD_H / 2 + 6, '任务 / 角色', 13.5, C['white'], 'bold')
    for j, role in enumerate(ROLES):
        x = X0 + LABEL_W + j * COL_W
        s += rect(x, Y0, COL_W, HEAD_H, C['blue'], C['blue'], rx=6, sw=0)
        s += text(x + COL_W / 2, Y0 + HEAD_H / 2 + 6, role, 14, C['white'], 'bold')

    # 行：任务名 + 标记格
    for i, task in enumerate(TASKS):
        y = Y0 + HEAD_H + i * ROW_H
        s += rect(X0, y, LABEL_W, ROW_H, C['row_alt'], C['line'], rx=6, sw=1)
        s += text(X0 + 16, y + ROW_H / 2 + 5, task, 13.5, C['dark'], 'bold', 'start')
        for j, mark in enumerate(MATRIX[i]):
            mark = mark.upper()
            label, color, fill = STYLE[mark]
            x = X0 + LABEL_W + j * COL_W
            s += rect(x, y, COL_W, ROW_H, fill, C['line'], rx=6, sw=1)
            s += text(x + COL_W / 2, y + ROW_H / 2 + 7, mark, 20, color, 'bold')
            s += text(x + COL_W / 2, y + ROW_H / 2 + 26, label, 10.5, C['grey'])

    # 图例
    ly = Y0 + HEAD_H + len(TASKS) * ROW_H + 26
    for k, mark in enumerate(('R', 'A', 'C', 'I')):
        label, color, fill = STYLE[mark]
        x = X0 + k * 200
        s += rect(x, ly, 18, 18, fill, color, rx=4, sw=1.4)
        s += text(x + 26, ly + 14, f'{mark} = {label}', 12, C['grey'], 'normal', 'start')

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
