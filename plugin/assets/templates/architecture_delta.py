# -*- coding: utf-8 -*-
"""模板 38：架构演进对比（Before / After 双拓扑 + 变更清单）。

改哪里：BEFORE / AFTER = [(节点, 副标题, x, y, 颜色), ...]；CHANGES = [(类型 'add'|'del'|'mod', 文字), ...]
坐标相对各自面板左上角（0..PANEL_W）。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1560, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '架构演进对比示例'
SUBTITLE = '左 Before、右 After，中间列出增删改；适合讲“这次改造到底动了什么”'
NOTE = '说明：两侧节点 ≤ 6 个、变更 ≤ 6 条；只画发生变化的部分，没动的组件不必出现。'
PANEL_W, PANEL_H = 540, 400
PANEL_Y = 170
NW, NH = 220, 72

BEFORE = [
    ('Web', '单体前端', 40, 40, C['grey']),
    ('服务', '单体应用', 40, 170, C['grey']),
    ('数据库', '单主 MySQL', 40, 300, C['grey']),
]
AFTER = [
    ('Web / App', '前后端分离', 40, 40, C['blue']),
    ('API 网关', '鉴权限流', 290, 40, C['blue']),
    ('问答服务', '无状态 ×3', 40, 170, C['green']),
    ('知识库', '向量 + 全文', 290, 170, C['green']),
    ('MySQL', '主从', 40, 300, C['orange']),
    ('Redis / ES', '缓存与检索', 290, 300, C['orange']),
]
CHANGES = [
    ('add', '拆出 API 网关与问答服务'),
    ('add', '引入 Redis 缓存与 ES 检索'),
    ('mod', '数据库由单主改主从'),
    ('del', '下线单体前端的历史页面'),
]


def panel(x0, title, nodes, tint):
    s = (f'<rect x="{x0}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" rx="12" '
         f'fill="{tint}" stroke="{C["line"]}" stroke-width="1.6"/>\n')
    s += text(x0 + 20, PANEL_Y - 12, title, 14.5, C['dark'], 'bold', 'start')
    for name, sub, x, y, color in nodes:
        s += (f'<rect x="{x0 + x}" y="{PANEL_Y + y}" width="{NW}" height="{NH}" rx="8" '
              f'fill="{CARD}" stroke="{color}" stroke-width="1.8"/>\n')
        s += text(x0 + x + NW / 2, PANEL_Y + y + 30, name, 14, C['dark'], 'bold')
        s += text(x0 + x + NW / 2, PANEL_Y + y + 54, sub, 11, C['grey'])
    return s


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    left_x, right_x = 60, 960
    s += panel(left_x, 'Before · 现状', BEFORE, C['lighter'])
    s += panel(right_x, 'After · 目标', AFTER, C['light'])

    # 变更清单（中间竖条）
    cx = 640
    s += (f'<rect x="{cx}" y="{PANEL_Y}" width="280" height="{PANEL_H}" rx="12" '
          f'fill="{CARD}" stroke="{C["blue"]}" stroke-width="1.6"/>\n')
    s += text(cx + 140, PANEL_Y + 34, '变更清单', 14.5, C['dark'], 'bold')
    color_of = {'add': C['green'], 'del': '#C00000', 'mod': C['orange']}
    tag_of = {'add': '＋', 'del': '－', 'mod': '～'}
    ny = PANEL_Y + 70
    for kind, label in CHANGES:
        s += f'<circle cx="{cx + 26}" cy="{ny - 5}" r="10" fill="{color_of[kind]}" opacity="0.14"/>\n'
        s += text(cx + 26, ny, tag_of[kind], 13, color_of[kind], 'bold')
        s += text(cx + 48, ny, label, 11.5, C['dark'], 'normal', 'start')
        ny += 46

    # 左右箭头
    s += (f'<path d="M{left_x + PANEL_W + 10},{PANEL_Y + PANEL_H / 2} L{cx - 10},{PANEL_Y + PANEL_H / 2}" '
          f'fill="none" stroke="{C["grey"]}" stroke-width="2" marker-end="url(#arrow)"/>\n')
    s += (f'<path d="M{cx + 290},{PANEL_Y + PANEL_H / 2} L{right_x - 10},{PANEL_Y + PANEL_H / 2}" '
          f'fill="none" stroke="{C["grey"]}" stroke-width="2" marker-end="url(#arrow)"/>\n')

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
