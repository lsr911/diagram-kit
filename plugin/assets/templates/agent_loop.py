# -*- coding: utf-8 -*-
"""模板 46：Agent 循环图（ReAct / plan-act-observe）。

一个循环里"规划 → 调工具 → 观察 → 评估"，外圈是回到 Planner 的回路，
右下角是硬预算（轮数 / 工具调用 / token）；超出预算或评估通过就出循环。

改哪里：
* STEPS：四个环节的 (标题, 说明, x, y, 宽, 高)
* EDGES：连线 (起点, 起点边, 偏移, 终点, 终点边, 偏移, [折点...], 标签, (标签 x, y), 是否虚线)
* BUDGET：右下角预算卡的文字行
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, box, edge_label, footnote, frame, hbox, rect,  # noqa: E402
                         svg_close, svg_open, text)

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1400, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'Agent 循环图示例（ReAct）'
SUBTITLE = '每一轮：规划 → 调工具 → 观察 → 评估；评估通过出循环，超出预算强制停'
NOTE = '说明：外圈虚线 = 不满意回到 Planner 再走一轮；预算耗尽的处理是"降级为直接回答"，不是静默失败。'

# 四个环节：名称 -> (标题, 说明, x, y, 宽, 高)
STEPS = {
    'planner': ('Planner', '拆解任务 · 选工具', 570, 150, 260, 84),
    'tool': ('Tool call', '并行调用 1~3 个工具', 1030, 330, 260, 84),
    'observe': ('Observation', '截断到 2k token 回填', 570, 510, 260, 84),
    'critic': ('Critic', '判断是否已可作答', 110, 330, 260, 84),
    'answer': ('输出答案', '带引用 · 留痕', 70, 640, 260, 84),
}

BUDGET = ['最大轮数 6', '工具调用 ≤ 12 次', 'token 预算 32k', '单次超时 30s']

# (起点, 起点边, 偏移, 终点, 终点边, 偏移, [折点], 标签, 标签位置, 虚线)
EDGES = [
    ('planner', 'right', 0, 'tool', 'top', 0, [(1160, 192)], '选择工具', (1000, 178), False),
    ('tool', 'bottom', 0, 'observe', 'right', 0, [(1160, 552)], '工具结果', (900, 536), False),
    ('observe', 'left', 0, 'critic', 'bottom', 40, [(570, 620), (280, 620)],
     '评估：可作答？', (440, 604), False),
    ('critic', 'top', 0, 'planner', 'top', 0, [(240, 118), (700, 118)],
     '不满意 → 下一轮', (470, 106), True),
    ('critic', 'bottom', -40, 'answer', 'top', 0, [], '满意 → 输出', (222, 470), False),
]


def port(name: str, side: str, offset: float = 0) -> tuple[float, float]:
    _title, _sub, x, y, w, h = STEPS[name]
    return {
        'top': (x + w / 2 + offset, y),
        'bottom': (x + w / 2 + offset, y + h),
        'left': (x, y + h / 2 + offset),
        'right': (x + w, y + h / 2 + offset),
    }[side]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    # 连线先画
    for a, side_a, off_a, b, side_b, off_b, via, label, lpos, dashed in EDGES:
        pts = [port(a, side_a, off_a), *via, port(b, side_b, off_b)]
        d = ' '.join(('M' if i == 0 else 'L') + f'{x:.0f},{y:.0f}' for i, (x, y) in enumerate(pts))
        dash = ' stroke-dasharray="6 5"' if dashed else ''
        s += (f'<path d="{d}" fill="none" stroke="{C["blue"]}" stroke-width="1.8"{dash} '
              f'marker-end="url(#arrow)"/>\n')
        if label and lpos:
            s += edge_label(lpos[0], lpos[1], label, 11.5, C['grey'])

    # 四个环节 + 出口
    for name, (title, sub, x, y, w, h) in STEPS.items():
        if name == 'answer':
            s += box(x, y, w, h, title, sub, C['green_soft'], C['green'], size=15.5, sub_size=11.5)
        else:
            s += box(x, y, w, h, title, sub, C['card'], C['blue'], size=15.5, sub_size=11.5)

    # 中枢说明
    s += text(700, 384, '单轮循环', 13, C['grey'], 'bold')
    s += rect(590, 402, 220, 2, C['line'], C['line'], rx=1, sw=0)

    # 预算卡（右下角）
    s += hbox(1030, 640, 300, 118, '硬预算（超限即停）', BUDGET, C['orange'])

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
