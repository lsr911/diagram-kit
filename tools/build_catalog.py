#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 docs/map.html —— 离线图型目录（可搜索、三主题缩略图、一键复制命令与数据字典）。

三个输入：
  * `tools/catalog_template.html` —— 页面骨架（CSS/JS/交互），含 COUNT/SCENES/CARDS/SNIPS 占位符
  * `tools/catalog_meta.py`       —— 策展元数据：展示名、分组、场景标签、搜索关键词
  * `skill/templates/*.py`        —— 模板本体：渲染缩略图、抽数据字典

用法：
    python tools/build_catalog.py                      # 全量生成（需 Edge/Chrome，约 3~5 分钟）
    python tools/build_catalog.py --only pareto,slope  # 只重渲染这两个，其余复用页面里的缩略图
    python tools/build_catalog.py --no-thumbs          # 不渲染，只更新文字/元数据
    python tools/build_catalog.py --check              # 只校验页面是否落后（不渲染，CI 用）

依赖：渲染用本机 Edge/Chrome（同 render_svg.py）；JPEG 缩略图需要 Pillow
（没装则退化为内联 PNG，页面会明显变大但可用）。
"""
from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import importlib
import io
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skill'
SCRIPTS = SKILL / 'scripts'
TEMPLATES = SKILL / 'templates'
TOOLS = ROOT / 'tools'
CATALOG = ROOT / 'docs' / 'map.html'

sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(SCRIPTS))

from catalog_meta import CARDS, GROUPS, VERSION  # noqa: E402

SNIPPET_LIMIT = 620
THEMES = ('blue', 'red', 'dark')


def template_names() -> list[str]:
    return sorted(p.stem for p in TEMPLATES.glob('*.py') if p.stem != 'run_all')


def source_hash(stem: str) -> str:
    """模板源码指纹（12 位）：让 --check 能发现"只改了 build()、缩略图没重建"。

    按**文本**（read_text 会把 CRLF 归一成 LF）而不是原始字节算：
    否则 Windows 工作区与 Linux CI 检出同一提交会得到不同指纹，页面永远"落后"。
    """
    text = (TEMPLATES / f'{stem}.py').read_text(encoding='utf-8')
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:12]


# ---------- 数据字典 ----------
#: 这些模块级赋值不是"数据"，不放进可复制片段
NOISE_NAMES = {'HERE', 'SYS_PATH'}


def _target_names(node) -> list[str]:
    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
    names: list[str] = []
    for target in targets:
        if isinstance(target, ast.Name):
            names.append(target.id)
        elif isinstance(target, ast.Tuple):
            names.extend(e.id for e in target.elts if isinstance(e, ast.Name))
    return names


def data_snippet(stem: str, limit: int = SNIPPET_LIMIT) -> str:
    """抽模板顶部的"数据字典"区：模块级赋值，跳过 import / HERE / 主题调用。

    用 AST 而不是行正则：正则会被 docstring 里的 "FLOWS = [...]" 骗到，
    也会把 `HERE = os.path.dirname(...)` 当数据。
    截断只在**顶层语句边界**发生，保证复制出来的永远是合法 Python 前缀。
    """
    src = (TEMPLATES / f'{stem}.py').read_text(encoding='utf-8')
    tree = ast.parse(src)
    lines = src.splitlines()
    picks = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.If)):
            break
        if not isinstance(node, (ast.Assign, ast.AnnAssign)) or node.value is None:
            continue
        names = _target_names(node)
        if not names or any(n in NOISE_NAMES or n.startswith('_') for n in names):
            continue
        picks.append(node)
    if not picks:
        return ''
    start, end = picks[0].lineno - 1, picks[-1].end_lineno
    picked: list[str] = []
    for line in lines[start:end]:
        # 超长时停在下一个顶层语句之前（缩进行一定属于当前语句，不能切）
        if picked and not line[:1].isspace() and len('\n'.join(picked + [line])) > limit:
            break
        picked.append(line)
    return '\n'.join(picked).strip()


# ---------- 缩略图 ----------
_MODULE_THEME: dict[str, str] = {}


def build_svg(stem: str, theme: str) -> str:
    import diagram_lib  # noqa: PLC0415
    from svg_a11y import ensure_a11y  # noqa: PLC0415

    sys.path.insert(0, str(TEMPLATES))
    sys.argv = [stem, '--theme', theme]
    diagram_lib.use_theme(theme)
    module = importlib.import_module(stem)
    # 模板把 C[...] 烘焙进模块级常量，换主题必须重新执行模块体；
    # 同一主题重入则跳过 reload（一次生成里每个模板要出 3 个主题）。
    if _MODULE_THEME.get(stem) not in (None, theme):
        module = importlib.reload(module)
    elif _MODULE_THEME.get(stem) is None and stem in sys.modules:
        module = importlib.reload(module)
    _MODULE_THEME[stem] = theme
    return ensure_a11y(module.build(), slug=stem)


def png_to_b64(png: Path, width: int, quality: int) -> tuple[str, str]:
    """PNG → (mime, base64)。有 Pillow 就缩宽并转 JPEG，否则内联原 PNG。"""
    try:
        from PIL import Image  # noqa: PLC0415
    except ImportError:
        return 'image/png', base64.b64encode(png.read_bytes()).decode('ascii')
    img = Image.open(png).convert('RGB')
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=quality, optimize=True, progressive=True)
    return 'image/jpeg', base64.b64encode(buf.getvalue()).decode('ascii')


def render_thumbs(stems: list[str], work: Path, width: int, quality: int) -> dict[str, dict]:
    import render_svg  # noqa: PLC0415

    thumbs: dict[str, dict] = {}
    total = len(stems) * len(THEMES)
    done = 0
    for stem in stems:
        thumbs[stem] = {}
        for theme in THEMES:
            svg_path = work / f'{stem}-{theme}.svg'
            png_path = work / f'{stem}-{theme}.png'
            svg_path.write_text(build_svg(stem, theme), encoding='utf-8')
            render_svg.render(str(svg_path), str(png_path), scale=1.0)
            mime, b64 = png_to_b64(png_path, width, quality)
            thumbs[stem][theme] = b64
            thumbs[stem]['mime'] = mime
            done += 1
            print(f'  [{done}/{total}] {stem} · {theme}', flush=True)
    return thumbs


def existing_thumbs() -> dict[str, dict]:
    """从当前页面里取已内联的缩略图（--no-thumbs / --only / --check 时复用）。"""
    if not CATALOG.exists():
        return {}
    html = CATALOG.read_text(encoding='utf-8')
    out: dict[str, dict] = {}
    for m in re.finditer(r'<button class="card"(.*?)</button>', html, re.S):
        body = m.group(1)
        stem = re.search(r'data-stem="([^"]+)"', body)
        if not stem:
            continue
        # mime 必须按卡片真实值复用：无机器的 PNG 回退不能被改写成 image/jpeg
        mime = re.search(r'data-mime="([^"/]+)"', body)
        if not mime:
            src = re.search(r'src="data:([^;]+);base64,', body)
            mime_value = src.group(1) if src else 'image/jpeg'
        else:
            mime_value = mime.group(1)
        thumbs: dict[str, str] = {'mime': mime_value}
        for attr, theme in (('data-b', 'blue'), ('data-r', 'red'), ('data-d', 'dark')):
            got = re.search(attr + r'="([^"]+)"', body)
            if got:
                thumbs[theme] = got.group(1)
        out[stem.group(1)] = thumbs
    return out


# ---------- 页面 ----------
def scene_counts(cards) -> dict[str, int]:
    counts: dict[str, int] = {}
    for _stem, _title, _group, scenes, _kw in cards:
        for scene in scenes:
            counts[scene] = counts.get(scene, 0) + 1
    return counts


def card_html(stem: str, title: str, group_color: str, group_tint: str,
              scenes: list[str], kw: list[str], thumb: dict) -> str:
    mime = thumb.get('mime', 'image/jpeg')
    key = ' '.join([stem, title, *scenes, *kw])
    blue = thumb.get('blue', '')
    # data-src 是模板源码指纹：--check 复用页面里的旧缩略图重算，
    # 只有这个字段能把"改了 build() 但没重建目录"暴露出来（重算文本会变）。
    src = source_hash(stem)
    return (
        f'      <button class="card" data-key="{key}" data-title="{title}"\n'
        f'              data-cmd="python templates/{stem}.py" data-stem="{stem}"\n'
        f'              data-src="{src}" data-mime="{mime}" data-b="{blue}"\n'
        f'              data-r="{thumb.get("red", "")}" data-d="{thumb.get("dark", "")}"\n'
        f'              style="--c:{group_color};--t:{group_tint}">\n'
        f'        <img class="thumb" alt="{title} 示例" data-t="blue" '
        f'src="data:{mime};base64,{blue}">\n'
        f'        <div class="meta"><span class="dot"></span><span class="label">{title}</span>'
        f'<span class="stem">{stem}</span></div>\n'
        f'      </button>')


def recipe_stems() -> set[str]:
    """页面骨架里"多图配方"引用的模板名（防止配方里写错模板名，点了没反应）。"""
    text = (TOOLS / 'catalog_template.html').read_text(encoding='utf-8')
    block = re.search(r'const RECIPES = (\{.*?\});', text, re.S)
    if not block:
        return set()
    data = json.loads(block.group(1))
    return {stem for items in data.values() for _name, stems, _desc in items for stem in stems}


def build_page(thumbs: dict[str, dict]) -> str:
    template = (TOOLS / 'catalog_template.html').read_text(encoding='utf-8')
    style_of = {name: (color, tint) for name, color, tint in GROUPS}

    scenes = ''.join(
        f'<button class="scene" data-scene="{scene}">{scene}<span class="n">{n}</span></button>\n'
        for scene, n in sorted(scene_counts(CARDS).items(), key=lambda kv: (-kv[1], kv[0])))
    scenes += '<button class="scene" data-scene="">全部</button>'

    sections = []
    for group, color, tint in GROUPS:
        rows = [c for c in CARDS if c[2] == group]
        blocks = [card_html(stem, title, color, tint, sc, kw, thumbs.get(stem, {}))
                  for stem, title, _g, sc, kw in rows]
        sections.append(
            f'<section class="group">\n'
            f'    <h2 style="--c:{color}">{group}<span class="count">{len(rows)} 种</span></h2>\n'
            f'    <div class="grid">\n' + '\n'.join(blocks) + '\n    </div>\n  </section>')

    snips = {stem: data_snippet(stem) for stem, *_ in CARDS}
    return (template
            .replace('{{VERSION}}', VERSION)
            .replace('{{COUNT}}', str(len(CARDS)))
            .replace('{{SCENES}}', scenes)
            .replace('{{CARDS}}', '\n'.join(sections))
            .replace('{{SNIPS}}', json.dumps(snips, ensure_ascii=False)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='生成离线图型目录 docs/map.html')
    ap.add_argument('--out', default=str(CATALOG), help='输出路径（默认 docs/map.html）')
    ap.add_argument('--check', action='store_true', help='只校验页面是否落后于模板')
    ap.add_argument('--no-thumbs', action='store_true', help='不渲染，复用当前页面里的缩略图')
    ap.add_argument('--only', help='只重渲染这些模板（逗号分隔），其余复用已有缩略图')
    ap.add_argument('--width', type=int, default=680, help='缩略图宽度（默认 680）')
    ap.add_argument('--quality', type=int, default=78, help='JPEG 质量（默认 78）')
    args = ap.parse_args(argv)

    names, meta_stems = set(template_names()), [stem for stem, *_ in CARDS]
    missing = sorted(names - set(meta_stems))
    extra = sorted(set(meta_stems) - names)
    dupes = sorted({s for s in meta_stems if meta_stems.count(s) > 1})
    if missing or extra or dupes:
        if dupes:
            print(f'[ERROR] tools/catalog_meta.py 有重复条目：{dupes}')
        if missing:
            print(f'[ERROR] tools/catalog_meta.py 缺元数据：{missing}')
        if extra:
            print(f'[ERROR] tools/catalog_meta.py 有已删除的模板：{extra}')
        return 1
    unknown_group = sorted({c[2] for c in CARDS} - {g for g, _c, _t in GROUPS})
    if unknown_group:
        print(f'[ERROR] 这些分组不在 GROUPS 里：{unknown_group}')
        return 1
    bad_recipe = sorted(recipe_stems() - names)
    if bad_recipe:
        print(f'[ERROR] tools/catalog_template.html 的多图配方引用了不存在的模板：{bad_recipe}')
        return 1

    if args.check:
        # 用页面里已有的缩略图把整页重算一遍，再与磁盘上的比字节：
        # 这样数据字典正文、展示名、分组、场景、版本号等任何漂移都能抓到，
        # 而不只是"卡片数量对不对"。
        if not CATALOG.exists():
            print('[ERROR] docs/map.html 不存在，先跑 python tools/build_catalog.py')
            return 1
        current = CATALOG.read_text(encoding='utf-8')
        thumbs = {stem: dict(t) for stem, t in existing_thumbs().items()}
        no_thumb = [stem for stem, *_ in CARDS if not thumbs.get(stem, {}).get('blue')]
        if no_thumb:
            print(f'[ERROR] 页面缺这些模板的缩略图：{no_thumb[:8]}；'
                  f'跑 python tools/build_catalog.py 重建（需 Edge/Chrome）')
            return 1
        rebuilt = build_page(thumbs)
        if rebuilt == current:
            print('✓ 离线目录与模板一致')
            return 0
        old_lines, new_lines = current.splitlines(), rebuilt.splitlines()
        where = next((i for i, (a, b) in enumerate(zip(old_lines, new_lines)) if a != b),
                     min(len(old_lines), len(new_lines)))
        print(f'[ERROR] 离线目录落后：第 {where + 1} 行起不一致'
              f'（页面 {len(old_lines)} 行 / 重算 {len(new_lines)} 行）')
        print(f'        修复：python tools/build_catalog.py（需 Edge/Chrome）')
        return 1

    if args.only:
        to_render = [s.strip() for s in args.only.split(',') if s.strip()]
        bad = [s for s in to_render if s not in names]
        if bad:
            print(f'[ERROR] 未知模板：{bad}')
            return 1
    elif args.no_thumbs:
        to_render = []
    else:
        to_render = [stem for stem, *_ in CARDS]

    thumbs: dict[str, dict] = {stem: dict(t) for stem, t in existing_thumbs().items()}
    if to_render:
        work = Path(tempfile.mkdtemp(prefix='catalog-'))
        try:
            print(f'渲染 {len(to_render)} 个模板 × {len(THEMES)} 主题…')
            thumbs.update(render_thumbs(to_render, work, args.width, args.quality))
        finally:
            shutil.rmtree(work, ignore_errors=True)
        mimes = {t.get('mime') for t in thumbs.values() if t}
        if len(mimes) > 1:
            print(f'[WARN] 缩略图混用了 {sorted(mimes)}；装 Pillow（pip install pillow）可统一成 JPEG'
                  f'（页面按卡片各自记 mime，混用也能正常显示）')

    missing_thumbs = [stem for stem, *_ in CARDS if not thumbs.get(stem, {}).get('blue')]
    if missing_thumbs:
        print(f'[ERROR] 这些模板没有缩略图，先跑一次不带 --only/--no-thumbs 的生成：'
              f'{missing_thumbs}')
        return 1

    page = build_page({stem: thumbs.get(stem, {}) for stem, *_ in CARDS})
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8')
    try:
        shown = out.resolve().relative_to(ROOT)
    except ValueError:                     # --out 指向仓库外
        shown = out.resolve()
    print(f'✓ {shown}  {len(CARDS)} 个模板 · {out.stat().st_size // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main())
