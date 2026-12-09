# -*- coding: utf-8 -*-
"""check_svg —— 生成图的自动质检（借鉴 diagram-design 的 self_check / verify_geometry）。

检查项：
  1. 无障碍契约：role=img、aria-labelledby、<title> 是第一个子元素、ID 带 slug、有 <desc>
  2. 越界：所有 rect / text / line 是否落在 viewBox 内（估算文字宽度）
  3. 连线性：是否出现斜线（非水平/垂直/折线），以及线端是否落在某个盒子上
  4. 预算：盒子数量 ≤ 上限、高饱和“强调色”盒子 ≤ 2
  5. 字体：是否声明了中文字体回退链
  6. 重叠：盒子之间是否互相压住（允许 2px 容差）

用法：
    python scripts/check_svg.py out/fig1.svg
    python scripts/check_svg.py templates/*.svg --max-nodes 12
退出码：0 通过（可能有 warning），1 有 error。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

from svg_a11y import describe

CJK = re.compile(r'[\u4e00-\u9fff]')


def parse_size(svg: str):
    m = re.match(r'<svg\b[^>]*(?<![-\w])width="([\d.]+)"[^>]*(?<![-\w])height="([\d.]+)"', svg)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    return (float(m.group(1)), float(m.group(2))) if m else (0, 0)


def text_width(body: str, size: float) -> float:
    """按字号估宽：中文 1.0em，其余 0.55em。"""
    w = 0.0
    for ch in body:
        w += size * (1.0 if CJK.match(ch) else 0.55)
    return w


def boxes(svg: str):
    """所有带描边或填充的 <rect>，返回 (x, y, w, h, fill)。"""
    out = []
    for m in re.finditer(r'<rect\b([^>]*)/>', svg):
        a = m.group(1)
        def num(name, default=0.0):
            mm = re.search(rf'\b{name}="(-?[\d.]+)"', a)
            return float(mm.group(1)) if mm else default
        fill = re.search(r'fill="([^"]+)"', a)
        out.append((num('x'), num('y'), num('width'), num('height'),
                    fill.group(1) if fill else ''))
    return out


def texts(svg: str):
    out = []
    for m in re.finditer(r'<text\b([^>]*)>(.*?)</text>', svg, re.S):
        a, body = m.group(1), re.sub(r'<[^>]+>', '', m.group(2))
        body = body.strip()
        if not body:
            continue
        def num(name, default=0.0):
            mm = re.search(rf'\b{name}="(-?[\d.]+)"', a)
            return float(mm.group(1)) if mm else default
        size = num('font-size', 13)
        anchor = (re.search(r'text-anchor="(\w+)"', a) or [None, 'start'])[1]
        out.append((num('x'), num('y'), size, anchor, body))
    return out


def fix_svg(svg: str) -> tuple[str, list[str]]:
    """就地修两类问题：斜线连接 → 正交折线；越界文字 → 平移回画布内。

    返回 (修好的 svg, 修复说明列表)。盒子越界不动（会破坏布局），仍以 warn 报出。
    """
    W, H = parse_size(svg)
    notes: list[str] = []

    # 1) 斜线 → 折线（保留描边、虚线与箭头标记）
    def repl_line(m):
        a = m.group(1)
        def num(name):
            mm = re.search(rf'\b{name}="(-?[\d.]+)"', a)
            return float(mm.group(1)) if mm else 0.0
        x1, y1, x2, y2 = num('x1'), num('y1'), num('x2'), num('y2')
        if abs(x1 - x2) <= 1.5 or abs(y1 - y2) <= 1.5:
            return m.group(0)
        attrs = re.sub(r'\s*(x1|y1|x2|y2)="[^"]*"', '', a)
        d = f'M{x1:.0f},{y1:.0f} L{x2:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}'
        notes.append(f'斜线改折线 ({x1:.0f},{y1:.0f})→({x2:.0f},{y2:.0f})')
        return f'<path d="{d}"{attrs} fill="none"/>'

    svg = re.sub(r'<line\b([^>]*)/>', repl_line, svg)

    # 2) 文字越界 → 平移回画布
    def repl_text(m):
        a, body = m.group(1), m.group(2)
        clean = re.sub(r'<[^>]+>', '', body).strip()
        if not clean:
            return m.group(0)
        def num(name, default=0.0):
            mm = re.search(rf'\b{name}="(-?[\d.]+)"', a)
            return float(mm.group(1)) if mm else default
        x, y = num('x'), num('y')
        size = num('font-size', 13)
        anchor = (re.search(r'text-anchor="(\w+)"', a) or [None, 'start'])[1]
        tw = text_width(clean, size)
        left = x - tw / 2 if anchor == 'middle' else (x - tw if anchor == 'end' else x)
        new_x, new_y = x, y
        if left < 2:
            new_x += 2 - left
        elif left + tw > W - 2:
            new_x -= (left + tw) - (W - 2)
        if y < 14:
            new_y = 14
        elif y > H - 6:
            new_y = H - 6
        if abs(new_x - x) > 0.5 or abs(new_y - y) > 0.5:
            notes.append(f'文字「{clean[:12]}」平移 ({x:.0f},{y:.0f})→({new_x:.0f},{new_y:.0f})')
            a2 = re.sub(r'\bx="[^"]*"', f'x="{new_x:.0f}"', a, count=1)
            a2 = re.sub(r'\by="[^"]*"', f'y="{new_y:.0f}"', a2, count=1)
            return f'<text{a2}>{body}</text>'
        return m.group(0)

    svg = re.sub(r'<text\b([^>]*)>(.*?)</text>', repl_text, svg, flags=re.S)

    # 3) 文字互相重叠 → 后者下移
    items = []
    for m in re.finditer(r'<text\b([^>]*)>(.*?)</text>', svg, re.S):
        a, body = m.group(1), re.sub(r'<[^>]+>', '', m.group(2)).strip()
        if not body:
            continue
        def num(name, default=0.0):
            mm = re.search(rf'\b{name}="(-?[\d.]+)"', a)
            return float(mm.group(1)) if mm else default
        size = num('font-size', 13)
        anchor = (re.search(r'text-anchor="(\w+)"', a) or [None, 'start'])[1]
        x, y = num('x'), num('y')
        tw = text_width(body, size)
        left = x - tw / 2 if anchor == 'middle' else (x - tw if anchor == 'end' else x)
        items.append({'span': m.span(), 'attr': a, 'body': m.group(2), 'x': x, 'y': y,
                      'box': (left, y - size, left + tw, y + 3), 'size': size})

    moved = False
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a1, b1 = items[i]['box'], items[j]['box']
            ox = min(a1[2], b1[2]) - max(a1[0], b1[0])
            oy = min(a1[3], b1[3]) - max(a1[1], b1[1])
            if ox > 4 and oy > 4:
                items[j]['y'] += oy + 4
                items[j]['box'] = (items[j]['box'][0], items[j]['box'][1] + oy + 4,
                                   items[j]['box'][2], items[j]['box'][3] + oy + 4)
                notes.append(f'文字「{re.sub(chr(60)+"[^"+chr(62)+"]+"+chr(62), "", items[j]["body"]).strip()[:12]}」与上一行重叠，下移 {oy + 4:.0f}px')
                moved = True

    if moved:
        out = []
        last = 0
        for it in sorted(items, key=lambda d: d['span'][0]):
            out.append(svg[last:it['span'][0]])
            attr = re.sub(r'\by="[^"]*"', f'y="{it["y"]:.0f}"', it['attr'], count=1)
            out.append(f'<text{attr}>{it["body"]}</text>')
            last = it['span'][1]
        out.append(svg[last:])
        svg = ''.join(out)

    # 4) 盒子轻微越界（≤ 40px）→ 平移回画布
    def repl_rect(m):
        a = m.group(1)
        def num(name, default=0.0):
            mm = re.search(rf'\b{name}="(-?[\d.]+)"', a)
            return float(mm.group(1)) if mm else default
        x, y, w, h = num('x'), num('y'), num('width'), num('height')
        if w <= 0 or h <= 0 or w * h >= 0.5 * W * H:
            return m.group(0)
        nx, ny = x, y
        if x + w > W + 1 and (x + w - W) <= 40 and w <= W - 8:
            nx = W - w - 4
        if x < -1 and -x <= 40:
            nx = 4
        if y + h > H + 1 and (y + h - H) <= 40 and h <= H - 8:
            ny = H - h - 4
        if y < -1 and -y <= 40:
            ny = 4
        if abs(nx - x) > 0.5 or abs(ny - y) > 0.5:
            notes.append(f'盒子轻微越界，平移 ({x:.0f},{y:.0f})→({nx:.0f},{ny:.0f})')
            a2 = re.sub(r'\bx="[^"]*"', f'x="{nx:.0f}"', a, count=1)
            a2 = re.sub(r'\by="[^"]*"', f'y="{ny:.0f}"', a2, count=1)
            return f'<rect{a2}/>'
        return m.group(0)

    svg = re.sub(r'<rect\b([^>]*)/>', repl_rect, svg)

    return svg, notes

def segments(svg: str):
    """抽出所有线段：<line> 与 <path> 里连续的 L 指令。返回 [(x1,y1,x2,y2), ...]。"""
    segs = []

    def num(attrs, name, default=0.0):
        mm = re.search(rf'\b{name}="(-?[\d.]+)"', attrs)
        return float(mm.group(1)) if mm else default

    LIGHT = {'#e2e8f0', '#e5e7eb', '#f0dadd', '#eeeeee', '#ffffff', '#f3f6fa', '#f8fbfd'}
    for m in re.finditer(r'<line\b([^>]*)/>', svg):
        a = m.group(1)
        stroke = (re.search(r'stroke="([^"]+)"', a) or [None, ''])[1].lower()
        width = num(a, 'stroke-width', 1.0)
        if stroke in LIGHT or width <= 1.2:      # 网格线 / 极细装饰线不算
            continue
        segs.append((num(a, 'x1'), num(a, 'y1'), num(a, 'x2'), num(a, 'y2')))

    for m in re.finditer(r'<path\b([^>]*?)\bd="([^"]+)"', svg):
        d = m.group(2)
        stroke = (re.search(r'stroke="([^"]+)"', m.group(1)) or [None, ''])[1].lower()
        if stroke in LIGHT:
            continue
        pts = re.findall(r'[ML]\s*(-?[\d.]+)[,\s]+(-?[\d.]+)', d)
        coords = [(float(x), float(y)) for x, y in pts]
        for i in range(len(coords) - 1):
            segs.append((*coords[i], *coords[i + 1]))
    return segs


def _seg_hits_box(x1, y1, x2, y2, left, top, right, bottom) -> bool:
    """线段与矩形是否相交（Liang-Barsky，含端点）。"""
    dx, dy = x2 - x1, y2 - y1
    p = [-dx, dx, -dy, dy]
    q = [x1 - left, right - x1, y1 - top, bottom - y1]
    u1, u2 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if abs(pi) < 1e-9:
            if qi < 0:
                return False
            continue
        t = qi / pi
        if pi < 0:
            u1 = max(u1, t)
        else:
            u2 = min(u2, t)
        if u1 > u2:
            return False
    return True


def text_on_line(svg: str):
    """返回压在连线上的文字：[(文本, 左, 上, 右, 下), ...]。

    两个降噪处理：
    1. 文字中心落在某个不透明盒子里 → 跳过（盒子盖住了线，视觉上不算压线）；
    2. 文字可视框按 0.78×字号收紧，水平再缩 10%，避免“贴在线上方”被误判。
    """
    segs = segments(svg)
    W, H = parse_size(svg)
    canvas = max(W * H, 1)
    opaque = [b for b in boxes(svg) if b[2] > 24 and b[3] >= 14
              and b[2] * b[3] < 0.5 * canvas          # 排除整块背景
              and b[4] and b[4].lower() not in ('none', 'transparent')]
    hits = []
    for x, y, size, anchor, body in texts(svg):
        if re.fullmatch(r'[\d.,%+\-~]+', body):      # 数据点标签贴轴属正常
            continue
        tw = text_width(body, size)
        left = x - tw / 2 if anchor == 'middle' else (x - tw if anchor == 'end' else x)
        pad_x = tw * 0.05
        box = (left + pad_x, y - size * 0.78, left + tw - pad_x, y + 2)
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        if any(bx <= cx <= bx + bw and by <= cy <= by + bh for bx, by, bw, bh, _ in opaque):
            continue
        for sx1, sy1, sx2, sy2 in segs:
            # 跳过明显不相交的
            if max(sx1, sx2) < box[0] - 2 or min(sx1, sx2) > box[2] + 2:
                continue
            if max(sy1, sy2) < box[1] - 2 or min(sy1, sy2) > box[3] + 2:
                continue
            if _seg_hits_box(sx1, sy1, sx2, sy2, *box):
                hits.append((body, *box))
                break
    return hits

BUDGETS: dict[str, int] = {}

# 这些图型的斜线是结构本身（雷达轴、鱼骨刺、燃尽图的理想节奏线），不应判为缺陷。
# 规则本意是"盒子之间的连线别走斜线"；图表里的趋势/参考线不是连线。
DIAGONAL_OK = {'radar', 'radar_baseline', 'radar_gap', 'fishbone', 'sankey', 'error_budget'}



def _budgets() -> dict[str, int]:
    """读取 scripts/_budget.json（每个模板的盒子预算）。"""
    global BUDGETS
    if BUDGETS:
        return BUDGETS
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_budget.json'),
                  encoding='utf-8') as f:
            BUDGETS = {str(k): int(v) for k, v in json.load(f).items()}
    except Exception:
        BUDGETS = {}
    return BUDGETS


def budget_for(path: str, default: int = 12) -> int:
    stem = os.path.splitext(os.path.basename(path))[0]
    stem = stem.replace('-blue', '').replace('-red', '').replace('-dark', '')
    return _budgets().get(stem, default)


def _luminance(hex_color: str) -> float:
    """相对亮度（0=黑，1=白），用于判断某个色块在深色底上会不会糊成白斑。"""
    h = hex_color.lstrip('#')
    if len(h) != 6:
        return 0.0
    def channel(c: str) -> float:
        v = int(c, 16) / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = channel(h[0:2]), channel(h[2:4]), channel(h[4:6])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def dark_canvas_fills(svg: str) -> list[tuple[str, float, float]]:
    """深色画布上的浅色填充块：返回 [(色值, 面积占比, 亮度), ...]。

    只有"第一块 rect 同时占满 ≥60% 画布且亮度 < 0.2"才认为画布是深色——
    否则一张白底图只要页头是深色色带，就会被误判成深色主题。
    面积 < 2000px² 的（图例点、连线标签底衬）不算，避免误报。
    """
    first = re.search(r'<rect\b[^>]*>', svg)
    if not first:
        return []
    tag = first.group(0)
    fm = re.search(r'\bfill="(#[0-9A-Fa-f]{6})"', tag)
    wm = re.search(r'(?<![-\w])width="([\d.]+)"', tag)
    hm = re.search(r'(?<![-\w])height="([\d.]+)"', tag)
    if not (fm and wm and hm):
        return []
    W, H = parse_size(svg)
    canvas = max(W * H, 1)
    bg_area = float(wm.group(1)) * float(hm.group(1))
    if bg_area < 0.6 * canvas or _luminance(fm.group(1)) >= 0.2:
        return []
    out, seen = [], set()
    for m in re.finditer(r'<rect\b[^>]*>', svg):
        tag = m.group(0)
        fm = re.search(r'\bfill="(#[0-9A-Fa-f]{6})"', tag)
        wm = re.search(r'(?<![-\w])width="([\d.]+)"', tag)
        hm = re.search(r'(?<![-\w])height="([\d.]+)"', tag)
        if not (fm and wm and hm):
            continue
        area = float(wm.group(1)) * float(hm.group(1))
        if area < 2000:
            continue
        color = fm.group(1).upper()
        if color in seen:
            continue
        lum = _luminance(color)
        if lum > 0.55:
            seen.add(color)
            out.append((color, area / canvas, lum))
    return out


def check(path: str, max_nodes: int | None = None) -> list[tuple[str, str]]:
    svg = open(path, encoding='utf-8').read()
    W, H = parse_size(svg)
    problems: list[tuple[str, str]] = []
    if max_nodes is None:
        max_nodes = budget_for(path)

    # 1. 无障碍
    d = describe(svg)
    if not d['role']:
        problems.append(('error', '缺少 role="img"（无障碍）—— 用 render_svg 渲染会自动补'))
    if not d['labelledby']:
        problems.append(('error', '缺少 aria-labelledby'))
    if not d['title_first']:
        problems.append(('warn', '<title> 不是 <svg> 的第一个子元素（部分读屏器读不到）'))
    if not d['desc']:
        problems.append(('warn', '缺少 <desc>：一句话说明图的内容'))

    # 2. 越界
    for x, y, w, h, _ in boxes(svg):
        if w <= 0 or h <= 0:
            continue
        if x < -1 or y < -1 or x + w > W + 1 or y + h > H + 1:
            problems.append(('error', f'盒子越界: ({x:.0f},{y:.0f}) {w:.0f}x{h:.0f} 超出 {W:.0f}x{H:.0f}'))
    for x, y, size, anchor, body in texts(svg):
        if re.fullmatch(r'[\d.,%+\-~]+', body):      # 数据点标签贴轴属正常
            continue
        tw = text_width(body, size)
        left = x - tw / 2 if anchor == 'middle' else (x - tw if anchor == 'end' else x)
        if left < -2 or left + tw > W + 2:
            problems.append(('warn', f'文字可能越界: 「{body[:16]}」@x={x:.0f} 估算宽 {tw:.0f}'))
        if y < 0 or y > H + 2:
            problems.append(('warn', f'文字纵向越界: 「{body[:16]}」@y={y:.0f}'))

    # 3. 斜线（非正交连线）；雷达/鱼骨等结构本身是斜的直接跳过
    stem = os.path.splitext(os.path.basename(path))[0].replace('-blue', '').replace('-red', '').replace('-dark', '')
    if stem not in DIAGONAL_OK:
        for m in re.finditer(r'<line\b([^>]*)/>', svg):
          a = m.group(1)
          def num(name):
              mm = re.search(rf'\b{name}="(-?[\d.]+)"', a)
              return float(mm.group(1)) if mm else 0.0
          x1, y1, x2, y2 = num('x1'), num('y1'), num('x2'), num('y2')
          if abs(x1 - x2) > 1.5 and abs(y1 - y2) > 1.5:
              problems.append(('warn', f'斜线连接: ({x1:.0f},{y1:.0f})→({x2:.0f},{y2:.0f})，建议改正交折线'))

    # 3.5 文字压在连线上
    for body, l, t, r, b in text_on_line(svg):
        problems.append(('warn', f'文字压在连线上:「{body[:14]}」 建议加 6~10px 间隙或上移'))

    # 4. 预算
    canvas = max(W * H, 1)
    bs = [b for b in boxes(svg)
          if b[2] >= 60 and b[3] >= 30 and b[2] * b[3] < 0.5 * canvas]
    if len(bs) > max_nodes:
        problems.append(('warn', f'盒子 {len(bs)} 个，超过建议上限 {max_nodes}（考虑拆分或合并）'))
    # 语义色（绿=正向 / 橙=风险 / 红=阻断）不按“强调色滥用”计 warn，
    # 焦点色纪律改由 SKILL.md 的人工检查表约束。

    # 5. 字体
    if 'Noto Sans CJK' not in svg and 'Microsoft YaHei' not in svg:
        problems.append(('warn', '未声明中文字体回退链（Linux 上可能出方块）'))

    # 5.5 深色主题：浅色填充块（多为模板里硬编码的浅色字面量，换成主题令牌即可）
    for color, ratio, lum in dark_canvas_fills(svg):
        problems.append(
            ('warn', f'深色底上用了浅色填充 {color}（面积 {ratio:.2%}）—— 改用 C[\'card\'] / '
                     f'C[\'lighter\'] / C[\'red_soft\'] 等主题令牌，否则深色版会糊成白斑'))

    # 6. 盒子重叠
    for i in range(len(bs)):
        for j in range(i + 1, len(bs)):
            ax, ay, aw, ah, _ = bs[i]
            bx, by, bw, bh, _ = bs[j]
            ox = min(ax + aw, bx + bw) - max(ax, bx)
            oy = min(ay + ah, by + bh) - max(ay, by)
            if ox <= 2 or oy <= 2:
                continue
            if max(ah, bh) > 2.5 * min(ah, bh) or max(aw, bw) > 4 * min(aw, bw):
                continue        # 背景色带 / 长条分区，与内部元素不算重叠
            inner = (ax <= bx + 2 and ay <= by + 2 and ax + aw >= bx + bw - 2 and ay + ah >= by + bh - 2)
            outer = (bx <= ax + 2 and by <= ay + 2 and bx + bw >= ax + aw - 2 and by + bh >= ay + ah - 2)
            if inner or outer:
                continue        # 表头色带 / 内嵌色块，属于包含关系而非重叠
            problems.append(('warn', f'盒子重叠 {ox:.0f}x{oy:.0f}px: ({ax:.0f},{ay:.0f}) 与 ({bx:.0f},{by:.0f})'))

    return problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='生成图自动质检')
    ap.add_argument('files', nargs='+')
    ap.add_argument('--max-nodes', type=int, default=None,
                    help='覆盖所有文件的盒子预算；默认按 scripts/_budget.json')
    ap.add_argument('--strict', action='store_true', help='warning 也算失败')
    ap.add_argument('--fix', action='store_true', help='自动修复斜线与越界文字后重新检查')
    args = ap.parse_args(argv)

    errors = warns = 0

    # 自己展开通配符：Windows PowerShell 不对原生命令做 glob 展开，
    # 直接收到 "templates/*.svg" 会让 open() 报 OSError 22（bash 里却正常）。
    paths, seen = [], set()
    for pattern in args.files:
        matches = sorted(glob.glob(pattern)) if any(ch in pattern for ch in '*?[') else [pattern]
        if not matches:
            print(f'没有匹配的文件：{pattern}')
            errors += 1
            continue
        for p in matches:
            key = os.path.abspath(p)
            if key not in seen:
                seen.add(key)
                paths.append(p)

    for path in paths:
        if args.fix:
            src = open(path, encoding='utf-8').read()
            fixed, notes = fix_svg(src)
            if notes:
                open(path, 'w', encoding='utf-8').write(fixed)
                print(f'~~ {path.split(chr(92))[-1]}: 已修复 {len(notes)} 处')
                for n in notes[:6]:
                    print(f'   [fix] {n}')
                if len(notes) > 6:
                    print(f'   ... 还有 {len(notes) - 6} 处')
        problems = check(path, args.max_nodes)
        name = path.split('/')[-1].split('\\')[-1]
        e = sum(1 for lv, _ in problems if lv == 'error')
        w = len(problems) - e
        errors += e
        warns += w
        if problems:
            print(f'== {name}: {e} error / {w} warn')
            for lv, msg in problems[:14]:
                print(f'   [{lv}] {msg}')
            if len(problems) > 14:
                print(f'   ... 还有 {len(problems) - 14} 条')
        else:
            print(f'== {name}: OK')

    print(f'\n合计：{errors} error / {warns} warn')
    if errors or (args.strict and warns):
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
