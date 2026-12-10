# -*- coding: utf-8 -*-
"""模板 35：组织架构图（汇报关系 / 责任分工）。

改哪里：ROOT = (名称, 说明)；UNITS = [(部门, 负责人, [(成员, 职责), ...], 颜色), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '组织架构图示例'
SUBTITLE = '上层是汇报线、下层是职责分工；适合讲“这事谁负责、怎么协同”'
NOTE = '说明：层级 ≤ 3；只画到“小组/职责”这一层，具体人名放表格，避免人员变动就要重画。'
ROOT = ('质量与效能中心', '统一质量标准 · 共享评测能力')
UNITS = [
    ('测试工程组', '负责人 A', [('评测平台', '标准集与跑批'), ('自动化', '接口与 UI')], C['blue']),
    ('质量运营组', '负责人 B', [('语料治理', '知识飞轮'), ('数据分析', '根因看板')], C['green']),
    ('工具研发组', '负责人 C', [('插件开发', 'diagram-kit'), ('平台集成', 'CI/CD 门禁')], C['orange']),
]

ROOT_W, ROOT_H = 380, 76
UNIT_W, UNIT_H = 340, 96
ITEM_W, ITEM_H = 150, 66


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    rx = (W - ROOT_W) / 2
    s += (f'<rect x="{rx}" y="140" width="{ROOT_W}" height="{ROOT_H}" rx="10" fill="{C["light"]}" '
          f'stroke="{C["dark"]}" stroke-width="2.2"/>\n')
    s += text(W / 2, 172, ROOT[0], 17, C['dark'], 'bold')
    s += text(W / 2, 198, ROOT[1], 11.5, C['grey'])

    n = len(UNITS)
    span = (W - 160) / n
    unit_y = 330
    # 主干
    s += (f'<line x1="{W / 2}" y1="216" x2="{W / 2}" y2="276" stroke="{C["grey"]}" stroke-width="2"/>\n')
    s += (f'<line x1="{80 + span / 2}" y1="276" x2="{W - 80 - span / 2}" y2="276" '
          f'stroke="{C["grey"]}" stroke-width="2"/>\n')

    for i, (name, owner, items, color) in enumerate(UNITS):
        cx = 80 + span * i + span / 2
        s += (f'<line x1="{cx}" y1="276" x2="{cx}" y2="{unit_y}" stroke="{C["grey"]}" stroke-width="2"/>\n')
        s += (f'<rect x="{cx - UNIT_W / 2}" y="{unit_y}" width="{UNIT_W}" height="{UNIT_H}" rx="10" '
              f'fill="{CARD}" stroke="{color}" stroke-width="2"/>\n')
        s += text(cx, unit_y + 36, name, 16, C['dark'], 'bold')
        s += text(cx, unit_y + 62, owner, 11.5, C['grey'])
        s += text(cx, unit_y + 82, f'{len(items)} 个小组', 10.5, color)

        # 子项
        gap = 24
        total = len(items) * ITEM_W + (len(items) - 1) * gap
        x0 = cx - total / 2
        item_y = unit_y + UNIT_H + 56
        s += (f'<line x1="{cx}" y1="{unit_y + UNIT_H}" x2="{cx}" y2="{item_y - 20}" '
              f'stroke="{C["grey"]}" stroke-width="1.6"/>\n')
        s += (f'<line x1="{x0 + ITEM_W / 2}" y1="{item_y - 20}" x2="{x0 + total - ITEM_W / 2}" '
              f'y2="{item_y - 20}" stroke="{C["grey"]}" stroke-width="1.6"/>\n')
        for k, (iname, iduty) in enumerate(items):
            ix = x0 + k * (ITEM_W + gap)
            s += (f'<line x1="{ix + ITEM_W / 2}" y1="{item_y - 20}" x2="{ix + ITEM_W / 2}" '
                  f'y2="{item_y}" stroke="{C["grey"]}" stroke-width="1.6"/>\n')
            s += (f'<rect x="{ix}" y="{item_y}" width="{ITEM_W}" height="{ITEM_H}" rx="8" '
                  f'fill="{CARD}" stroke="{color}" stroke-width="1.4"/>\n')
            s += text(ix + ITEM_W / 2, item_y + 28, iname, 13, C['dark'], 'bold')
            s += text(ix + ITEM_W / 2, item_y + 50, iduty, 10.5, C['grey'])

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
