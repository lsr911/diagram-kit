# -*- coding: utf-8 -*-
"""模板 27：决策树 / 排查路径图（判定 → 分支 → 处置）。

改哪里：ROOT = (标题, 说明)；B潮汐CHES = [(判定问题, [(答案, 结论, 颜色), ...]), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()
CARD = C['card']

W, H = 1500, 800

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '决策树 / 排查路径图示例'
SUBTITLE = '每一步都是可判定的问题，分支末端直接给处置动作，适合值班手册'
NOTE = '说明：判定问题必须能用“是/否”或三档回答；叶子节点写动作，不写“进一步分析”。'
ROOT = ('问答结果异常', '值班第一步：先定位是“答不出”还是“答不对”')
B潮汐CHES = [
    ('是否返回固定话术？', [
        ('是 → 链路未命中', '查检索命中率与知识覆盖', C['orange']),
        ('否 → 进入判定 2', '继续往下看', C['grey']),
    ]),
    ('低分是 0 分还是 1 分？', [
        ('0 分 → 完全答错', '归因：识别 / 语料 / 兜底', '#C00000'),
        ('1 分 → 答案不完整', '归因：切分 / 召回条数', C['blue']),
    ]),
    ('是否集中在某个产品线？', [
        ('是 → 该线语料或配置', '核对机器人绑定与版本', C['green']),
        ('否 → 全局链路问题', '查模型版本与超时设置', C['grey']),
    ]),
]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    root_w, root_h = 420, 86
    rx, ry = (W - root_w) / 2, 140
    s += (f'<rect x="{rx}" y="{ry}" width="{root_w}" height="{root_h}" rx="12" fill="{C["light"]}" '
          f'stroke="{C["dark"]}" stroke-width="2.2"/>\n')
    s += text(W / 2, ry + 36, ROOT[0], 17, C['dark'], 'bold')
    s += text(W / 2, ry + 62, ROOT[1], 11.5, C['grey'])

    n = len(B潮汐CHES)
    col_w = (W - 160) / n
    q_y = 320
    ans_y = 500

    s += (f'<line x1="{W / 2}" y1="{ry + root_h}" x2="{W / 2}" y2="{q_y - 34}" '
          f'stroke="{C["gray"] if "gray" in C else C["grey"]}" stroke-width="1.8"/>\n')
    s += (f'<line x1="{80 + col_w / 2}" y1="{q_y - 34}" x2="{80 + col_w * (n - 0.5)}" y2="{q_y - 34}" '
          f'stroke="{C["grey"]}" stroke-width="1.8"/>\n')

    for i, (question, answers) in enumerate(B潮汐CHES):
        cx = 80 + col_w * i + col_w / 2
        qw, qh = 300, 76
        s += (f'<line x1="{cx}" y1="{q_y - 34}" x2="{cx}" y2="{q_y}" stroke="{C["grey"]}" stroke-width="1.8"/>\n')
        s += (f'<rect x="{cx - qw / 2}" y="{q_y}" width="{qw}" height="{qh}" rx="10" fill="{CARD}" '
              f'stroke="{C["blue"]}" stroke-width="1.8"/>\n')
        s += text(cx, q_y + 32, f'判定 {i + 1}', 11, C['grey'], 'bold')
        s += text(cx, q_y + 56, question, 13.5, C['dark'], 'bold')

        for j, (answer, action, color) in enumerate(answers):
            ay = ans_y + j * 130
            s += (f'<line x1="{cx}" y1="{q_y + qh}" x2="{cx}" y2="{ay}" stroke="{color}" '
                  f'stroke-width="1.6" stroke-dasharray="5 4"/>\n')
            aw, ah = 320, 92
            s += (f'<rect x="{cx - aw / 2}" y="{ay}" width="{aw}" height="{ah}" rx="10" fill="{CARD}" '
                  f'stroke="{color}" stroke-width="1.8"/>\n')
            s += text(cx, ay + 32, answer, 13, color, 'bold')
            s += text(cx, ay + 58, action, 11.5, C['grey'])
            s += text(cx, ay + 78, '→ 按此分支处置', 10.5, C['grey'])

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
