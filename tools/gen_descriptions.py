#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 plugin/lib/templates.js 里的 DESCRIPTIONS 表。

描述是策展内容，和离线目录的展示名一起放在 `tools/catalog_meta.py` 的 `DESC` 里；
插件侧那张表由本脚本写出来，避免"加一个模板要在两处各写一遍中文描述"。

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
from catalog_meta import CARDS, DESC  # noqa: E402

BLOCK_RE = re.compile(r'(const DESCRIPTIONS = \{)(.*?)(\n\};)', re.S)


def render_block() -> str:
    """按 CARDS 的顺序输出描述行（不含 banner，保证可重入）。"""
    missing = [stem for stem, *_ in CARDS if stem not in DESC]
    extra = [stem for stem in DESC if stem not in {c[0] for c in CARDS}]
    if missing or extra:
        raise SystemExit(f'catalog_meta.DESC 与 CARDS 不一致：缺 {missing}，多 {extra}')
    rows = '\n'.join(f"  {stem}: '{DESC[stem]}'," for stem, *_ in CARDS)
    return f'const DESCRIPTIONS = {{\n{rows}\n}};'


def transform(text: str) -> str:
    """先摘掉旧 banner 再替换整块，最后把 banner 放回去 —— 这样反复跑结果不变。"""
    body = re.sub(r'^' + re.escape(BANNER) + r'\n', '', text, flags=re.M)
    rebuilt = BLOCK_RE.sub(lambda _m: render_block(), body, count=1)
    return rebuilt.replace('const DESCRIPTIONS = {', BANNER + '\nconst DESCRIPTIONS = {', 1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='生成 plugin/lib/templates.js 的 DESCRIPTIONS')
    ap.add_argument('--check', action='store_true', help='只校验，不写文件')
    args = ap.parse_args(argv)

    text = TARGET.read_text(encoding='utf-8')
    if not BLOCK_RE.search(text):
        print('[ERROR] templates.js 里找不到 DESCRIPTIONS 常量')
        return 1
    updated = transform(text)

    if args.check:
        if updated == text:
            print('✓ DESCRIPTIONS 与 catalog_meta.DESC 一致')
            return 0
        print('[ERROR] plugin/lib/templates.js 的描述表过期：python tools/gen_descriptions.py')
        return 1

    if updated == text:
        print('✓ 已是最新')
        return 0
    TARGET.write_text(updated, encoding='utf-8')
    print(f'✓ 已更新 {TARGET.relative_to(ROOT)}（{len(DESC)} 条描述）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
