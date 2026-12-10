# -*- coding: utf-8 -*-
"""审计：哪些模板是"固定画布 + 按数据排布"（改数据长度就可能溢出）。

规则来自 SKILL.md 的布局硬规则「容器尺寸必须能由数据推出来」。
这是一个**报告型**工具，不是门禁：模板的示例数据长度是作者选的，
是否该改成推导要看那张图的语义，机器判不了。它做的是把清单摊开，
让"改这份数据前记得重跑渲染 + 严格质检"变成可见的动线。

用法（仓库根）：
    python tools/audit_fixed_sizes.py            # 列出候选
    python tools/audit_fixed_sizes.py --strict   # 有候选就返回 1（发布前自查用）
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / 'skill' / 'templates'

# 数据列表的常见命名（用于判断"内容长度可变"）
DATA_NAMES = (
    'ROWS|ITEMS|CELLS|POINTS|ERRORS|CHANGES|KEYS|NODES|TASKS|LEAVES|STEPS|DATA'
    '|ENTRIES|BARS|SERIES|SEGMENTS|LAYERS|COLUMNS|BRANCHES|OPTIONS|ANNOTATIONS'
    '|BURN|QUOTES|EVENTS|CARDS|CHIPS|PHASES|MILESTONES'
)


def audit() -> list[tuple[str, int, bool]]:
    """返回 [(文件名, 数据循环数, 是否已见推导)] —— 只列有风险的。"""
    out = []
    for f in sorted(TPL.glob('*.py')):
        if f.name in ('run_all.py', '__init__.py'):
            continue
        src = f.read_text(encoding='utf-8')
        fixed = bool(re.search(r'^W, H = \d+, \d+', src, re.M)) or bool(
            re.search(r'^H = \d+$', src, re.M))
        loops = len(re.findall(rf'for .* in (?:enumerate\()?\w*(?:{DATA_NAMES})', src))
        # 已经用 len()/max(len()) 推算尺寸的，说明作者处理过这件事
        derived = bool(re.search(r'max\(len\(|len\([A-Z_]+\)\s*[*+]', src))
        if fixed and loops and not derived:
            out.append((f.name, loops, derived))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='审计固定画布 + 数据驱动的模板')
    ap.add_argument('--strict', action='store_true', help='有候选就返回 1')
    args = ap.parse_args(argv)

    rows = audit()
    if not rows:
        print('[ok]   没有"固定画布 + 按数据排布"的模板')
        return 0

    print('以下模板画布/容器尺寸是写死的，但内容按数据列表排布：')
    print('改动这些模板的数据（增删一项）后，必须重跑：')
    print('    python templates/<name>.py --theme blue')
    print('    python scripts/check_svg.py "templates/<name>*.svg" --strict')
    print()
    for name, loops, _ in rows:
        print(f'  {name:26} 数据循环 {loops} 处')
    print()
    print(f'合计 {len(rows)} 个。让尺寸跟着数据走（见 SKILL.md「布局硬规则」第 0 条）'
          '就不必依赖"记得重跑"。')
    return 1 if args.strict else 0


if __name__ == '__main__':
    raise SystemExit(main())
