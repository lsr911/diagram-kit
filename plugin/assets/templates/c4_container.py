# -*- coding: utf-8 -*-
"""模板 45：C4 Container 图（系统内部的可部署单元 + 外部依赖）。

c4_context.py 画的是"系统与外部世界"的边界；这张图画系统**内部**：
哪些可部署单元（Web / API / Worker / 存储 / 队列）、谁调谁、用什么协议。

改哪里：
* CONTAINERS：系统内部单元 名称 -> (标题, 技术栈, x, y, 宽, 高)
* EXTERNALS：边界外的角色 / 第三方服务，结构同上
* LINKS：(起点, 起点边, 起点偏移, 终点, 终点边, 终点偏移, [折点...], 标签, (标签 x, y))
  边取 top/bottom/left/right；偏移沿该边平移（同一侧出多条线时错开）；折点必须正交
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import (C, box, edge_label, footnote, frame, rect,  # noqa: E402
                         svg_close, svg_open, text)

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W, H = 1500, 700

# ---- 固定文案：要出别的语言版本，只改这几行（不影响布局）----
# ---- chrome text: edit these lines to re-label the figure ----
TITLE = 'C4 Container 图示例 · {system}'
SUBTITLE = '系统边界内是本次可部署的单元，边界外是角色与第三方服务；箭头标注调用协议'
NOTE = '说明：容器 = 可独立部署/运行的最小单元，不是 Docker 容器；协议写在箭头上，第三方依赖画在边界外。'

SYSTEM = '问答服务'

# 系统内部单元：名称 -> (标题, 技术栈, x, y, 宽, 高)
CONTAINERS = {
    'web': ('Web 控制台', 'React', 400, 190, 240, 84),
    'api': ('问答 API', 'Python / FastAPI', 760, 190, 240, 84),
    'worker': ('检索 Worker', 'Python · 异步任务', 400, 330, 240, 84),
    'vector': ('向量库', 'Milvus', 760, 330, 240, 84),
    'queue': ('任务队列', 'Kafka', 400, 470, 240, 84),
}

# 边界外：角色与第三方服务
EXTERNALS = {
    'user': ('运营人员', '配置与看板', 70, 190, 200, 84),
    'sso': ('统一登录', 'OAuth2', 1210, 190, 210, 84),
    'llm': ('模型供应商', 'HTTPS · 按 token 计费', 1210, 330, 210, 84),
}

# (起点, 起点边, 偏移, 终点, 终点边, 偏移, [折点], 标签, 标签位置)
LINKS = [
    ('user', 'right', 0, 'web', 'left', 0, [], 'HTTPS', (335, 216)),
    ('web', 'right', 0, 'api', 'left', 0, [], 'REST / JSON', (700, 216)),
    ('api', 'bottom', -30, 'worker', 'top', -40, [(850, 300), (480, 300)], '下发任务', (650, 292)),
    ('worker', 'right', 0, 'vector', 'left', 0, [], 'gRPC · 向量检索', (700, 356)),
    ('worker', 'bottom', 0, 'queue', 'top', 0, [], '生产任务', (556, 444)),
    ('api', 'right', 0, 'sso', 'left', 0, [], 'OAuth2', (1105, 216)),
    ('api', 'bottom', 30, 'llm', 'left', 0, [(910, 300), (1150, 300), (1150, 372)],
     '调用模型', (1030, 286)),
]


def port(name: str, side: str, offset: float = 0) -> tuple[float, float]:
    table = {**CONTAINERS, **EXTERNALS}
    _title, _sub, x, y, w, h = table[name]
    return {
        'top': (x + w / 2 + offset, y),
        'bottom': (x + w / 2 + offset, y + h),
        'left': (x, y + h / 2 + offset),
        'right': (x + w, y + h / 2 + offset),
    }[side]


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE.format(system=SYSTEM),
               SUBTITLE)

    # 系统边界
    s += rect(360, 150, 780, 470, C['lighter'], C['blue'], rx=14, sw=1.6, dash='8 6')
    s += text(380, 180, f'{SYSTEM}（System）', 14.5, C['blue'], 'bold', 'start')

    # 连线先画，卡片后画，线头被卡片压住更干净
    for a, side_a, off_a, b, side_b, off_b, via, label, lpos in LINKS:
        pts = [port(a, side_a, off_a), *via, port(b, side_b, off_b)]
        d = ' '.join(('M' if i == 0 else 'L') + f'{x:.0f},{y:.0f}' for i, (x, y) in enumerate(pts))
        s += (f'<path d="{d}" fill="none" stroke="{C["blue"]}" stroke-width="1.8" '
              f'marker-end="url(#arrow)"/>\n')
        if label and lpos:
            s += edge_label(lpos[0], lpos[1], label, 11.5, C['grey'])

    for name, sub, x, y, w, h in CONTAINERS.values():
        s += box(x, y, w, h, name, sub, C['card'], C['blue'], size=15.5, sub_size=11.5)

    for name, sub, x, y, w, h in EXTERNALS.values():
        s += box(x, y, w, h, name, sub, C['orange_soft'], C['orange'], size=14.5, sub_size=11)

    # 图例：内部 / 外部
    s += rect(1180, 100, 14, 14, C['card'], C['blue'], rx=3, sw=1.4)
    s += text(1202, 111, '系统内可部署单元', 11.5, C['grey'], 'normal', 'start')
    s += rect(1180, 122, 14, 14, C['orange_soft'], C['orange'], rx=3, sw=1.4)
    s += text(1202, 133, '外部系统 / 角色', 11.5, C['grey'], 'normal', 'start')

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
