# -*- coding: utf-8 -*-
"""模板 52：测试金字塔（分层测试策略 + 每层成本）。

回答"测试该写多少、写在哪一层"：越往下越快越便宜、越往上越慢越贵。
右侧标用例占比与单次耗时，底部点出最常见的反模式（冰淇淋甜筒）。

改哪里：
* LAYERS：自下而上每层 (层名, 内容, 用例占比%, 单次耗时, 颜色)
  宽度按 tip_ratio 递减，改数字即可（改 LAYERS 的数量也可以，最多 5 层）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1400, 760

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = '测试金字塔示例'
SUBTITLE = '越往下越快越便宜、覆盖越广；越往上越慢越贵、只留主干场景'
NOTE = '说明：占比与耗时为示例值；判据是"倒金字塔"预警——上层占比一旦超过下层，先补单元测试再谈覆盖率。'

# (层名, 内容, 用例占比 %, 单次耗时, 颜色) —— 自下而上
LAYERS = [
    ('单元测试', '函数 / 类级别，外部依赖全 mock', 68, '< 10 ms', C['blue']),
    ('集成测试', 'API + 数据库 / 消息队列真实链路', 24, '~ 300 ms', C['green']),
    ('端到端测试', '浏览器 + 全栈，只覆盖主干场景', 8, '~ 45 s', C['orange']),
]

TIP_RATIO = 0.34          # 顶层宽度 / 底层宽度
BASE_W = 620
ROW_H = 96
GAP = 8
CX = 430                  # 金字塔中心线（右侧留给指标列与提示卡）
BASE_Y = 640              # 底层底边

METRIC_X = 780            # 右侧"用例占比 / 耗时"列起点


def layer_width(i: int, n: int) -> float:
    """自下而上第 i 层（i=0 为底层）的宽度：线性收到 TIP_RATIO。"""
    if n == 1:
        return BASE_W
    return BASE_W * (1 - (1 - TIP_RATIO) * i / (n - 1))


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    n = len(LAYERS)
    for i, (name, what, ratio, cost, color) in enumerate(LAYERS):
        w = layer_width(i, n)
        top_w = layer_width(i + 1, n) if i + 1 < n else w * 0.6
        y_top = BASE_Y - (i + 1) * ROW_H - i * GAP
        y_bot = y_top + ROW_H
        # 梯形：上窄下宽
        pts = (f'{CX - top_w / 2:.0f},{y_top} {CX + top_w / 2:.0f},{y_top} '
               f'{CX + w / 2:.0f},{y_bot} {CX - w / 2:.0f},{y_bot}')
        s += (f'<polygon points="{pts}" fill="{color}" fill-opacity="0.12" '
              f'stroke="{color}" stroke-width="1.8"/>\n')
        s += text(CX, y_top + 38, name, 16, color, 'bold')
        s += text(CX, y_top + 62, what, 11.5, C['grey'])
        # 右侧指标
        s += text(METRIC_X, y_top + 40, f'{ratio}%', 15, C['dark'], 'bold', 'start')
        s += text(METRIC_X + 62, y_top + 40, '用例占比', 11, C['grey'], 'normal', 'start')
        s += text(METRIC_X, y_top + 64, cost, 12.5, color, 'bold', 'start')

    # 指标列表头
    s += text(METRIC_X - 6, BASE_Y - n * ROW_H - (n - 1) * GAP - 26, '该层规模与成本', 12, C['grey'], 'bold', 'start')

    # 方向说明（左）：上慢下快的箭头
    top_y = BASE_Y - n * ROW_H - (n - 1) * GAP
    s += text(60, top_y - 6, '慢 · 贵 · 脆', 12, C['grey'], 'bold', 'start')
    s += text(60, BASE_Y + 26, '快 · 便宜 · 稳', 12, C['grey'], 'bold', 'start')
    s += (f'<line x1="78" y1="{top_y + 18}" x2="78" y2="{BASE_Y - 20}" '
          f'stroke="{C["line"]}" stroke-width="1.4" marker-end="url(#arrow)"/>\n')

    # 反模式提示：放右上空白处，不压指标列
    s += rect(780, 120, 560, 132, C['red_soft'], C['red'], rx=10, sw=1.4)
    s += text(804, 150, '反模式：冰淇淋甜筒', 13.5, C['red'], 'bold', 'start')
    s += text(804, 176, '手工 / 端到端用例越堆越多，单元测试没几行，', 11.5, C['grey'], 'normal', 'start')
    s += text(804, 198, '跑一次二十分钟、谁都不敢改代码。', 11.5, C['grey'], 'normal', 'start')
    s += text(804, 228, '判据：单元测试占比 < 50% 就该先补下盘。', 11.5, C['red'], 'normal', 'start')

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
