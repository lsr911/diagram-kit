# -*- coding: utf-8 -*-
"""模板 60：API 契约示例卡（请求 / 响应 / 错误码 / 变更记录）。

接口文档最常缺的三件事：**鉴权与限流写没写、错误码有没有全、这个字段能不能改**。
这张图把一次调用的契约压在一页里，评审时逐块打勾即可。

改哪里：
* API：方法 / 路径 / 说明 / 鉴权 / 限流
* REQUEST / RESPONSE：请求与响应体（原样贴 JSON，最多 12 行）
* ERRORS：错误码表 [(码, 含义, 客户端该怎么做), ...]
* CHANGES：变更记录 [(版本, 说明, 兼容性标记), ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

from diagram_lib import C, footnote, frame, rect, svg_close, svg_open, text  # noqa: E402

# 顶层先应用 --theme，保证模块级颜色常量跟随主题
from diagram_lib import theme_from_argv as _theme_from_argv  # noqa: E402
_ACTIVE_THEME, _ = _theme_from_argv()

W = 1560

# ---- 固定文案：要出别的语言版本，只改这三行（不影响布局）----
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'API 契约示例'
SUBTITLE = '一页写清：怎么调、返回什么、错了怎么办、哪些字段不能随便改'
NOTE = '说明：错误码里"客户端该怎么做"比错误码本身更重要；破坏性变更必须提前一个版本写在这张图上。'

CODE_HEAD, CODE_LINE = 40, 24
ERR_ROW, ERR_GAP = 64, 10
CHG_ROW = 34

API = {
    'method': 'POST',
    'path': '/v1/qa/ask',
    'desc': '发起一次问答，返回答案与引用片段',
    'auth': 'Bearer token（scope: qa:write）',
    'limit': '60 次 / 分钟 / 租户，超限 429',
}

REQUEST = [
    '{',
    '  "tenant_id": "t-1024",',
    '  "query": "如何申请退款",',
    '  "top_k": 5,',
    '  "trace": true',
    '}',
]

RESPONSE = [
    '{',
    '  "answer": "在订单页点退款即可…",',
    '  "citations": [{"doc": "faq-12", "score": 0.87}],',
    '  "latency_ms": 1240,',
    '  "trace_id": "9f2c…"',
    '}',
]

# (错误码, 含义, 客户端该怎么做, 是否本次新增)
ERRORS = [
    ('400', '参数缺失或类型错误', '修参数，别重试', False),
    ('401', 'token 过期', '刷新 token 后重试一次', False),
    ('429', '触发限流', '指数退避，带上 Retry-After', False),
    ('503', '模型侧不可用', '退避重试，或降级到兜底答复', True),
]

# (版本, 说明, 兼容?)
CHANGES = [
    ('v1.3', '新增 citations[].doc 字段', True),
    ('v1.2', '新增 trace 参数（默认 false）', True),
    ('v2.0', '将移除 top_k，改由服务端决定', False),
]

X0, Y0 = 70, 185
LEFT_W = 700
RIGHT_W = W - 2 * X0 - LEFT_W - 24


def block_h(lines) -> int:
    return CODE_HEAD + len(lines) * CODE_LINE + 16


# 画布高度按两侧内容取高者推导：多写两个错误码不会把表顶到画布外
_LEFT_BOTTOM = Y0 + 146 + block_h(REQUEST) + 22 + block_h(RESPONSE)
_RIGHT_BOTTOM = (Y0 + 88 + len(ERRORS) * (ERR_ROW + ERR_GAP) + 18 + 22
                 + len(CHANGES) * CHG_ROW)
H = max(_LEFT_BOTTOM, _RIGHT_BOTTOM) + 110


def code_block(x, y, w, lines, title, accent):
    """一块代码示例：标题条 + 等宽正文 + 行号。"""
    head, line_h = CODE_HEAD, CODE_LINE
    h = block_h(lines)
    out = rect(x, y, w, h, C['lighter'], C['line'], rx=8, sw=1.2)
    out += text(x + 18, y + 26, title, 12.5, accent, 'bold', 'start')
    for i, line in enumerate(lines):
        out += text(x + 18, y + head + 16 + i * line_h, line, 11.5, C['dark'], 'normal', 'start')
    return out, h


def build() -> str:
    s = svg_open(W, H)
    s += frame(W, TITLE,
               SUBTITLE)

    # 标题行：方法 + 路径 + 说明
    s += rect(X0, Y0 - 26, 116, 34, C['blue'], C['blue'], rx=6, sw=0)
    s += text(X0 + 58, Y0 - 3, API['method'], 14, C['white'], 'bold')
    s += text(X0 + 132, Y0 - 3, API['path'], 20, C['dark'], 'bold', 'start')
    s += text(X0, Y0 + 44, API['desc'], 13, C['grey'], 'normal', 'start')

    # 鉴权 / 限流
    s += rect(X0, Y0 + 62, LEFT_W, 56, C['orange_soft'], C['orange'], rx=8, sw=1.2)
    s += text(X0 + 18, Y0 + 86, '鉴权', 11.5, C['orange'], 'bold', 'start')
    s += text(X0 + 66, Y0 + 86, API['auth'], 11.5, C['dark'], 'normal', 'start')
    s += text(X0 + 18, Y0 + 106, '限流', 11.5, C['orange'], 'bold', 'start')
    s += text(X0 + 66, Y0 + 106, API['limit'], 11.5, C['dark'], 'normal', 'start')

    # 左列：请求 / 响应
    by = Y0 + 146
    req, h1 = code_block(X0, by, LEFT_W, REQUEST, '请求体', C['green'])
    s += req
    resp, h2 = code_block(X0, by + h1 + 22, LEFT_W, RESPONSE, '响应体（成功 200）', C['blue'])
    s += resp

    # 右列：错误码表
    rx = X0 + LEFT_W + 24
    s += text(rx, Y0 + 68, '错误码（缺一个就是线上一次瞎猜）', 13, C['dark'], 'bold', 'start')
    ey = Y0 + 88
    for code, meaning, action, new in ERRORS:
        row_h = ERR_ROW
        s += rect(rx, ey, RIGHT_W, row_h, C['card'], C['line'], rx=8, sw=1.2)
        s += rect(rx + 14, ey + 17, 54, 30, C['red_soft'] if new else C['lighter'],
                  C['red'] if new else C['line'], rx=6, sw=1.2)
        s += text(rx + 41, ey + 37, code, 12.5, C['red'] if new else C['grey'], 'bold')
        s += text(rx + 82, ey + 28, meaning, 12, C['dark'], 'normal', 'start')
        s += text(rx + 82, ey + 48, '→ ' + action, 11, C['grey'], 'normal', 'start')
        if new:
            s += text(rx + RIGHT_W - 14, ey + 28, '本次新增', 10.5, C['red'], 'bold', 'end')
        ey += row_h + ERR_GAP

    # 变更记录
    cy = ey + 18
    s += text(rx, cy, '变更记录（兼容性要写死，别让调用方猜）', 13, C['dark'], 'bold', 'start')
    cy += 22
    for version, note, compatible in CHANGES:
        color = C['green'] if compatible else C['red']
        s += text(rx, cy, version, 12, C['dark'], 'bold', 'start')
        s += text(rx + 62, cy, note, 11.5, C['grey'], 'normal', 'start')
        s += rect(rx + RIGHT_W - 96, cy - 14, 96, 24, C['green_soft'] if compatible else C['red_soft'],
                  color, rx=12, sw=1.2)
        s += text(rx + RIGHT_W - 48, cy + 2, '兼容' if compatible else '破坏性', 10.5, color, 'bold')
        cy += CHG_ROW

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
