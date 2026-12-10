# -*- coding: utf-8 -*-
"""模板 50：WBS 工作分解结构（目标 → 阶段 → 工作包 + 人天）。

三层：最上面是项目目标，第二层是阶段/交付物，第三层是可直接排期的工作包，
工作包带人天估算，底部给合计。tree.py 只有两层、不带工作量，讲排期时不够用。

改哪里：
* ROOT / GOAL：项目名与目标
* BRANCHES：[(阶段名, [(工作包, 人天), ...], 颜色), ...]
  建议 3~4 个阶段、每阶段 2~3 个工作包（超过就该拆图）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1500, 800

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'WBS 工作分解结构示例'
SUBTITLE = '目标 → 阶段 → 工作包（带人天）；工作包要能直接排期，再往下拆就该进任务系统了'
NOTE = '说明：工作包 2~8 人天最合适；超过 10 人天继续拆，低于 1 人天就并到相邻工作包。'

ROOT = '问答系统重构'
GOAL = '目标：准确率 68% → 80%，P95 ≤ 3.5s'

# 阶段名, [(工作包, 人天), ...], 颜色
BRANCHES = [
    ('1. 检索链路', [('1.1 向量库迁移', 8), ('1.2 重排服务上线', 5)], C['blue']),
    ('2. 生成链路', [('2.1 Prompt 模板重写', 3), ('2.2 引用回填', 4)], C['green']),
    ('3. 质量与上线', [('3.1 评测集扩充', 5), ('3.2 灰度发布', 3)], C['orange']),
]

ROOT_W, ROOT_H = 360, 78
BR_W, BR_H = 300, 64
LEAF_W, LEAF_H = 300, 72
ROOT_Y, BR_Y, LEAF_Y1, LEAF_Y2 = 110, 290, 430, 530
ELBOW_Y = 230


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    # 目标
    root_x = (W - ROOT_W) / 2
    s += rect(root_x, ROOT_Y, ROOT_W, ROOT_H, C['light'], C['dark'], rx=10, sw=2)
    s += text(W / 2, ROOT_Y + 32, ROOT, 17, C['dark'], 'bold')
    s += text(W / 2, ROOT_Y + 56, GOAL, 11.5, C['grey'])

    # 共用主干只画一次（否则最后一条分支的颜色会盖住整根树干）
    s += (f'<line x1="{W / 2}" y1="{ROOT_Y + ROOT_H}" x2="{W / 2}" y2="{ELBOW_Y}" '
          f'stroke="{C["grey"]}" stroke-width="1.8"/>\n')

    n = len(BRANCHES)
    col_w = (W - 120) / n
    total = 0
    for i, (bname, leaves, color) in enumerate(BRANCHES):
        cx = 60 + col_w * i + col_w / 2

        # 主干分叉：横到本列，再竖到阶段卡
        s += (f'<path d="M{W / 2},{ELBOW_Y} L{cx},{ELBOW_Y} '
              f'L{cx},{BR_Y}" fill="none" stroke="{color}" stroke-width="1.8"/>\n')

        # 阶段
        s += rect(cx - BR_W / 2, BR_Y, BR_W, BR_H, C['card'], color, rx=8, sw=1.8)
        s += text(cx, BR_Y + 26, bname, 15, color, 'bold')
        branch_sum = sum(h for _name, h in leaves)
        s += text(cx, BR_Y + 48, f'{branch_sum} 人天', 11.5, C['grey'])

        # 阶段 → 工作包：一条主轴 + 两段横线
        leaf_ys = [LEAF_Y1, LEAF_Y2]
        spine_end = leaf_ys[-1] + LEAF_H / 2
        s += (f'<line x1="{cx}" y1="{BR_Y + BR_H}" x2="{cx}" y2="{spine_end}" '
              f'stroke="{color}" stroke-width="1.6"/>\n')
        for li, (leaf, hours) in enumerate(leaves):
            ly = leaf_ys[li] if li < len(leaf_ys) else LEAF_Y2
            s += rect(cx - LEAF_W / 2, ly, LEAF_W, LEAF_H, C['card'], color, rx=8, sw=1.4)
            s += text(cx, ly + 28, leaf, 13.5, C['dark'], 'bold')
            s += text(cx, ly + 50, f'{hours} 人天', 12, color, 'bold')
            total += hours

    # 合计
    s += text(W / 2, 660, f'合计 {total} 人天 · {n} 个阶段 · {sum(len(b[1]) for b in BRANCHES)} 个工作包',
              14, C['dark'], 'bold')
    s += rect(W / 2 - 220, 676, 440, 2, C['line'], C['line'], rx=1, sw=0)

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
