# -*- coding: utf-8 -*-
"""模板 19：风险矩阵（概率 × 影响 四象限）。

改哪里：RISKS = [(编号, 简述, 影响 1-3, 概率 1-3, 等级 'H'/'M'/'L'), ...]
影响：3=高 2=中 1=低；概率：3=高 2=中 1=低
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1300, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '风险矩阵示例'
SUBTITLE = '横轴概率、纵轴影响；右上角优先处理，左下角可接受并观察'
NOTE = '说明：等级 = 影响 × 概率；同一格出现多个风险时纵向排开，编号与正文风险清单对应。'
RISKS = [
    ('R1', '语料更新滞后', 3, 3, 'H'),
    ('R2', '产品识别误判', 3, 2, 'H'),
    ('R3', '兜底链路超时', 2, 3, 'M'),
    ('R4', '评分口径漂移', 2, 2, 'M'),
    ('R5', '并发扩容不足', 3, 1, 'M'),
    ('R6', '依赖接口变更', 1, 3, 'L'),
    ('R7', '文档缺失', 1, 1, 'L'),
]
GRID_X, GRID_Y, GRID_W, GRID_H = 230, 170, 720, 540
LEVEL_COLOR = {'H': C['red'], 'M': C['orange'], 'L': C['green']}


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    cell_w, cell_h = GRID_W / 3, GRID_H / 3
    # 背景色块
    for col in range(3):
        for row in range(3):
            prob = col + 1          # 1 左 → 3 右
            impact = 3 - row        # 3 上 → 1 下
            score = prob * impact
            fill = C['red_soft'] if score >= 6 else (C['orange_soft'] if score >= 3 else C['green_soft'])
            s += (f'<rect x="{GRID_X + col * cell_w}" y="{GRID_Y + row * cell_h}" '
                  f'width="{cell_w}" height="{cell_h}" fill="{fill}" stroke="{C["bg"]}" stroke-width="2"/>\n')

    # 轴标签
    s += text(GRID_X + GRID_W / 2, GRID_Y + GRID_H + 52, '发生概率  →', 14, C['dark'], 'bold')
    s += text(GRID_X - 78, GRID_Y + GRID_H / 2 - 10, '影', 14, C['dark'], 'bold')
    s += text(GRID_X - 78, GRID_Y + GRID_H / 2 + 12, '响', 14, C['dark'], 'bold')
    for i, name in enumerate(('低', '中', '高')):
        s += text(GRID_X + cell_w * i + cell_w / 2, GRID_Y + GRID_H + 26, name, 12.5, C['grey'])
        s += text(GRID_X - 26, GRID_Y + cell_h * (2 - i) + cell_h / 2 + 5, name, 12.5, C['grey'], 'normal', 'end')

    # 风险点：同一格内分散排布
    buckets = {}
    for code, name, impact, prob, level in RISKS:
        buckets.setdefault((impact, prob), []).append((code, name, level))
    for (impact, prob), items in buckets.items():
        col = prob - 1
        row = 3 - impact
        cx = GRID_X + col * cell_w + cell_w / 2
        cy = GRID_Y + row * cell_h + cell_h / 2
        n = len(items)
        for k, (code, name, level) in enumerate(items):
            dy = (k - (n - 1) / 2) * 46
            w = 168
            s += (f'<rect x="{cx - w / 2}" y="{cy + dy - 18}" width="{w}" height="36" rx="8" '
                  f'fill="{CARD}" stroke="{LEVEL_COLOR[level]}" stroke-width="1.8"/>\n')
            s += text(cx - w / 2 + 14, cy + dy + 5, code, 12, LEVEL_COLOR[level], 'bold', 'start')
            s += text(cx - w / 2 + 46, cy + dy + 5, name, 12.5, C['dark'], 'normal', 'start')

    # 图例
    lx = 1000
    for i, (label, color) in enumerate((('高（优先处理）', C['red']), ('中（计划处理）', C['orange']),
                                        ('低（观察）', C['green']))):
        s += f'<rect x="{lx}" y="{200 + i * 40}" width="18" height="14" fill="{color}"/>\n'
        s += text(lx + 26, 212 + i * 40, label, 12.5, C['dark'], 'normal', 'start')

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
