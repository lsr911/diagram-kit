# -*- coding: utf-8 -*-
"""diagram_lib —— 结构化配图原语库（手写 SVG）。

设计原则
1. 所有原语返回 SVG 片段字符串，直接 `s += ...` 拼接；
2. 坐标一律用 px，画布左上角为原点；
3. 每个函数都只做一件事，排版由调用方决定（这样才可控）。

典型用法见 templates/ 下的模板。
"""
from __future__ import annotations

import math
import sys

# 字体回退链：Windows(雅黑) -> macOS(苹方) -> Linux(Noto/思源/文泉驿)。
# 缺中文字体会渲染成方块；Linux 上可安装 fonts-noto-cjk。
FONT = ('Microsoft YaHei, PingFang SC, Noto Sans CJK SC, Source Han Sans SC, '
        'WenQuanYi Micro Hei, Segoe UI, sans-serif')

# ---------- 主题（用 use_theme('red') 切换；所有原语读 C，所以切换后自动生效）----------
THEMES = {
    # 默认：科技蓝
    'blue': {
        'blue': '#2E75B6', 'dark': '#1F3864', 'light': '#EAF2FB', 'lighter': '#F8FBFF',
        'green': '#2E8B57', 'orange': '#C55A11', 'red': '#C00000', 'grey': '#6B7280',
        'line': '#E2E8F0', 'white': '#FFFFFF', 'card': '#FFFFFF', 'bg': '#FFFFFF', 'accent2': '#4472C4',
        # 语义浅色底：红/橙/绿/蓝的 8% 填充，用于风险格、告警块、基线柱
        'red_soft': '#FDECEC', 'orange_soft': '#FDF3E7', 'green_soft': '#EAF6EE', 'base_bar': '#BDD7EE',
        # mid_bar：三档序列色里的中间那档（浅→中→深），配合 base_bar / blue 表示时间推进
        'mid_bar': '#7EB6E8',
        # row_alt：表格/泳道的隔行底色。深色主题下 C['lighter'] 与 C['card'] 会撞成同一个值，
        # 隔行斑马就消失了，所以单独给一个与 card 有差别的令牌。
        'row_alt': '#F2F6FC',
        # deep：比主色更深的实心块（桑基左列、强调条），深色主题下改用中蓝，避免变成浅色块
        'deep': '#1F3864',
    },
    # 朱砂红：适合汇报封面、评审材料
    'red': {
        'blue': '#C8102E', 'dark': '#5A0F1C', 'light': '#FBECEE', 'lighter': '#FFF8F8',
        'green': '#2E7D4F', 'orange': '#C55A11', 'red': '#8B0000', 'grey': '#6B7280',
        'line': '#F0DADD', 'white': '#FFFFFF', 'card': '#FFFFFF', 'bg': '#FFFFFF', 'accent2': '#E4506A',
        'red_soft': '#FDECEC', 'orange_soft': '#FDF3E7', 'green_soft': '#EAF6EE', 'base_bar': '#BDD7EE',
        'mid_bar': '#E4506A',
        'row_alt': '#FFF2F3',
        'deep': '#5A0F1C',
    },
    # 深色底：适合投屏、暗色 PPT
    'dark': {
        'blue': '#4C9BE8', 'dark': '#E8EEF7', 'light': '#1B2A40', 'lighter': '#16233A',
        'green': '#3DBE7B', 'orange': '#E8934A', 'red': '#FF6B6B', 'grey': '#9AA7BD',
        'line': '#2B3B55', 'white': '#FFFFFF', 'card': '#16233A', 'bg': '#0F1B2D', 'accent2': '#6FB1F0',
        # 深色主题下同样的语义色要压成低亮度底，否则白底会糊在深背景上；
        # base_bar 要能在深底上看清（≥3:1），所以用中蓝而不是更深的藏青。
        'red_soft': '#2B1720', 'orange_soft': '#2A2018', 'green_soft': '#152A1F', 'base_bar': '#3D6A9E',
        'mid_bar': '#4A93D6',
        'row_alt': '#1A2942',
        'deep': '#2F5A96',
    },
}

C = dict(THEMES['blue'])
_THEME = 'blue'


def use_theme(name: str = 'blue') -> dict:
    """切换配色主题（blue / red / dark）。

    注意：**原地更新** C，保证 `from diagram_lib import C` 的模板也能看到新配色
    （如果重新绑定 C，已 import 的模块仍指向旧 dict，深色主题会出现"深底深字"）。
    """
    global _THEME
    if name not in THEMES:
        raise SystemExit(f'未知主题 {name!r}，可选: {", ".join(THEMES)}')
    _THEME = name
    C.clear()
    C.update(THEMES[name])
    return C


