# -*- coding: utf-8 -*-
"""模板 13：桑基图（流量 / 成本拆解）。

改哪里：LEFT = [(名称, 值), ...]；RIGHT = [(名称, 值), ...]；
FLOWS = [(左索引, 右索引, 值), ...]（左侧合计 = 右侧合计 = 流量总和）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text  # noqa: E402

W, H = 1400, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '桑基图示例'
SUBTITLE = '左侧来源、右侧去向，带宽 = 流量大小；适合拆解“问题从哪来、落到哪类”'
LEFT = [('人工排查', 45), ('自动归因', 30), ('业务反馈', 15), ('监控告警', 10)]
RIGHT = [('产品识别问题', 32), ('语料缺失', 28), ('链路超时', 22), ('评分口径', 18)]
FLOWS = [(0, 0, 18), (0, 1, 15), (0, 2, 12), (1, 0, 14), (1, 1, 10), (1, 3, 6),
         (2, 2, 8), (2, 3, 7), (3, 0, 0), (3, 3, 5), (3, 2, 2), (3, 1, 3)]

COL_L, COL_R = 210, 1090
NODE_W = 26
TOP, BOTTOM = 170, 690


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    total = sum(v for _, v in LEFT)
    span = BOTTOM - TOP
    gap = 26

    def layout(nodes):
        usable = span - gap * (len(nodes) - 1)
        pos, y = {}, TOP
        for i, (_, v) in enumerate(nodes):
            h = usable * v / total
            pos[i] = (y, h)
            y += h + gap
        return pos

    lpos, rpos = layout(LEFT), layout(RIGHT)

    # 连接带
    lcursor = {i: lpos[i][0] for i in lpos}
    rcursor = {i: rpos[i][0] for i in rpos}
    for li, ri, v in FLOWS:
        if v <= 0:
            continue
        lh = (lpos[li][1]) * v / LEFT[li][1]
        rh = (rpos[ri][1]) * v / RIGHT[ri][1]
        y0, y1 = lcursor[li], lcursor[li] + lh
        y2, y3 = rcursor[ri], rcursor[ri] + rh
        lcursor[li] += lh
        rcursor[ri] += rh
        x0, x1 = COL_L + NODE_W, COL_R
        d = (f'M{x0},{y0:.1f} C{(x0 + x1) / 2:.1f},{y0:.1f} {(x0 + x1) / 2:.1f},{y2:.1f} {x1},{y2:.1f} '
             f'L{x1},{y3:.1f} C{(x0 + x1) / 2:.1f},{y3:.1f} {(x0 + x1) / 2:.1f},{y1:.1f} {x0},{y1:.1f} Z')
        s += f'<path d="{d}" fill="{C["blue"]}" opacity="0.22"/>\n'
        s += text(x0 + 34, (y0 + y1) / 2 + 5, str(v), 12, C['dark'], 'bold', 'start')

    # 节点
    for i, (name, v) in enumerate(LEFT):
        y, h = lpos[i]
        s += f'<rect x="{COL_L}" y="{y:.1f}" width="{NODE_W}" height="{h:.1f}" rx="4" fill="{C["deep"]}"/>\n'
        s += text(COL_L - 16, y + h / 2 + 5, name, 14.5, C['dark'], 'bold', 'end')
        s += text(COL_L - 16, y + h / 2 + 26, f'{v}', 12, C['grey'], 'normal', 'end')
    for i, (name, v) in enumerate(RIGHT):
        y, h = rpos[i]
        s += f'<rect x="{COL_R}" y="{y:.1f}" width="{NODE_W}" height="{h:.1f}" rx="4" fill="{C["blue"]}"/>\n'
        s += text(COL_R + NODE_W + 16, y + h / 2 + 5, name, 14.5, C['dark'], 'bold', 'start')
        s += text(COL_R + NODE_W + 16, y + h / 2 + 26, f'{v}', 12, C['grey'], 'normal', 'start')

    s += text(COL_L + NODE_W / 2, 140, '来源', 14, C['grey'], 'bold')
    s += text(COL_R + NODE_W / 2, 140, '去向', 14, C['grey'], 'bold')
    s += footnote(f'说明：两侧合计均为 {total}；带宽与数值成正比，连线用同一色系避免喧宾夺主。', W, H)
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
