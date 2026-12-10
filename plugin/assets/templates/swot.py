# -*- coding: utf-8 -*-
"""模板 53：SWOT 分析（优势 / 劣势 / 机会 / 威胁 四象限）。

方案立项、竞品分析、年度规划的开场图。行是"内部/外部"，列是"有利/不利"，
四格各放 3 条要点；右下角补一句"从清单到策略"的落法，避免只有气泡没有结论。

改哪里：
* CELLS：四个象限的标题与要点（S / W / O / T 各 2~4 条）
* 底部策略卡的文字在 ACTION 里
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1400, 800

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'SWOT 分析示例'
SUBTITLE = '内看优势劣势、外看机会威胁；四格填完要能落成动作，否则只是四张便签'
NOTE = '说明：每格 2~4 条最易读，超过 4 条会自动加高但仍建议精简；SO/ST/WO/WT 四种组合各对应一类动作。'

# (代号, 名称, 所属行, 颜色, [要点...])
CELLS = [
    ('S', '优势 Strengths', '内部', C['green'], [
        '自研检索链路，效果可调可控',
        '已有 2000 条标准评测集',
        '团队做过三个同类项目',
        '已有灰度放量流程',
    ]),
    ('W', '劣势 Weaknesses', '内部', C['red'], [
        '标注人力只有 1.5 人',
        '跨部门数据申请周期长',
        '缺线上 A/B 平台',
        '评测集未按产品线拆分',
    ]),
    ('O', '机会 Opportunities', '外部', C['blue'], [
        '客户明确要求可追溯引用',
        '同类产品的深搜普遍不准',
        '内部推行知识库已立项',
        '客服团队愿意共用语料',
    ]),
    ('T', '威胁 Threats', '外部', C['orange'], [
        '大模型价格与能力季度性变化',
        '竞品把额度当卖点打价格战',
        '合规要求收紧，留痕成本上升',
        '开源方案迭代快，追赶成本高',
    ]),
]

ACTION = [
    ('SO 增长', '用自研检索 + 评测集，抢"可追溯引用"这块需求', C['green']),
    ('ST 防御', '把可追溯做成壁垒，对冲价格战与合规收紧', C['orange']),
]

X0, Y0 = 120, 190
CELL_W = 400
GAP = 20
HEAD_H = 44
ROW_PAD_TOP = 30      # 标题带下沿 → 第一条要点基线
ROW_STEP = 30         # 要点行距
ROW_PAD_BOTTOM = 22   # 最后一条要点基线 → 单元格下沿

# 单元格高度按"最满的那一格"推导：多写一条就自动加高，不会把字挤到框外
CELL_H = HEAD_H + ROW_PAD_TOP + (max(len(c[4]) for c in CELLS) - 1) * ROW_STEP + ROW_PAD_BOTTOM

ACTION_H = 58
ACTION_GAP = 46       # 四象限 → 动作卡的间距
FOOTNOTE_ROOM = 120   # 动作卡 → 画布底（留给脚注）

H = Y0 + 2 * CELL_H + GAP + ACTION_GAP + ACTION_H + FOOTNOTE_ROOM


def cell_box(idx: int) -> tuple[int, int]:
    col, row = idx % 2, idx // 2
    return X0 + col * (CELL_W + GAP), Y0 + row * (CELL_H + GAP)


def row_scope(row: int) -> str:
    """一行的"内部/外部"取自数据（同一行的两格必须一致），而不是索引位置。"""
    scopes = {CELLS[row * 2][2], CELLS[row * 2 + 1][2]}
    if len(scopes) != 1:
        raise ValueError(f'第 {row + 1} 行的两格 scope 不一致：{sorted(scopes)}')
    return scopes.pop()


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    # 列/行表头
    s += text(X0 + CELL_W / 2, Y0 - 30, '有利（帮我）', 12.5, C['grey'], 'bold')
    s += text(X0 + CELL_W + GAP + CELL_W / 2, Y0 - 30, '不利（挡我）', 12.5, C['grey'], 'bold')
    for row in range(2):
        scope = row_scope(row)
        y = Y0 + row * (CELL_H + GAP) + CELL_H / 2
        s += text(X0 - 24, y - 6, scope, 13, C['grey'], 'bold', 'end')
        s += text(X0 - 24, y + 14, '可控' if scope == '内部' else '不可控', 10.5, C['grey'], 'normal', 'end')

    for idx, (code, name, _scope, color, points) in enumerate(CELLS):
        x, y = cell_box(idx)
        s += rect(x, y, CELL_W, CELL_H, C['card'], color, rx=10, sw=1.8)
        # 标题带：只有上两个角跟随卡片圆角，下沿是直的（否则整条像药丸）
        s += (f'<path d="M{x},{y + HEAD_H} V{y + 10} A10,10 0 0 1 {x + 10},{y} '
              f'H{x + CELL_W - 10} A10,10 0 0 1 {x + CELL_W},{y + 10} V{y + HEAD_H} Z" '
              f'fill="{color}" opacity="0.14"/>\n')
        s += text(x + 76, y + 29, name, 14, color, 'bold', 'start')
        # 代号码
        s += rect(x + 18, y + 12, 44, 26, color, color, rx=6, sw=0)
        s += text(x + 40, y + 30, code, 13.5, C['white'], 'bold')
        # 要点
        ty = y + HEAD_H + 30
        for point in points:
            s += text(x + 22, ty, '·', 13, color, 'bold', 'start')
            s += text(x + 38, ty, point, 12, C['dark'], 'normal', 'start')
            ty += 30

    # 从清单到动作（与上方两列严格对齐）
    ay = Y0 + 2 * CELL_H + GAP + ACTION_GAP
    s += text(X0, ay - 14, '从清单到动作（否则 SWOT 只是四张便签）', 12.5, C['grey'], 'bold', 'start')
    for i, (tag, desc, color) in enumerate(ACTION):
        x = X0 + i * (CELL_W + GAP)
        s += rect(x, ay, CELL_W, ACTION_H, C['lighter'], color, rx=8, sw=1.4)
        s += text(x + 16, ay + 24, tag, 12.5, color, 'bold', 'start')
        s += text(x + 16, ay + 44, desc, 11.5, C['grey'], 'normal', 'start')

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
