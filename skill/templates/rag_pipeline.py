# -*- coding: utf-8 -*-
"""模板 47：RAG / LLM 链路图（离线入库 + 在线问答）。

两条泳道：上面是离线入库（每天增量），下面是在线问答。每个环节卡里写两行：
第一行是**可调参数**，第二行是**失败兜底**——评审时看的就是这两行。

改哪里：
* OFFLINE / ONLINE：每行一个环节 (名称, [参数行, 兜底行])
* 卡片尺寸与间距在 LAYOUT 区；两条泳道之间用虚线表示"向量库 → 召回"
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, edge_label, footnote, frame, hbox, rect,  # noqa: E402
                         svg_close, svg_open, text)

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1700, 700

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'RAG / LLM 链路图示例'
SUBTITLE = '上排离线入库、下排在线问答；每张卡两行——第一行参数，第二行失败兜底'
NOTE = '说明：参数为示例值，按自己的语料与 SLA 调；离线与在线分两条泳道，箭头只表示数据流向，不表示耗时。'

# 名称, [参数, 兜底]
OFFLINE = [
    ('文档接入', ['PDF / Word / Markdown', '解析失败 → 死信队列']),
    ('解析与切分', ['chunk 512 · overlap 64', '空文档直接跳过']),
    ('向量化', ['embedding · 批量 64', '限流重试 3 次']),
    ('写入向量库', ['Milvus · 每日增量', '失败 → 整批回滚']),
]

ONLINE = [
    ('Query 改写', ['多轮指代消解', '改写失败用原句']),
    ('召回 top-k', ['k=20 · 余弦相似度', '空结果转人工']),
    ('重排', ['cross-encoder · 取 5', '超时降级到 k=5']),
    ('Prompt 组装', ['模板 + 原文片段', '超长截断到 6k']),
    ('生成 + 引用', ['max_tokens 800', '超时降级模板答复']),
]

CARD_W, CARD_H, GAP = 280, 120, 40
X0 = 70
Y_OFF, Y_ON = 210, 500


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    # 泳道标题
    s += text(X0, Y_OFF - 26, '离线入库（每日 02:00 增量）', 14, C['dark'], 'bold', 'start')
    s += text(X0, Y_ON - 26, '在线问答（P95 ≤ 3.5s）', 14, C['dark'], 'bold', 'start')

    # 离线泳道
    xs_off = []
    for i, (name, lines) in enumerate(OFFLINE):
        x = X0 + i * (CARD_W + GAP)
        xs_off.append(x)
        s += hbox(x, Y_OFF, CARD_W, CARD_H, name, lines, C['blue'], line_size=11.5)
        if i < len(OFFLINE) - 1:
            ax = x + CARD_W + 6
            s += (f'<line x1="{ax}" y1="{Y_OFF + CARD_H / 2}" x2="{ax + GAP - 12}" '
                  f'y2="{Y_OFF + CARD_H / 2}" stroke="{C["blue"]}" stroke-width="1.8" '
                  f'marker-end="url(#arrow)"/>\n')

    # 在线泳道
    xs_on = []
    for i, (name, lines) in enumerate(ONLINE):
        x = X0 + i * (CARD_W + GAP)
        xs_on.append(x)
        s += hbox(x, Y_ON, CARD_W, CARD_H, name, lines, C['blue'], line_size=11.5)
        if i < len(ONLINE) - 1:
            ax = x + CARD_W + 6
            s += (f'<line x1="{ax}" y1="{Y_ON + CARD_H / 2}" x2="{ax + GAP - 12}" '
                  f'y2="{Y_ON + CARD_H / 2}" stroke="{C["blue"]}" stroke-width="1.8" '
                  f'marker-end="url(#arrow)"/>\n')

    # 向量库 → 召回：两泳道之间的虚线（走两排之间的空白，不穿卡片）
    from_x = xs_off[-1] + CARD_W / 2
    to_x = xs_on[1] + CARD_W / 2
    mid_y = (Y_OFF + CARD_H + Y_ON) / 2
    s += (f'<path d="M{from_x:.0f},{Y_OFF + CARD_H} L{from_x:.0f},{mid_y:.0f} '
          f'L{to_x:.0f},{mid_y:.0f} L{to_x:.0f},{Y_ON}" fill="none" stroke="{C["green"]}" '
          f'stroke-width="2" stroke-dasharray="6 5" marker-end="url(#arrowG)"/>\n')
    s += edge_label((from_x + to_x) / 2, mid_y - 12, '向量检索', 11.5, C['green'])

    # 离线泳道右侧的说明条（在线泳道更宽，这里才有空位）
    note_x = 1370
    s += rect(note_x, Y_OFF, 200, CARD_H, C['orange_soft'], C['orange'], rx=8, sw=1.4)
    s += text(note_x + 16, Y_OFF + 28, '失败即降级', 12.5, C['orange'], 'bold', 'start')
    s += text(note_x + 16, Y_OFF + 54, '不静默失败：', 11, C['grey'], 'normal', 'start')
    s += text(note_x + 16, Y_OFF + 74, '空召回转人工，', 11, C['grey'], 'normal', 'start')
    s += text(note_x + 16, Y_OFF + 94, '超时走模板答复。', 11, C['grey'], 'normal', 'start')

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