def theme_from_argv(argv=None) -> tuple[str, list]:
    """从命令行解析 --theme <name>，返回 (theme, 剩余参数)。模板里用它支持换肤。"""
    argv = list(sys.argv[1:] if argv is None else argv)
    theme = 'blue'
    rest = []
    i = 0
    while i < len(argv):
        if argv[i] == '--theme' and i + 1 < len(argv):
            theme = argv[i + 1]
            i += 2
            continue
        rest.append(argv[i])
        i += 1
    use_theme(theme)
    return theme, rest


# ---------- 画布与文字 ----------
def svg_open(w: int, h: int, bg: str = None) -> str:
    """开画布：含箭头 marker 定义（arrow / arrowG / arrowO / arrowR）。bg 默认跟随主题。"""
    bg = bg or C['bg']
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">\n<defs>\n'
        + ''.join(
            f'  <marker id="{mid}" markerWidth="10" markerHeight="10" refX="8" refY="3" '
            f'orient="auto" markerUnits="strokeWidth"><path d="M0,0 L0,6 L9,3 z" fill="{col}"/></marker>\n'
            for mid, col in (('arrow', C['blue']), ('arrowG', C['green']),
                             ('arrowO', C['orange']), ('arrowR', C['red']))
        )
        + f'</defs>\n<rect width="{w}" height="{h}" fill="{bg}"/>\n'
    )


def svg_close() -> str:
    return '</svg>\n'


def text(x: float, y: float, s, size: float = 13, color: str = None, weight: str = 'normal',
         anchor: str = 'middle') -> str:
    """画一行文字。anchor: start / middle / end。中文按字号估宽 ≈ size px/字。"""
    color = color or C['dark']
    s = str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
            f'fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>\n')


def frame(w: int, title: str, subtitle: str = '', x: int = 60, y: int = 52,
          title_size: int = 24, sub_size: float = 13.5) -> str:
    """标准页头：大标题 + 副标题（左上对齐）。"""
    out = text(x, y, title, title_size, C['dark'], 'bold', 'start')
    if subtitle:
        out += text(x, y + 34, subtitle, sub_size, C['grey'], 'normal', 'start')
    return out


def footnote(s: str, w: int, h: int, x: int = 60) -> str:
    """标准脚注：画布底部，写明口径/来源/单位。"""
    return text(x, h - 28, s, 12.5, C['grey'], 'normal', 'start')


def wrap(s: str, per_line: int):
    """按字数硬切行（中文安全；英文单词可能被切断，长英文请自己拆）。"""
    return [s[i:i + per_line] for i in range(0, len(s), per_line)] or ['']


# ---------- 形状 ----------
# 老模板里的浅色字面量：按主题映射成令牌，保证深色主题不出白底
_LEGACY_FILL = {
    '#F8FBFF': 'lighter',
    '#F7F8FA': 'lighter',
    '#F5FAFF': 'lighter',
    '#FAFCFF': 'lighter',
    '#F4F8FD': 'lighter',
    '#F3F7FD': 'lighter',
    '#FFFFFF': 'card',
    '#EAf2FB'.upper(): 'light',
    '#FDECEC': 'red_soft',
    '#FDF3E7': 'orange_soft',
    '#EAF6EE': 'green_soft',
    '#E8F5EC': 'green_soft',
    '#FFF9F0': 'orange_soft',
    '#BDD7EE': 'base_bar',
}


def norm_fill(color):
    """把遗留的浅色字面量映射成当前主题的令牌值。"""
    if not isinstance(color, str):
        return color
    key = color.upper()
    token = _LEGACY_FILL.get(key)
    return C[token] if token else color


def rect(x, y, w, h, fill=None, stroke=None, rx=10, sw=1.6, dash=None) -> str:
    # 默认值写成 None 再在调用期解析：函数默认参数在 import 时就求值，
    # 写成 fill=C['light'] 会把蓝主题的颜色永久绑死，换主题后不跟随。
    fill = norm_fill(fill if fill is not None else C['light'])
    stroke = stroke or C['blue']
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>\n')


def box(x, y, w, h, label: str, sub: str = None, fill=None, stroke=None,
        size: float = 17, sub_size: float = 12.5, rx=10) -> str:
    """卡片：居中标题（+可选副标题）。文字超过框宽会溢出，调用方自己控制。"""
    out = rect(x, y, w, h, fill, stroke, rx)
    if sub:
        out += text(x + w / 2, y + h / 2 - 4, label, size, C['dark'], 'bold')
        out += text(x + w / 2, y + h / 2 + 18, sub, sub_size, C['grey'])
    else:
        out += text(x + w / 2, y + h / 2 + 6, label, size, C['dark'], 'bold')
    return out


