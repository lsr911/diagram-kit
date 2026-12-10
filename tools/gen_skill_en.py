#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把模板清单写进 skill/SKILL.en.md 的标记区（英文速查表）。

英文速查表不能手抄：加一个模板就漏一行。这里从 `tools/catalog_meta.py` 生成，
和插件描述表、离线目录用同一份真源。

用法（仓库根）：
    python tools/gen_skill_en.py            # 重写标记区
    python tools/gen_skill_en.py --check    # 只校验是否落后（CI / check_registry 用）
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'skill' / 'SKILL.en.md'
BEGIN = '<!-- TEMPLATES:BEGIN -->'
END = '<!-- TEMPLATES:END -->'

sys.path.insert(0, str(ROOT / 'tools'))
from catalog_meta import CARDS, DESC_EN, GROUPS, TITLE_EN  # noqa: E402

GROUP_EN = {
    '架构与系统': 'Architecture & systems',
    '行为与流程': 'Behaviour & process',
    '数据与图表': 'Data & charts',
    '规划与决策': 'Planning & decisions',
}


def render_block() -> str:
    stems = {c[0] for c in CARDS}
    missing = sorted(stems - set(DESC_EN))
    if missing:
        raise SystemExit(f'catalog_meta.DESC_EN 缺条目：{missing}')

    lines = [BEGIN, '']
    for gname, _colour, _tint in GROUPS:
        members = [c for c in CARDS if c[2] == gname]
        lines.append(f'**{GROUP_EN.get(gname, gname)}** ({len(members)})')
        lines.append('')
        lines.append('| Template | What it shows |')
        lines.append('|---|---|')
        for stem, _title, _group, *_rest in members:
            lines.append(f'| `{stem}` — {TITLE_EN.get(stem, stem)} | {DESC_EN[stem]} |')
        lines.append('')
    lines.append(END)
    return '\n'.join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='生成 SKILL.en.md 的模板清单')
    ap.add_argument('--check', action='store_true', help='只校验，不写文件')
    args = ap.parse_args(argv)

    if not TARGET.exists():
        print(f'[ERROR] 缺少 {TARGET.relative_to(ROOT)}')
        return 1
    text = TARGET.read_text(encoding='utf-8')
    i, j = text.find(BEGIN), text.find(END)
    if i < 0 or j < 0:
        print(f'[ERROR] {TARGET.name} 里找不到 {BEGIN} / {END} 标记')
        return 1

    updated = text[:i] + render_block() + text[j + len(END):]
    if args.check:
        if updated == text:
            print(f'✓ SKILL.en.md 模板清单与 catalog_meta 一致（{len(CARDS)} 个）')
            return 0
        print('[ERROR] skill/SKILL.en.md 模板清单过期：python tools/gen_skill_en.py')
        return 1
    if updated == text:
        print(f'✓ 已是最新（{len(CARDS)} 个）')
        return 0
    TARGET.write_text(updated, encoding='utf-8')
    print(f'✓ 已更新 {TARGET.relative_to(ROOT)}（{len(CARDS)} 个模板）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
