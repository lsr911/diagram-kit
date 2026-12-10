# -*- coding: utf-8 -*-
"""模板 1：分层架构图（AI 能力层 / 执行层 / 分析层）。

改哪里：
* LAYERS 里的 (层标题, 色, [(卡片标题, 副标题), ...])
* 画布宽高、卡片宽高在 LAYOUT 区
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, arrow, box, frame, footnote, legend, svg_close, svg_open, text)  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1600, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '分层架构示例'
SUBTITLE = '三层结构：能力层 → 执行层 → 分析层，每层四张卡片'
NOTE = '说明：示例数据，替换 LAYERS 即可复用；层间可再加纵向箭头表示上下游。'

LAYERS = [
    ('① 能力层：AI 问答能力', C['blue'], [
        ('深度思考 / 深度检索', '灰度放开 · ES 优化'),
        ('深搜预取与兜底', '终止态 · 双来源'),
        ('产品识别闭环', '富化 · 去重 · 别名'),
        ('多轮与群聊', '字段超长 · 节点乱序'),
    ]),
    ('② 执行层：评测与监控', C['green'], [
        ('用例装载', '标准集 / 产品线'),
        ('全链路跑批', '单题约 45 秒'),
        ('自动评分', 'AI 评分 4→0'),
        ('健康监控', '60s 采样'),
    ]),
    ('③ 分析层：归因与闭环', C['orange'], [
        ('根因归类', '六类根因'),
        ('复测对比', '稳定 / 偶发'),
        ('语料补传', 'skill 流水线'),
        ('回归验证', '准确率变化'),
    ]),
]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)
    s += legend(980, 108, [('能力层', C['blue']), ('执行层', C['green']), ('分析层', C['orange'])])

    card_w, card_h, gap_x = 340, 92, 32
    x0 = 60
    y = 150
    for title, color, cards in LAYERS:
        s += text(x0, y + 18, title, 15, C['dark'], 'bold', 'start')
        y += 32
        for i, (label, sub) in enumerate(cards):
            cx = x0 + i * (card_w + gap_x)
            s += box(cx, y, card_w, card_h, label, sub, C['lighter'], color, size=16, sub_size=12)
            if i < len(cards) - 1:
                s += arrow(cx + card_w + 4, y + card_h / 2, cx + card_w + gap_x - 6, y + card_h / 2,
                           color, width=1.6)
        y += card_h + 36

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
