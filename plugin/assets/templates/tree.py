# -*- coding: utf-8 -*-
"""模板 15：树状分类图（两级分类 / 模块树）。

改哪里：ROOT = 根节点文字；BRANCHES = [(分支名, [子节点, ...], 颜色), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 780

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '树状分类图示例'
SUBTITLE = '根 → 分支 → 叶子，适合讲能力地图、模块归属、问题分类体系'
NOTE = '说明：分支 3~5 个、每支叶子 2~4 个最易读；超过 4 个分支建议改成两列或拆图。'
ROOT = '智能问答产品能力'
BRANCHES = [
    ('理解', ['产品识别', '意图澄清', '多轮记忆'], C['blue']),
    ('知识', ['语料管理', '切分与召回', '答案溯源'], C['green']),
    ('生成', ['深度思考', '兜底降级', '安全围栏'], C['orange']),
    ('评测', ['标准集', '自动评分', '根因归类'], C['grey']),
]

ROOT_W, ROOT_H = 320, 62
BRANCH_W, BRANCH_H = 210, 54
LEAF_W, LEAF_H = 180, 46


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    root_x, root_y = (W - ROOT_W) / 2, 130
    s += (f'<rect x="{root_x}" y="{root_y}" width="{ROOT_W}" height="{ROOT_H}" rx="10" '
          f'fill="{C["light"]}" stroke="{C["dark"]}" stroke-width="2"/>\n')
    s += text(W / 2, root_y + 39, ROOT, 17, C['dark'], 'bold')

    n = len(BRANCHES)
    col_w = (W - 120) / n
    branch_y = 270
    leaf_y = 400
    for i, (bname, leaves, color) in enumerate(BRANCHES):
        cx = 60 + col_w * i + col_w / 2
        bx = cx - BRANCH_W / 2
        # 根 → 分支
        s += (f'<path d="M{W / 2},{root_y + ROOT_H} L{W / 2},{root_y + 60} L{cx},{root_y + 60} '
              f'L{cx},{branch_y}" fill="none" stroke="{color}" stroke-width="1.8"/>\n')
        s += (f'<rect x="{bx}" y="{branch_y}" width="{BRANCH_W}" height="{BRANCH_H}" rx="8" '
              f'fill="{CARD}" stroke="{color}" stroke-width="1.8"/>\n')
        s += text(cx, branch_y + 34, bname, 15.5, C['dark'], 'bold')

        # 分支 → 叶子
        leaf_gap = 18
        total_h = len(leaves) * LEAF_H + (len(leaves) - 1) * leaf_gap
        start_y = leaf_y + (250 - total_h) / 2
        spine_end = start_y + (len(leaves) - 1) * (LEAF_H + leaf_gap) + LEAF_H / 2
        s += (f'<line x1="{cx}" y1="{branch_y + BRANCH_H}" x2="{cx}" y2="{spine_end}" '
              f'stroke="{color}" stroke-width="1.8"/>\n')
        for li, leaf in enumerate(leaves):
            ly = start_y + li * (LEAF_H + leaf_gap)
            lx = cx - LEAF_W / 2
            s += (f'<rect x="{lx}" y="{ly}" width="{LEAF_W}" height="{LEAF_H}" rx="8" fill="{CARD}" '
                  f'stroke="{color}" stroke-width="1.4"/>\n')
            s += text(cx, ly + 29, leaf, 13.5, C['dark'])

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
