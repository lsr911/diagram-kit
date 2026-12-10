# -*- coding: utf-8 -*-
"""模板 22：数据流图 DFD（外部实体 → 处理过程 → 数据存储）。

改哪里：ENTITIES / PROCESSES / STORES 三组节点，以及 IN_FLOWS / OUT_FLOWS / PROC_STORE 三组连线。
连线一律走正交折线，避免斜线穿框压字。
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
TITLE = '数据流图（DFD）示例'
SUBTITLE = '外部实体 → 处理过程 → 数据存储，箭头标数据流向；适合讲数据链路与治理'
NOTE = '说明：处理过程用编号（P1/P2）便于正文引用；数据存储只画与本流程相关的，不要照搬库表。'
ENTITIES = [('客户 / 坐席', '提问与反馈', 'E1'), ('运营人员', '语料与标注', 'E2')]
PROCESSES = [('P1', '问答编排', '识别 → 检索 → 生成'), ('P2', '效果评测', '跑批 → 打分 → 归因'),
             ('P3', '知识更新', '补语料 / 改配置')]
STORES = [('会话库', '问题 / 答案 / 点踩'), ('知识库', '正文 / 切分 / 向量'),
          ('评测集', '标准集 / 扩大集')]

IN_FLOWS = [(0, 0, '提问'), (1, 2, '提交语料')]
OUT_FLOWS = [(0, 0, '答案')]
PROC_STORE = [(0, 0, '写会话'), (1, 2, '写归因'), (2, 1, '读知识')]

COL_E, COL_P, COL_S = 150, 640, 1180
EW, EH = 220, 78
PW, PH = 260, 96
SW, SH = 230, 70


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    for x, label, w in ((COL_E, '外部实体', EW), (COL_P, '处理过程', PW), (COL_S, '数据存储', SW)):
        s += text(x + w / 2, 130, label, 13, C['grey'], 'bold')

    ep, pp, sp = {}, {}, {}
    for i, (name, sub, code) in enumerate(ENTITIES):
        y = 210 + i * 300
        ep[i] = (COL_E, y)
        s += (f'<rect x="{COL_E}" y="{y}" width="{EW}" height="{EH}" rx="10" fill="{CARD}" '
              f'stroke="{C["blue"]}" stroke-width="2"/>\n')
        s += text(COL_E + 18, y + 28, code, 11, C['grey'], 'bold', 'start')
        s += text(COL_E + EW / 2, y + 38, name, 14.5, C['dark'], 'bold')
        s += text(COL_E + EW / 2, y + 62, sub, 11.5, C['grey'])

    for i, (code, name, sub) in enumerate(PROCESSES):
        y = 200 + i * 230
        pp[i] = (COL_P, y)
        s += (f'<rect x="{COL_P}" y="{y}" width="{PW}" height="{PH}" rx="12" fill="{C["light"]}" '
              f'stroke="{C["green"]}" stroke-width="2"/>\n')
        s += text(COL_P + 18, y + 28, code, 11, C['grey'], 'bold', 'start')
        s += text(COL_P + PW / 2, y + 44, name, 15, C['dark'], 'bold')
        s += text(COL_P + PW / 2, y + 70, sub, 11.5, C['grey'])

    for i, (name, sub) in enumerate(STORES):
        y = 200 + i * 230
        sp[i] = (COL_S, y)
        s += (f'<rect x="{COL_S}" y="{y}" width="{SW}" height="{SH}" rx="4" fill="{C["orange_soft"]}" '
              f'stroke="{C["orange"]}" stroke-width="1.8"/>\n')
        s += (f'<line x1="{COL_S + 16}" y1="{y}" x2="{COL_S + 16}" y2="{y + SH}" '
              f'stroke="{C["orange"]}" stroke-width="1.4"/>\n')
        s += text(COL_S + SW / 2 + 10, y + 30, name, 14, C['dark'], 'bold')
        s += text(COL_S + SW / 2 + 10, y + 52, sub, 11.5, C['grey'])

    # 实体 → 过程：先横后竖再横（进入过程左侧中点）
    for ei, pi, label in IN_FLOWS:
        ex, ey = ep[ei]
        px, py = pp[pi]
        y0 = ey + EH / 2
        y1 = py + PH / 2
        corridor = 500
        if abs(y0 - y1) < 6:
            s += (f'<line x1="{ex + EW}" y1="{y0}" x2="{px - 4}" y2="{y0}" stroke="{C["blue"]}" '
                  f'stroke-width="1.8" marker-end="url(#arrow)"/>\n')
            s += text((ex + EW + px) / 2, y0 - 8, label, 11.5, C['grey'])
        else:
            s += (f'<path d="M{ex + EW},{y0} L{corridor},{y0} L{corridor},{y1} L{px - 4},{y1}" '
                  f'fill="none" stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arrow)"/>\n')
            s += text(corridor + 10, (y0 + y1) / 2, label, 11.5, C['grey'], 'normal', 'start')

    # 过程 → 实体：下方一条平行回线
    for ei, pi, label in OUT_FLOWS:
        ex, ey = ep[ei]
        px, py = pp[pi]
        y0 = py + PH / 2
        y1 = ey + EH / 2
        s += (f'<path d="M{px},{y0 + 24} L{px - 60},{y0 + 24} L{px - 60},{y1 + 18} L{ex + EW + 4},{y1 + 18}" '
              f'fill="none" stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arrow)"/>\n')
        s += text((ex + EW + px - 60) / 2, y1 + 12, label, 11.5, C['grey'])

    # 过程 → 数据存储：每条一个独立走廊
    for k, (pi, si, label) in enumerate(PROC_STORE):
        px, py = pp[pi]
        sx, sy = sp[si]
        y1 = py + PH / 2
        y2 = sy + SH / 2
        corridor = 950 + k * 52
        s += (f'<path d="M{px + PW},{y1} L{corridor},{y1} L{corridor},{y2} L{sx - 4},{y2}" '
              f'fill="none" stroke="{C["orange"]}" stroke-width="1.8" marker-end="url(#arrowO)"/>\n')
        s += text(corridor + 8, (y1 + y2) / 2 + 4, label, 11, C['grey'], 'normal', 'start')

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
