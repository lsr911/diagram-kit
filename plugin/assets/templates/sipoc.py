# -*- coding: utf-8 -*-
"""模板 51：SIPOC 图（供应商 → 输入 → 过程 → 输出 → 客户）。

流程改进/六西格玛的标准开场图：先把"谁给、给什么、做了什么、产出什么、给谁"对齐，
再谈优化。比画完整流程图快得多，适合评审开场。

改哪里：
* SUPPLIERS / INPUTS / OUTPUTS / CUSTOMERS：各列条目
* PROCESS：中间的过程步骤（4~6 步，带序号）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, arrow, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1600, 780

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'SIPOC 图示例'
SUBTITLE = '供应商 → 输入 → 过程 → 输出 → 客户：先对齐边界，再谈优化'
NOTE = '说明：SIPOC 只对齐边界，不展开分支与异常；过程列 4~6 步最合适，再细就该画流程图了。'

SUPPLIERS = ['产品团队', '业务专家', '运维 / SRE']
INPUTS = ['需求文档', '标注语料', '线上日志']
PROCESS = ['需求与口径对齐', '语料接入与清洗', '评测与调优', '灰度与发布']
OUTPUTS = ['问答能力上线', '准确率报告', '根因清单']
CUSTOMERS = ['一线客服', '终端用户', '产品经理']

# 列宽（过程列最宽）+ 间距
COLS = [('S', '供应商', 250), ('I', '输入', 250), ('P', '过程', 430), ('O', '输出', 250), ('C', '客户', 240)]
GAP = 18
X0, HEAD_Y, HEAD_H = 60, 170, 56
BODY_Y, BODY_H = 226, 440


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    x = X0
    for key, label, width in COLS:
        # 表头
        s += rect(x, HEAD_Y, width, HEAD_H, C['blue'], C['blue'], rx=8, sw=0)
        s += text(x + width / 2, HEAD_Y + 34, f'{key} · {label}', 14, C['white'], 'bold')
        # 主体
        s += rect(x, BODY_Y, width, BODY_H, C['card'], C['line'], rx=8, sw=1.2)

        if key == 'P':
            # 过程列：带序号的小卡片
            chip_h, chip_gap = 72, 24
            cy = BODY_Y + 28
            for i, step in enumerate(PROCESS):
                s += rect(x + 20, cy, width - 40, chip_h, C['light'], C['blue'], rx=8, sw=1.4)
                s += text(x + 40, cy + chip_h / 2 + 6, f'{i + 1}', 18, C['blue'], 'bold')
                s += text(x + 70, cy + chip_h / 2 + 6, step, 13.5, C['dark'], 'bold', 'start')
                cy += chip_h + chip_gap
        else:
            items = {'S': SUPPLIERS, 'I': INPUTS, 'O': OUTPUTS, 'C': CUSTOMERS}[key]
            # 条目在列内垂直居中，避免短列上方挤、下方空
            iy = BODY_Y + (BODY_H - len(items) * 34) / 2 + 22
            for item in items:
                s += text(x + 22, iy, '·', 14, C['blue'], 'bold', 'start')
                s += text(x + 38, iy, item, 13, C['dark'], 'normal', 'start')
                iy += 34

        x += width + GAP

    # 列间箭头（表头下方，指向下一列）
    x = X0
    for _key, _label, width in COLS[:-1]:
        ax = x + width + 3
        s += arrow(ax, BODY_Y + BODY_H / 2, ax + GAP - 6, BODY_Y + BODY_H / 2, C['grey'], width=1.6)
        x += width + GAP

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
