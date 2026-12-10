# -*- coding: utf-8 -*-
"""模板 16：UML 接口调用时序图（参与者 + 生命线 + 消息）。

改哪里：
ACTORS = ['客户端', '网关', '问答服务', '知识库']
MESSAGES = [(起点参与者索引, 终点参与者索引, '消息', '备注'), ...]  # 按时间顺序
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, edge_label, frame, footnote, svg_close, svg_open, text,
                         theme_from_argv)  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'UML 接口调用时序图示例'
SUBTITLE = '竖线是生命线、箭头是消息、自上而下是时间；适合接口联调与性能定位'
NOTE = '说明：参与者 ≤ 6 个；消息按时间顺序排列，可只标关键接口与耗时，不必画满所有调用。'
ACTORS = ['客户端', 'API 网关', '问答服务', '知识库', '兜底模型']
MESSAGES = [
    (0, 1, 'POST /ask', '携带 sessionId、productId'),
    (1, 2, '转发请求', '鉴权、限流后路由'),
    (2, 2, '产品识别', '本地匹配 + 历史画像'),
    (2, 3, '检索知识', '向量召回 TOP5'),
    (3, 2, '返回片段', '带来源与相似度'),
    (2, 2, '生成答案', '融合溯源片段'),
    (2, 4, '兜底判定（可选）', '低置信时调用'),
    (2, 1, '返回答案', 'messageId 全链路'),
    (1, 0, '200 OK', '含耗时与命中信息'),
]

ACTOR_Y = 150
LIFE_TOP = 200
LIFE_BOTTOM = 720
MSG_TOP = 250
MSG_STEP = 52


def actor_x(i):
    left, right = 120, W - 120
    return left + (right - left) * i / (len(ACTORS) - 1)


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    # 参与者头
    for i, name in enumerate(ACTORS):
        x = actor_x(i)
        w = 168
        s += (f'<rect x="{x - w / 2}" y="{ACTOR_Y - 26}" width="{w}" height="52" rx="8" '
              f'fill="{CARD}" stroke="{C["blue"]}" stroke-width="1.8"/>\n')
        s += text(x, ACTOR_Y + 6, name, 14.5, C['dark'], 'bold')

    # 生命线
    for i in range(len(ACTORS)):
        x = actor_x(i)
        s += (f'<line x1="{x}" y1="{ACTOR_Y + 26}" x2="{x}" y2="{LIFE_BOTTOM}" '
              f'stroke="{C["grey"]}" stroke-width="1.4" stroke-dasharray="6 5"/>\n')

    # 消息
    y = MSG_TOP
    for src, dst, label, note in MESSAGES:
        x1, x2 = actor_x(src), actor_x(dst)
        if src == dst:  # 自调用
            s += (f'<path d="M{x1},{y - 12} L{x1 + 54},{y - 12} L{x1 + 54},{y + 14} L{x1 + 4},{y + 14}" '
                  f'fill="none" stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arrow)"/>\n')
            s += edge_label(x1 + 66, y - 6, label, 12.5, C['dark'], 'start')
            if note:
                s += edge_label(x1 + 66, y + 16, note, 11.5, anchor='start')
        else:
            direction = 1 if x2 > x1 else -1
            s += (f'<line x1="{x1 + 4 * direction}" y1="{y}" x2="{x2 - 8 * direction}" y2="{y}" '
                  f'stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arrow)"/>\n')
            mid = (x1 + x2) / 2
            s += edge_label(mid, y - 10, label, 12.5, C['dark'])
            if note:
                s += edge_label(mid, y + 18, note, 11.5)
        y += MSG_STEP

    # 时间轴
    s += (f'<line x1="60" y1="{MSG_TOP - 20}" x2="60" y2="{MSG_TOP + MSG_STEP * len(MESSAGES) - 20}" '
          f'stroke="{C["line"]}" stroke-width="2"/>\n')
    s += (f'<path d="M60,{MSG_TOP + MSG_STEP * len(MESSAGES) - 26} l-6,10 l12,0 z" fill="{C["line"]}"/>\n')
    s += text(46, MSG_TOP + MSG_STEP * len(MESSAGES) / 2, '时间', 12.5, C['grey'], 'normal', 'middle')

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
