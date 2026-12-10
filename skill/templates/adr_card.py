# -*- coding: utf-8 -*-
"""模板 58：ADR 决策记录（背景 → 选项对比 → 结论 → 代价）。

技术决策最怕"当时为什么这么定"没人记得。这张图画的是决策本身：
待定问题、候选方案对比、选定哪个、代价是什么、什么情况下推翻。

改哪里：
* TITLE / STATUS / DATE：决策标题与状态（提议 / 已采纳 / 已废弃）
* OPTIONS：候选方案 [(名称, [优点...], [缺点...], 是否选中), ...]
* DECISION / CONSEQUENCES：结论一句话 + 代价与推翻条件
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W = 1460

# ---- 固定文案：要出别的语言版本，只改下面几行（不影响布局）----
# ---- chrome text: edit these lines to re-label the figure ----
TITLE = 'ADR-014：向量库选型'
STATUS = '已采纳'
DATE = '2026-11-28'
QUESTION = '检索要支持 2000 万条切片、P95 召回 < 80ms，选哪个向量库？'

# (名称, [优点...], [缺点...], 是否选中)
OPTIONS = [
    ('Milvus 自建', ['量级足够，社区活跃', '可内网部署'], ['需自己运维、扩容有学习成本'], True),
    ('托管向量服务', ['零运维、上手快'], ['成本随量线性涨', '数据出网需过合规'], False),
    ('pgvector', ['复用现有 PG，运维简单'], ['2000 万量级 P95 不达标'], False),
]

DECISION = '选 Milvus 自建：唯一同时满足量级与 P95 的方案。'
NEGATIVES = '代价：多一套有状态服务；需投入 1 人 2 周做备份与扩容演练。'
REVISIT = '推翻条件：量级超过 1 亿，或运维人力不足 0.5 人时，重新评估托管方案。'
NOTE = ('说明：一页一条决策；选项写"当时考虑过什么"，代价写"我们接受了什么"，'
        '推翻条件写"什么变了就该重开"。')

X0, Y0 = 70, 200
CARD_W = 440
GAP = 22

# 卡片高度按"最满的那个选项"推导：写三条优点也不会溢出，只写一条也不会留一大片空白
LINE_H = 28
CARD_H = 78 + max(len(p) * LINE_H + 8 + len(c) * LINE_H for _n, p, c, _x in OPTIONS) + 24
BOX_H = 140
H = Y0 + CARD_H + 40 + BOX_H + 70


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, QUESTION)

    # 状态徽标
    s += rect(W - 300, 46, 96, 30, C['green_soft'], C['green'], rx=15, sw=1.4)
    s += text(W - 252, 66, STATUS, 12.5, C['green'], 'bold')
    s += text(W - 190, 66, DATE, 12, C['grey'], 'normal', 'start')

    # 选项卡
    for i, (name, pros, cons, chosen) in enumerate(OPTIONS):
        x = X0 + i * (CARD_W + GAP)
        stroke = C['green'] if chosen else C['line']
        s += rect(x, Y0, CARD_W, CARD_H, C['card'], stroke, rx=10, sw=2.0 if chosen else 1.2)
        # 标题带
        s += (f'<path d="M{x},{Y0 + 48} V{Y0 + 10} A10,10 0 0 1 {x + 10},{Y0} '
              f'H{x + CARD_W - 10} A10,10 0 0 1 {x + CARD_W},{Y0 + 10} V{Y0 + 48} Z" '
              f'fill="{C["green"] if chosen else C["blue"]}" opacity="0.14"/>\n')
        s += text(x + 20, Y0 + 31, name, 15, C['green'] if chosen else C['dark'], 'bold', 'start')
        if chosen:
            s += rect(x + CARD_W - 76, Y0 + 12, 58, 24, C['green'], C['green'], rx=12, sw=0)
            s += text(x + CARD_W - 47, Y0 + 29, '选中', 11, C['white'], 'bold')

        yy = Y0 + 78
        for line in pros:
            s += text(x + 20, yy, '＋', 13, C['green'], 'bold', 'start')
            s += text(x + 42, yy, line, 12, C['dark'], 'normal', 'start')
            yy += LINE_H
        yy += 8
        for line in cons:
            s += text(x + 20, yy, '－', 13, C['red'], 'bold', 'start')
            s += text(x + 42, yy, line, 12, C['grey'], 'normal', 'start')
            yy += LINE_H

    # 结论 + 代价 + 推翻条件
    dy = Y0 + CARD_H + 40
    s += rect(X0, dy, W - 2 * X0, BOX_H, C['green_soft'], C['green'], rx=10, sw=1.6)
    s += text(X0 + 24, dy + 36, DECISION, 14.5, C['green'], 'bold', 'start')
    s += text(X0 + 24, dy + 72, NEGATIVES, 12, C['dark'], 'normal', 'start')
    s += text(X0 + 24, dy + 100, REVISIT, 12, C['grey'], 'normal', 'start')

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
