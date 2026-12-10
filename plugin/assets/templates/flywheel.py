# -*- coding: utf-8 -*-
"""模板 33：飞轮 / 循环图（强化回路）。

改哪里：HUB = (中心标题, 说明)；STEPS = [(步骤名, 说明, 颜色), ...]（3~6 步，首尾相接）
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1300, 900

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '飞轮 / 循环图示例'
SUBTITLE = '六个环节首尾相接，中心是累积的资产；强调“越转越快”，不是单向流程'
NOTE = '说明：步骤 3~6 个、每步四字以内；箭头方向必须首尾闭合，否则不是飞轮。'
HUB = ('知识飞轮', '每转一圈，语料更准、答案更好')
STEPS = [
    ('知识输入', '业务方登记文档', C['blue']),
    ('知识采集', '按季度拉取增量', C['blue']),
    ('知识处理', 'docgate → Markdown 切分', C['green']),
    ('知识导入', '绑定量产机器人', C['green']),
    ('准确率测试', '标准集跑批 + AI 评分', C['orange']),
    ('标注回流', '点踩会话进飞轮', C['orange']),
]

CX, CY, R = 650, 470, 300
NODE_R = 78


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    n = len(STEPS)
    pts = []
    for i in range(n):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        pts.append((CX + R * math.cos(ang), CY + R * math.sin(ang)))

    # 弧线箭头
    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        a1 = math.atan2(a[1] - CY, a[0] - CX)
        a2 = math.atan2(b[1] - CY, b[0] - CX)
        if a2 < a1:
            a2 += 2 * math.pi
        mid = (a1 + a2) / 2
        start = (CX + (R - 8) * math.cos(a1 + 0.22), CY + (R - 8) * math.sin(a1 + 0.22))
        end = (CX + (R - 8) * math.cos(a2 - 0.22), CY + (R - 8) * math.sin(a2 - 0.22))
        s += (f'<path d="M{start[0]:.0f},{start[1]:.0f} A{R - 8},{R - 8} 0 0 1 {end[0]:.0f},{end[1]:.0f}" '
              f'fill="none" stroke="{C["grey"]}" stroke-width="2" marker-end="url(#arrow)"/>\n')

    # 中心
    s += (f'<circle cx="{CX}" cy="{CY}" r="150" fill="{C["light"]}" stroke="{C["blue"]}" stroke-width="2"/>\n')
    s += text(CX, CY - 8, HUB[0], 22, C['dark'], 'bold')
    s += text(CX, CY + 26, HUB[1], 12, C['grey'])
    s += text(CX, CY + 54, '资产随时间累积', 11.5, C['grey'])

    # 节点
    for i, (name, sub, color) in enumerate(STEPS):
        x, y = pts[i]
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{NODE_R}" fill="{CARD}" stroke="{color}" stroke-width="2.2"/>\n'
        s += text(x, y - 6, name, 14.5, C['dark'], 'bold')
        s += text(x, y + 20, sub, 10.5, C['grey'])
        s += text(x, y - NODE_R - 14, f'{i + 1}', 12, color, 'bold')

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
