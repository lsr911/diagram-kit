# -*- coding: utf-8 -*-
"""模板 2：泳道流程图（角色 × 阶段）。

改哪里：
* STAGES：阶段标题
* LANES：泳道（角色名）
* TASKS：[(泳道序号, 阶段序号, '任务文字', 颜色), ...]
* 卡片文字超过 12 字会按“（”/“、”/第 12 字自动拆两行（英文长词请自己写成两行）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, path, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1720, 900

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '泳道流程图示例'
SUBTITLE = '四条泳道、六个阶段：每个任务落在“谁 + 哪个阶段”的格子里'
NOTE = '说明：TASKS 里一个元组就是一张卡片；空着的格子表示该角色在该阶段无动作。'
STAGES = ['① 需求', '② 设计', '③ 开发', '④ 测试', '⑤ 发布', '⑥ 运营']
LANES = ['产品', '研发', '测试', '运营']
TASKS = [
    (0, 0, '登记需求与目标', C['grey']),
    (0, 4, '验收评审', C['grey']),
    (1, 1, '方案设计与评审', C['blue']),
    (1, 2, '编码实现（skill）', C['green']),
    (1, 4, '问题修复与发版', C['blue']),
    (2, 3, '用例执行 + AI 评分', C['blue']),
    (2, 4, '根因归类与验证', C['blue']),
    (2, 5, '回归与报告', C['green']),
    (3, 0, '语料与配置维护', C['green']),
    (3, 3, '数据标注 → 待办', C['orange']),
    (3, 5, '点踩闭环', C['orange']),
]

LANE_X, LANE_W = 60, 1600
COL_X0, COL_STEP, BOX_W, BOX_H = 300, 214, 196, 72
LANE_TOP, LANE_H = 158, 156


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    for i, name in enumerate(STAGES):
        s += text(COL_X0 + i * COL_STEP + BOX_W / 2, 140, name, 14.5, C['blue'], 'bold')
        if i:
            s += (f'<line x1="{COL_X0 + i * COL_STEP - 9}" y1="150" x2="{COL_X0 + i * COL_STEP - 9}" '
                  f'y2="{LANE_TOP + len(LANES) * LANE_H}" stroke="{C["line"]}" stroke-dasharray="4 4"/>\n')

    for idx, name in enumerate(LANES):
        y = LANE_TOP + idx * LANE_H
        s += rect(LANE_X, y, LANE_W, LANE_H, C['row_alt'] if idx % 2 == 0 else C['card'], C['line'], rx=0, sw=1)
        s += text(80, y + 30, name, 15, C['dark'], 'bold', 'start')

    for lane, col, label, color in TASKS:
        x = COL_X0 + col * COL_STEP + (COL_STEP - BOX_W) / 2
        y = LANE_TOP + lane * LANE_H + 44
        s += rect(x, y, BOX_W, BOX_H, C['lighter'], color, 8, 1.6)
        if len(label) <= 12:
            s += text(x + BOX_W / 2, y + 32, label, 12.5, C['dark'], 'bold')
        else:
            cut = label.find('（')
            if cut <= 0:
                cut = label.find('、') if '、' in label[:14] else 12
            cut = 12 if cut <= 0 else cut
            s += text(x + BOX_W / 2, y + 28, label[:cut], 12, C['dark'], 'bold')
            s += text(x + BOX_W / 2, y + 50, label[cut:], 12, C['dark'], 'bold')

    bottom = LANE_TOP + len(LANES) * LANE_H
    s += path(f'M{W - 120},{bottom + 4} L{W - 120},{bottom + 40} L150,{bottom + 40} L150,{bottom + 4}',
              C['green'], 'arrowG')
    s += text(W / 2, bottom + 66, '闭环：运营与测试结论回流到需求/语料，进入下一轮', 13.5, C['green'], 'bold')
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
