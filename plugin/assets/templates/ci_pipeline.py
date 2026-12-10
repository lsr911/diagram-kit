# -*- coding: utf-8 -*-
"""模板 44：CI/CD 流水线阶段图（阶段 + 门禁 + 失败占比）。

改哪里：
* STAGES 里每行一个阶段：(阶段名, 执行内容, 耗时, 门禁条件, 失败占比%)
  失败占比用最近 30 天的真实数据；颜色随阈值自动分级（<8% 绿 / <20% 橙 / 更高红）
* 画布宽高、卡片尺寸在 LAYOUT 区
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, arrow, footnote, frame, hbox, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证下面的模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1600, 520

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'CI/CD 流水线阶段图示例'
SUBTITLE = '一次提交 → 上线要走哪些阶段、卡在哪道门禁；下方的条是最近 30 天的失败占比'

# 阶段名, 执行内容, 耗时(P50), 门禁, 最近 30 天失败占比(%)
STAGES = [
    ('Checkout', '拉代码 + 依赖缓存', '20s', '—', 2),
    ('Build', '编译 + 单测', '3m20s', '覆盖率 ≥ 70%', 12),
    ('Scan', 'SAST + 依赖漏洞', '1m10s', '无 Critical', 31),
    ('Deploy STG', '灰度 10%', '2m00s', '冒烟通过', 6),
    ('Deploy PRD', '分批 10% → 100%', '8m00s', '错误率 < 0.5%', 4),
]

CARD_W, CARD_H, GAP = 260, 150, 40
X0, Y0 = 50, 190
BAR_W, BAR_H = 200, 10

TOTAL_RUNS = 2140


def fail_color(pct: int) -> str:
    if pct < 8:
        return C['green']
    return C['orange'] if pct < 20 else C['red']


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    step = CARD_W + GAP
    for i, (name, what, cost, gate, fail) in enumerate(STAGES):
        x = X0 + i * step
        color = fail_color(fail)
        # 卡片统一用主色（单一强调色），语义色只出现在失败条上
        s += hbox(x, Y0, CARD_W, CARD_H, name, [what, f'耗时 {cost}'], C['blue'])
        # 门禁
        s += text(x + CARD_W / 2, Y0 + CARD_H + 26, f'门禁：{gate}', 12, C['grey'])
        # 失败占比条
        track_x = x + (CARD_W - BAR_W) / 2
        bar_y = Y0 + CARD_H + 44
        s += rect(track_x, bar_y, BAR_W, BAR_H, C['line'], C['line'], rx=5, sw=0)
        filled = max(BAR_W * fail / 100.0, 3 if fail else 0)
        if fail:
            s += rect(track_x, bar_y, filled, BAR_H, color, color, rx=5, sw=0)
        s += text(x + CARD_W / 2, bar_y + BAR_H + 18, f'失败 {fail}%', 11.5, color, 'bold')

        if i < len(STAGES) - 1:
            y_mid = Y0 + CARD_H / 2
            s += arrow(x + CARD_W + 6, y_mid, x + CARD_W + GAP - 8, y_mid, C['blue'], width=1.6)

    # 左侧起点说明 + 右侧终点
    s += text(X0 + CARD_W / 2, Y0 - 30, '提交 / 合并', 13, C['grey'], 'bold')
    last_x = X0 + (len(STAGES) - 1) * step + CARD_W / 2
    s += text(last_x, Y0 - 30, '全量放量', 13, C['grey'], 'bold')

    s += footnote(f'说明：近 30 天 {TOTAL_RUNS:,} 次运行；耗时取 P50，失败占比 = 该阶段失败次数 / 总运行次数；'
                  f'≥ 8% 标橙、≥ 20% 标红。', W, H)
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