def hbox(x, y, w, h, title: str, lines, color=None, fill=None,
         title_size: float = 15, line_size: float = 12.5, band: int = 40) -> str:
    """带色带的左对齐卡片：标题 + 多行正文（推荐用于流程节点/说明卡）。"""
    color = color or C['blue']
    fill = norm_fill(fill if fill is not None else C['lighter'])
    out = rect(x, y, w, h, fill, color, 10)
    out += f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{band}" rx="10" fill="{color}" opacity="0.14"/>\n'
    out += text(x + 14, y + band - 12, title, title_size, C['dark'], 'bold', 'start')
    ty = y + band + 24
    for line in lines:
        out += text(x + 14, ty, line, line_size, C['dark'], 'normal', 'start')
        ty += line_size + 6
    return out


def marker_for(color) -> str:
    """按线条颜色挑箭头 marker：绿线配绿箭头，橙线配橙箭头，否则蓝箭头。

    以前 arrow() 的 marker 默认恒为 'arrow'（蓝色），于是绿/橙分支顶着蓝箭头——
    三套主题都一样错，而且每个新模板都要自己记得传 marker。
    颜色比较不区分大小写，避免模板写成 #3dbe7b 时静默退回蓝箭头。
    """
    table = {C['green'].upper(): 'arrowG', C['orange'].upper(): 'arrowO', C['red'].upper(): 'arrowR'}
    return table.get(str(color).upper(), 'arrow')


def arrow(x1, y1, x2, y2, color=None, marker=None, width=1.8, dash=None) -> str:
    color = color or C['blue']
    marker = marker or marker_for(color)
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
            f'stroke-width="{width}" marker-end="url(#{marker})"{d}/>\n')


def path(d: str, color=None, marker=None, width=2, dash='6 5') -> str:
    color = color or C['green']
    marker = marker or marker_for(color)
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"'
            f'{dash_attr} marker-end="url(#{marker})"/>\n')


def callout(x, y, w, h, title: str, lines, fill=None, stroke=None,
            title_size: float = 15, line_size: float = 12.5) -> str:
    """问题/结论说明卡：标题 + 多行文本。"""
    fill = norm_fill(fill if fill is not None else C['red_soft'])
    stroke = stroke or C['red']
    out = rect(x, y, w, h, fill, stroke, 10, 1.4)
    out += text(x + 16, y + 30, title, title_size, C['dark'], 'bold', 'start')
    ty = y + 56
    for line in lines:
        out += text(x + 16, ty, line, line_size, C['grey'], 'normal', 'start')
        ty += line_size + 7
    return out


def legend(x, y, items, gap=150, size: float = 13) -> str:
    """横向图例：items = [(标签, 颜色), ...]。"""
    out = ''
    for label, color in items:
        out += f'<rect x="{x}" y="{y - 12}" width="20" height="13" fill="{color}"/>\n'
        out += text(x + 27, y, label, size, C['dark'], 'normal', 'start')
        x += gap
    return out


# ---------- 常用图表 ----------
def edge_label(x, y, s, size=11.5, color=None, anchor='middle', pad=4, bg=None,
               chars_per_em=1.0) -> str:
    """连线标签：先铺一层底衬再写字，压在线上也不会糊（也满足质检的“文字压线”规则）。

    x, y 是文字基线中心；anchor 与 text() 一致（start / middle / end）。
    bg 默认取当前主题的卡片色 C['card']：深色主题下是深面板，不会出现白色补丁。
    """
    color = color or C['grey']
    bg = norm_fill(bg if bg is not None else C['card'])
    w = sum(size * (1.0 if '\u4e00' <= ch <= '\u9fff' else 0.55) for ch in str(s))
    left = x - w / 2 if anchor == 'middle' else (x - w if anchor == 'end' else x)
    height = size + pad * 2
    out = (f'<rect x="{left - pad:.1f}" y="{y - size - pad + 1:.1f}" '
           f'width="{w + pad * 2:.1f}" height="{height:.1f}" rx="{pad}" fill="{bg}"/>\n')
    out += text(x, y, s, size, color, 'normal', anchor)
    return out


