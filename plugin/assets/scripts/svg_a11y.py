# -*- coding: utf-8 -*-
"""svg_a11y —— 给生成出来的 SVG 补上无障碍契约（借鉴 diagram-design 的做法）。

契约（与 W3C SVG Accessibility 一致）：
1. `<svg role="img" aria-labelledby="{slug}-title {slug}-desc">`
2. `<title>` 是 `<svg>` 的第一个子元素，在 `<defs>` 之前；
3. ID 用 `{slug}-title` / `{slug}-desc`，不要裸 `title`（多图同页会冲突）；
4. title ≤ 60 字，是图的名字；desc 一句话讲“内容是什么”，不是“几何怎么画”。

用法：
    from svg_a11y import ensure_a11y
    svg = ensure_a11y(svg, title='问答链路时序', desc='一次问答请求经过网关、服务、检索与兜底的耗时。')

auto 模式会从图里的第一个大字号 <text> 提取标题、第二个提取副标题。
"""
from __future__ import annotations

import html
import re
import unicodedata

MAX_TITLE = 60


def slugify(name: str) -> str:
    """把文件名/中文标题转成稳定的 ASCII slug（ID 只能用 ASCII 安全字符）。"""
    ascii_part = unicodedata.normalize('NFKD', name or '').encode('ascii', 'ignore').decode()
    slug = re.sub(r'[^a-zA-Z0-9]+', '-', ascii_part).strip('-').lower()
    return slug or 'diagram'


def _texts(svg: str):
    """按出现顺序抽出 (字号, 文本)。"""
    out = []
    for m in re.finditer(r'<text\b([^>]*)>(.*?)</text>', svg, re.S):
        attrs, body = m.group(1), m.group(2)
        size = re.search(r'font-size="([\d.]+)"', attrs)
        body = re.sub(r'<[^>]+>', '', body)
        body = html.unescape(body).strip()
        if body:
            out.append((float(size.group(1)) if size else 0.0, body))
    return out


def auto_title(svg: str) -> tuple[str, str]:
    texts = _texts(svg)
    if not texts:
        return '', ''
    big = max(texts, key=lambda t: t[0])
    title = big[1][:MAX_TITLE]
    rest = [t for t in texts if t[1] != title and len(t[1]) <= 90]
    desc = rest[0][1] if rest else ''
    return title, desc


def ensure_a11y(svg: str, title: str | None = None, desc: str | None = None,
                slug: str | None = None) -> str:
    """补齐 role / aria-labelledby / <title> / <desc>。已有契约时原样返回。"""
    if 'aria-labelledby=' in svg.split('>', 1)[0] and '<title' in svg:
        return svg

    auto_t, auto_d = auto_title(svg)
    title = (title or auto_t or 'diagram')[:MAX_TITLE]
    desc = desc or auto_d or title
    slug = slug or 'diagram'
    tid, did = f'{slug}-title', f'{slug}-desc'

    m = re.match(r'<svg\b([^>]*)>', svg, re.S)
    if not m:
        return svg
    attrs = m.group(1)
    if 'role=' not in attrs:
        attrs += ' role="img"'
    if 'aria-labelledby=' not in attrs:
        attrs += f' aria-labelledby="{tid} {did}"'

    head = (f'<svg{attrs}>\n'
            f'<title id="{tid}">{html.escape(title)}</title>\n'
            f'<desc id="{did}">{html.escape(desc)}</desc>\n')
    return head + svg[m.end():]


def describe(svg: str) -> dict:
    """返回契约检查结果，供 check_svg.py 使用。"""
    head = svg.split('>', 1)[0] + '>'
    return {
        'role': 'role="img"' in head,
        'labelledby': 'aria-labelledby=' in head,
        'title_first': bool(re.match(r'\s*<svg[^>]*>\s*(<!--.*?-->\s*)?<title', svg, re.S)),
        'title_id': bool(re.search(r'<title id="[^"]+-title"', svg)),
        'desc': '<desc' in svg,
    }
