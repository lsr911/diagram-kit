#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 skill/ 的脚本与模板同步到 plugin/assets/（插件分发副本），并支持只比较。

为什么要这个脚本：插件要能独立打包，所以 `skill/` 与 `plugin/assets/` 各存一份；
以前靠手工复制，模板加了一半忘了同步就会"命令行能跑、插件里没有"。

用法：
    python tools/sync_assets.py           # 同步（只覆盖 .py / .json，不动生成物）
    python tools/sync_assets.py --check   # 只比较，不写文件；有差异返回 1

`tools/check_registry.py` 复用这里的 `PAIRS` 与 `compare_trees()`，
避免两个门禁各自实现一套"逐字节比对"、然后一绿一红。
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = ('*.py', '*.json')

PAIRS = [
    (ROOT / 'skill' / 'scripts', ROOT / 'plugin' / 'assets' / 'scripts'),
    (ROOT / 'skill' / 'templates', ROOT / 'plugin' / 'assets' / 'templates'),
]


def sources(directory: Path) -> dict[str, Path]:
    """目录里的源文件（按后缀 glob，不 stat 生成出来的 .svg/.png）。"""
    found: dict[str, Path] = {}
    for pattern in PATTERNS:
        for path in directory.glob(pattern):
            if path.is_file():
                found[path.name] = path
    return found


def compare_trees(src: Path, dst: Path) -> tuple[list[str], list[str], list[str]]:
    """返回 (源有分发没有, 分发有源没有, 内容不一致)。"""
    a, b = sources(src), sources(dst)
    missing_in_dst = sorted(set(a) - set(b))
    extra_in_dst = sorted(set(b) - set(a))
    differing = sorted(name for name in set(a) & set(b)
                       if a[name].read_bytes() != b[name].read_bytes())
    return missing_in_dst, extra_in_dst, differing


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='同步 skill/ 到 plugin/assets/')
    ap.add_argument('--check', action='store_true', help='只比较，不写文件')
    args = ap.parse_args(argv)

    problems, changed, checked = 0, [], 0
    for src, dst in PAIRS:
        missing, extra, differing = compare_trees(src, dst)
        checked += len(sources(src))
        for name in extra:
            problems += 1
            print(f'[extra] {dst.relative_to(ROOT)}/{name} 在源目录里没有（模板/脚本已删？）')
        for name in missing + differing:
            changed.append(dst / name)
        if not args.check:
            dst.mkdir(parents=True, exist_ok=True)
            for target in (dst / n for n in missing + differing):
                shutil.copy2(src / target.name, target)

    if args.check:
        if changed:
            print(f'有 {len(changed)} 个文件需要同步：')
            for path in changed:
                print(f'  {path.relative_to(ROOT)}')
            print('跑 python tools/sync_assets.py 修复')
        if problems:
            print(f'另有 {problems} 个文件只存在于分发目录，需要先删掉')
        if not changed and not problems:
            print(f'✓ {checked} 个源文件两棵树一致')
        return 1 if (changed or problems) else 0

    for path in changed:
        print(f'已同步 {path.relative_to(ROOT)}')
    print(f'✓ 完成（检查 {checked} 个源文件，写入 {len(changed)} 个）')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
