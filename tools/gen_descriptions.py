#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 plugin/lib/templates.js 里的描述表（中英两张）。

描述是策展内容，和离线目录的展示名一起放在 `tools/catalog_meta.py`：
中文在 `DESC` / 卡片标题在 `CARDS`，英文在 `DESC_EN` / `TITLE_EN`。
插件侧的表由本脚本写出来，避免"加一个模板要在两处各写一遍描述"。

用法：
    python tools/gen_descriptions.py          # 写回 templates.js
    python tools/gen_descriptions.py --check  # 只校验是否一致（CI / check_registry 用）
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'plugin' / 'lib' / 'templates.js'
BANNER = '// 本表由 tools/gen_descriptions.py 从 tools/catalog_meta.py 生成，不要手改。'

sys.path.insert(0, str(ROOT / 'tools'))
from catalog_meta import CARDS, DESC, DESC_EN, TITLE_EN  # noqa: E402

ZH_RE = re.compile(r'(const DESCRIPTIONS = \{)(.*?)(\n\};)', re.S)
EN_RE = re.compile(r'(const DESCRIPTIONS_EN = \{)(.*?)(\n\};)', re.S)
NAME_RE = re.compile(r'(const NAMES_EN = \{)(.*?)(\n\};)', re.S)
ZH_NAME_RE = re.compile(r'(const NAMES = \{)(.*?)(\n\};)', re.S)


def _check_tables() -> None:
    stems = [c[0] for c in CARDS]
    for label, table in (('DESC', DESC), ('DESC_EN', DESC_EN), ('TITLE_EN', TITLE_EN)):
        missing = [s for s in stems if s not in table]
        extra = [s for s in table if s not in set(stems)]
        if missing or extra:
            raise SystemExit(f'catalog_meta.{label} 与 CARDS 不一致：缺 {missing}，多 {extra}')


def render_blocks() -> tuple[str, str, str, str]:
    """按 CARDS 顺序输出三张表（不含 banner，保证可重入）。"""
    _check_tables()
    zh = 'const DESCRIPTIONS = {\n' + '\n'.join(
        f"  {stem}: '{DESC[stem]}'," for stem, *_ in CARDS) + '\n};'
    en = 'const DESCRIPTIONS_EN = {\n' + '\n'.join(
        f"  {stem}: '{DESC_EN[stem]}'," for stem, *_ in CARDS) + '\n};'
    names = 'const NAMES_EN = {\n' + '\n'.join(
        f"  {stem}: '{TITLE_EN[stem]}'," for stem, *_ in CARDS) + '\n};'
    zh_names = 'const NAMES = {\n' + '\n'.join(
        f"  {stem}: '{title}'," for stem, title, *_ in CARDS) + '\n};'
    return zh, en, names, zh_names


def transform(text: str) -> str:
    """先摘掉旧 banner 再替换整块，最后把 banner 放回去 —— 反复跑结果不变。"""
    zh, en, names, zh_names = render_blocks()
    body = re.sub(r'^' + re.escape(BANNER) + r'\n', '', text, flags=re.M)
    body = ZH_RE.sub(lambda _m: zh, body, count=1)
    if EN_RE.search(body):
        body = EN_RE.sub(lambda _m: en, body, count=1)
        body = NAME_RE.sub(lambda _m: names, body, count=1)
        body = ZH_NAME_RE.sub(lambda _m: zh_names, body, count=1)
    else:
        body = ZH_RE.sub(lambda _m: f'{zh}\n\n{zh_names}\n\n{names}\n\n{en}', body, count=1)
    return body.replace('const DESCRIPTIONS = {', BANNER + '\nconst DESCRIPTIONS = {', 1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='生成 plugin/lib/templates.js 的描述表')
    ap.add_argument('--check', action='store_true', help='只校验，不写文件')
    args = ap.parse_args(argv)

    text = TARGET.read_text(encoding='utf-8')
    if not ZH_RE.search(text):
        print('[ERROR] templates.js 里找不到 DESCRIPTIONS 常量')
        return 1
    updated = transform(text)

    if args.check:
        if updated == text:
            print(f'✓ 描述与展示名四张表与 catalog_meta 一致（{len(CARDS)} 条）')
            return 0
        print('[ERROR] plugin/lib/templates.js 的描述表过期：python tools/gen_descriptions.py')
        return 1

    if updated == text:
        print('✓ 已是最新')
        return 0
    TARGET.write_text(updated, encoding='utf-8')
    print(f'✓ 已更新 {TARGET.relative_to(ROOT)}（{len(CARDS)} 条，中英各一份）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