def axis_scale(max_value: float) -> tuple[int, int]:
    """数值轴的上限与刻度步长：(top, step)，取整到 1/2/2.5/5 档。

    刻度落在 3~5 个之间、上限刚好包住最大值；全程用 int 返回，数据写成浮点
    （38.5）时也不会崩。pareto / box_plot 共用，避免各写一份取整逻辑。
    """
    max_value = float(max_value)
    if max_value <= 0:
        return 10, 5
    raw = max_value / 4.0
    mag = 10 ** math.floor(math.log10(raw))
    step = None
    for mult in (1, 2, 2.5, 5, 10):
        if mult * mag >= raw:
            step = mult * mag
            break
    step = max(1, int(step or mag))
    top = -(-max_value // step) * step          # 向上取整到 step 的整数倍
    return max(int(top), step), step


def hbars(rows, x, y, max_w, row_h=86, bar_h=30, label_w=300, scale_max=None,
          show_pct=True, color=None) -> str:
    """横向数据条。rows = [(名称, 数值, 附加值文本, 颜色), ...]"""
    color = color or C['blue']
    top = max((r[1] for r in rows), default=1) if scale_max is None else scale_max
    out = ''
    yy = y
    for name, value, extra, col in rows:
        out += text(x - 16, yy + bar_h * 0.72, name, 14.5, C['dark'], 'bold', 'end')
        w = max_w * value / top
        out += f'<rect x="{x}" y="{yy}" width="{w:.1f}" height="{bar_h}" rx="4" fill="{col or color}"/>\n'
        tail = f'{value:g}' + (f'　{extra}' if extra else '')
        out += text(x + w + 12, yy + bar_h * 0.72, tail, 13, C['dark'], 'bold', 'start')
        yy += row_h
    return out


def stacked(x, y, w, h, segments, label_inline_min=42) -> str:
    """单条堆叠：segments = [(数值(0-100), 颜色, 文字颜色), ...]，返回 (svg, 说明)。"""
    out = ''
    cx = x
    for value, color, text_color in segments:
        sw = w * value / 100.0
        if sw <= 0:
            continue
        out += f'<rect x="{cx:.1f}" y="{y}" width="{sw:.1f}" height="{h}" fill="{color}" stroke="{C["bg"]}" stroke-width="1"/>\n'
        if sw >= label_inline_min:
            out += text(cx + sw / 2, y + h * 0.65, f'{value:g}', 12.5, text_color, 'bold')
        cx += sw
    return out


def waterfall(x, y, w, h, base, steps, lo=None, hi=None, bar_w=80, gap=110,
              color=None, base_color=None) -> str:
    """瀑布图：base 起点值，steps = [(名称, 增量, 附加说明), ...]。"""
    color = color or C['green']
    base_color = norm_fill(base_color or C['base_bar'])
    lo = lo if lo is not None else base - 6
    hi = hi if hi is not None else base + sum(s[1] for s in steps) + 4
    scale = h / (hi - lo)

    def yy(v):
        return y + h - (v - lo) * scale

    out = ''
    # 起点
    out += f'<rect x="{x}" y="{yy(base):.1f}" width="{bar_w}" height="{(base - lo) * scale:.1f}" fill="{base_color}" stroke="{C["blue"]}"/>\n'
    out += text(x + bar_w / 2, yy(base) - 12, f'{base:.2f}%', 13.5, C['blue'], 'bold')
    cur = base
    cx = x + bar_w + 30
    for name, step, note in steps:
        top = yy(cur + step)
        bottom = yy(cur)
        out += f'<rect x="{cx}" y="{top:.1f}" width="{bar_w}" height="{(bottom - top):.1f}" fill="{color}" opacity="0.85"/>\n'
        out += text(cx + bar_w / 2, top - 10, f'+{step:.2f}', 13, color, 'bold')
        out += text(cx + bar_w / 2, y + h + 28, name, 15, C['dark'], 'bold')
        if note:
            out += text(cx + bar_w / 2, y + h + 50, note, 11.5, C['grey'])
        out += f'<line x1="{cx + bar_w}" y1="{yy(cur + step):.1f}" x2="{cx + gap}" y2="{yy(cur + step):.1f}" stroke="{C["grey"]}" stroke-width="1" stroke-dasharray="4 4"/>\n'
        cur += step
        cx += gap
    # 终点
    out += f'<rect x="{cx}" y="{yy(cur):.1f}" width="{bar_w}" height="{(cur - lo) * scale:.1f}" fill="{C["blue"]}"/>\n'
    out += text(cx + bar_w / 2, yy(cur) - 12, f'{cur:.2f}%', 13.5, C['blue'], 'bold')
    out += text(cx + bar_w / 2, y + h + 28, '合计', 15, C['dark'], 'bold')
    return out
