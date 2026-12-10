# -*- coding: utf-8 -*-
"""模板 23：事件流 / 消息流图（生产者 → Topic → 消费者组）。

改哪里：PRODUCERS = [(名称, 说明), ...]；TOPICS = [(Topic 名, 分区数, 说明), ...]；
CONSUMERS = [(名称, 说明), ...]；P2T / T2C 为连线索引与标签。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '事件流 / 消息流图示例'
SUBTITLE = '生产者写入 Topic、消费者组订阅；标出分区数，便于讲吞吐与顺序性'
NOTE = '说明：Topic ≤ 4 个；标出分区数（决定并发上限）与消费组（决定幂等与顺序策略）。'
PRODUCERS = [('问答服务', '每轮问答'), ('评测服务', '每批判测'), ('运营后台', '语料变更')]
TOPICS = [('qa.session', 12, '会话事件'), ('qa.score', 6, '评分结果'), ('kb.change', 3, '知识变更')]
CONSUMERS = [('指标看板', '实时聚合'), ('标注平台', '低分会话'), ('知识飞轮', '语料流水线')]
P2T = [(0, 0, '写入'), (1, 1, '写入'), (2, 2, '发布')]
T2C = [(0, 0, '消费组 A'), (1, 1, '消费组 B'), (2, 2, '消费组 C')]

PX, TX, CX = 110, 620, 1130
PW, PH = 220, 76
TW, TH = 300, 84
CW, CH = 230, 76


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    for x, label in ((PX, '生产者'), (TX, 'Topic（消息中间件）'), (CX, '消费者组')):
        s += text(x + 110, 140, label, 13, C['grey'], 'bold')

    py, ty, cy = {}, {}, {}
    for i, (name, sub) in enumerate(PRODUCERS):
        y = 200 + i * 160
        py[i] = y
        s += (f'<rect x="{PX}" y="{y}" width="{PW}" height="{PH}" rx="10" fill="{CARD}" '
              f'stroke="{C["blue"]}" stroke-width="1.8"/>\n')
        s += text(PX + PW / 2, y + 32, name, 14.5, C['dark'], 'bold')
        s += text(PX + PW / 2, y + 56, sub, 11.5, C['grey'])

    for i, (name, parts, sub) in enumerate(TOPICS):
        y = 190 + i * 160
        ty[i] = y
        s += (f'<rect x="{TX}" y="{y}" width="{TW}" height="{TH}" rx="42" fill="{C["light"]}" '
              f'stroke="{C["green"]}" stroke-width="2"/>\n')
        s += text(TX + TW / 2, y + 34, name, 15, C['dark'], 'bold')
        s += text(TX + TW / 2, y + 58, f'{parts} 分区 · {sub}', 11.5, C['grey'])

    for i, (name, sub) in enumerate(CONSUMERS):
        y = 200 + i * 160
        cy[i] = y
        s += (f'<rect x="{CX}" y="{y}" width="{CW}" height="{CH}" rx="10" fill="{CARD}" '
              f'stroke="{C["orange"]}" stroke-width="1.8"/>\n')
        s += text(CX + CW / 2, y + 32, name, 14.5, C['dark'], 'bold')
        s += text(CX + CW / 2, y + 56, sub, 11.5, C['grey'])

    for a, b, label in P2T:
        y1 = py[a] + PH / 2
        y2 = ty[b] + TH / 2
        mid = (PX + PW + TX) / 2
        s += (f'<path d="M{PX + PW},{y1} L{mid},{y1} L{mid},{y2} L{TX},{y2}" fill="none" '
              f'stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arrow)"/>\n')
        s += text(mid, (y1 + y2) / 2 - 6, label, 11, C['grey'])

    for a, b, label in T2C:
        y1 = ty[a] + TH / 2
        y2 = cy[b] + CH / 2
        mid = (TX + TW + CX) / 2
        s += (f'<path d="M{TX + TW},{y1} L{mid},{y1} L{mid},{y2} L{CX},{y2}" fill="none" '
              f'stroke="{C["orange"]}" stroke-width="1.8" marker-end="url(#arrow)"/>\n')
        s += text(mid, (y1 + y2) / 2 - 6, label, 11, C['grey'])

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
