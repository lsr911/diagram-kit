# -*- coding: utf-8 -*-
"""模板 34：矩形树图 Treemap（占比结构）。

改哪里：ITEMS = [(名称, 权重, 颜色), ...]；按面积自动切分（二分法，横向/纵向交替）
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
TITLE = '矩形树图示例'
SUBTITLE = '面积 = 占比，颜色 = 分组；比饼图更容易看清小份额，适合讲“用例分布”'
ITEMS = [
    ('星河', 1248, C['blue']),
    ('磐石', 859, C['blue']),
    ('潮汐', 713, C['green']),
    ('森语', 666, C['green']),
    ('云帆', 410, C['orange']),
]

X0, Y0, X1, Y1 = 90, 170, 1210, 690


def layout(items, x0, y0, x1, y1, horizontal=True):
    """按面积二分：返回 [(x, y, w, h, item), ...]。"""
    if not items:
        return []
    if len(items) == 1:
        return [(x0, y0, x1 - x0, y1 - y0, items[0])]
    total = sum(it[1] for it in items)
    acc, cut = 0, 1
    for i, it in enumerate(items):
        acc += it[1]
        if acc >= total / 2:
            cut = i + 1
            break
    left, right = items[:cut], items[cut:]
    lw = sum(it[1] for it in left) / total
    if horizontal:
        mid = x0 + (x1 - x0) * lw
        return (layout(left, x0, y0, mid, y1, False)
                + layout(right, mid, y0, x1, y1, False))
    mid = y0 + (y1 - y0) * lw
    return (layout(left, x0, y0, x1, mid, True)
            + layout(right, x0, mid, x1, y1, True))


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    total = sum(i[1] for i in ITEMS)
    for x, y, w, h, (name, value, color) in layout(ITEMS, X0, Y0, X1, Y1):
        s += f'<rect x="{x + 2:.0f}" y="{y + 2:.0f}" width="{w - 4:.0f}" height="{h - 4:.0f}" rx="6" fill="{color}" opacity="0.85"/>\n'
        if w > 110 and h > 60:
            s += text(x + w / 2, y + h / 2 - 6, name, 17, '#FFFFFF', 'bold')
            s += text(x + w / 2, y + h / 2 + 20, f'{value:,}（{value / total * 100:.1f}%）', 12, '#FFFFFF')
        elif w > 60 and h > 40:
            s += text(x + w / 2, y + h / 2 + 2, f'{value / total * 100:.0f}%', 12, '#FFFFFF', 'bold')

    s += footnote(f'说明：条目 ≤ 8；面积小于 3% 的项建议合并成“其他”。合计 {total:,}。', W, H)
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
