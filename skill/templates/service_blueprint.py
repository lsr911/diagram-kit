# -*- coding: utf-8 -*-
"""模板 39：服务蓝图（用户行为 / 前台 / 后台 / 支撑 + 可见线）。

改哪里：STAGES；ROWS = [(行名, [每阶段文字], 'text'|'line')]；VISIBLE_AFTER = 第几行之后画可见线
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, frame, footnote, svg_close, svg_open, text, theme_from_argv  # noqa: E402

theme_from_argv()

W, H = 1520, 840

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '服务蓝图示例'
SUBTITLE = '上半部分是用户看得到的，线以下是用户看不到的后台；用来说明“体验由哪些后台支撑”'
NOTE = '说明：阶段 ≤ 6、行 ≤ 5；后台行只写“谁在做”，具体实现留在架构图里。'
STAGES = ['提问', '识别', '检索', '生成', '反馈']
ROWS = [
    ('用户可见', ['输入问题', '确认产品', '等待', '阅读答案', '点赞 / 点踩'], 'text'),
    ('前台交互', ['对话框', '候选提示', '进度条', '答案卡片', '评价组件'], 'text'),
    ('后台处理', ['意图解析', '产品路由', '召回 + 重排', '答案合成', '样本回写'], 'text'),
    ('支撑系统', ['会话库', '配置中心', '向量库', '模型网关', '标注平台'], 'text'),
]
VISIBLE_LINE_AFTER = 1     # 前 2 行用户可见

LEFT, TOP = 200, 210
COL_W = 252
ROW_H = 128


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE, SUBTITLE)

    for i, stage in enumerate(STAGES):
        x = LEFT + i * COL_W
        s += (f'<rect x="{x}" y="{TOP - 58}" width="{COL_W - 14}" height="44" rx="8" '
              f'fill="{C["light"]}" stroke="{C["blue"]}" stroke-width="1.2"/>\n')
        s += text(x + (COL_W - 14) / 2, TOP - 29, stage, 14, C['dark'], 'bold')
        s += (f'<line x1="{x - 7}" y1="{TOP - 58}" x2="{x - 7}" y2="{TOP + len(ROWS) * ROW_H}" '
              f'stroke="{C["line"]}"/>\n')

    for r, (row_name, values, _) in enumerate(ROWS):
        y = TOP + r * ROW_H
        s += (f'<rect x="{LEFT - 190}" y="{y + 6}" width="170" height="40" rx="6" '
              f'fill="{C["row_alt"] if r < VISIBLE_LINE_AFTER else C["card"]}" stroke="{C["line"]}"/>\n')
        s += text(LEFT - 105, y + 32, row_name, 13, C['dark'], 'bold')
        for i, v in enumerate(values):
            cx = LEFT + i * COL_W + (COL_W - 14) / 2
            s += text(cx, y + ROW_H / 2 + 4, v, 12, C['dark'] if r == 0 else C['grey'])

    # 可见线
    vy = TOP + VISIBLE_LINE_AFTER * ROW_H
    s += (f'<line x1="{LEFT - 200}" y1="{vy}" x2="{LEFT + len(STAGES) * COL_W - 20}" y2="{vy}" '
          f'stroke="{C["orange"]}" stroke-width="2" stroke-dasharray="10 6"/>\n')
    s += (f'<rect x="{LEFT - 196}" y="{vy - 46}" width="132" height="30" rx="15" '
          f'fill="{C["orange"]}" opacity="0.14"/>\n')
    s += text(LEFT - 130, vy - 26, '可见线', 11.5, C['orange'], 'bold')
    s += text(LEFT + 220, vy - 12, '线以上：用户能感知　　线以下：用户看不见但决定体验', 11.5, C['grey'], 'normal', 'start')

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
