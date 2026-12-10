# -*- coding: utf-8 -*-
"""模板 6：链路时序（步骤条 + 耗时 + 问题标注）。

适合：接口调用链、兜底链路、慢查询定位——每一步写清"谁在等、等多久"。
改哪里：STEPS = [(时间点, 角色, 标题, 说明, 颜色), ...]；右侧 CALLOUTS = [(标题, [行1,行2]), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, callout, frame, footnote, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme：下面的模块级颜色常量（如 CARDS/STEPS 里的 C[...]）才会跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1720, 820

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '链路时序示例'
SUBTITLE = '左侧时间轴 + 步骤卡，右侧放问题与影响面说明'
NOTE = '说明：时间以“第一步发起”为 0 点；一句话只讲一个因果，细节进正文。'
STEPS = [
    ('0s', '客户端 → 服务', '① 发起请求', '建立会话、发送问题', C['blue']),
    ('+25s', '服务 → 外部', '② 外部检索返回', '命中知识后返回正文', C['blue']),
    ('+25s', '服务', '③ 结果判定', '判断是否可作为最终答案', C['orange']),
    ('+25s→+145s', '服务 → 兜底', '④ 兜底等待', '阻塞等待 120s，期间用户无输出', C['red']),
    ('+145s', '外部 → 服务', '⑤ 兜底超时', '读超时返回空，写入终止态', C['red']),
    ('≈84s（均值）', '服务 → 用户', '⑥ 输出最终答案', '与 ② 的内容相同，但用户多等了约 100s', C['red']),
]
CALLOUTS = [
    ('问题 1：已能回答仍继续等待', ['上游 25s 已给出可用答案，', '服务端仍串行等待兜底超时。'], '#FDECEC', C['red']),
    ('问题 2：判定串过短', ['匹配串仅 7 个字符，任意位置', '命中即判失败，且不可回退。'], '#FDECEC', C['red']),
    ('影响面', ['低分用例中该链路占 38.2%，', '用户侧体感是长时间无输出。'], '#FDF3E7', C['orange']),
]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    y = 160
    for i, (t, actor, title, desc, color) in enumerate(STEPS):
        s += text(96, y + 22, t, 13, C['grey'], 'bold', 'end')
        s += f'<circle cx="130" cy="{y + 16}" r="7" fill="{color}"/>\n'
        if i < len(STEPS) - 1:
            s += f'<line x1="130" y1="{y + 24}" x2="130" y2="{y + 74}" stroke="{C["line"]}" stroke-width="2"/>\n'
        s += rect(160, y, 900, 62, C['lighter'], color, 8, 1.4)
        s += text(180, y + 26, title, 15.5, C['dark'], 'bold', 'start')
        s += text(180, y + 48, desc, 12.5, C['grey'], 'normal', 'start')
        s += rect(1070, y + 12, 180, 34, color, color, 17, 0)
        s += text(1160, y + 35, actor, 12.5, C['white'], 'bold')
        y += 86

    cy = 160
    for title, lines, fill, stroke in CALLOUTS:
        s += callout(1290, cy, 380, 150, title, lines, fill, stroke, 14.5, 12)
        cy += 170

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
