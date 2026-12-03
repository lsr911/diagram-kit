#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""校验 diagram-kit 的"到处注册"是否一致 —— 新增/删除模板后必跑。

模板在 5 个地方出现，以前靠人肉同步，于是出现过"目录里 40 张卡、数据字典只有 39 个"的漂移：

1. `skill/templates/*.py`                 模板本体（唯一的真源）
2. `plugin/assets/templates/*.py`         插件分发的副本（必须逐字节一致）
3. `plugin/lib/templates.js`              DESCRIPTIONS 描述表
4. `skill/SKILL.md`                       人/Agent 看的速度查表
5. `docs/map.html`                        离线目录（生成物，这里只做落后提示）
另外还要检查 `scripts/_budget.json` 的键，以及各 README/DETAIL 里写的模板数量。

用法：
    python tools/check_registry.py            # 有 error 返回 1
    python tools/check_registry.py --strict   # warn 也算失败（发布前用）
    python tools/check_registry.py --quiet    # 只打印问题
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_assets import PAIRS, compare_trees, sources  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SKILL_SCRIPTS, ASSETS_SCRIPTS = PAIRS[0]
TPL, ASSETS_TPL = PAIRS[1]

# (相对路径, 正则) —— 正则第 1 个分组必须是"模板数量"，且要等于实际数量
# 注意：这是文档文案的"事实清单"，新增带数字的文案时要把它登记进来（否则它会漏检）。
COUNT_CLAIMS = [
    ('README.md', r'(\d+) hand-built diagram templates'),
    ('README.md', r'one of \*\*(\d+) templates\*\*'),
    ('README.md', r'## The (\d+) templates'),
    ('README.md', r'(\d+) templates, 0 errors'),
    ('README.md', r'render (\d+) \+ quality report'),
    ('README.zh-CN.md', r'(\d+) 个手写图模板'),
    ('README.zh-CN.md', r'\*\*(\d+) 个模板\*\*'),
    ('README.zh-CN.md', r'## (\d+) 个模板'),
    ('README.zh-CN.md', r'(\d+) 个模板，0 error'),
    ('docs/intro.zh-CN.md', r'(\d+) 个手写 SVG 模板'),
    ('docs/intro.zh-CN.md', r'(\d+) 个手写模板'),
    ('docs/intro.zh-CN.md', r'(\d+) 种图'),
    ('skill/SKILL.md', r'(\d+) 个可直接跑的模板'),
    ('skill/SKILL.md', r'模板总数 (\d+) 个'),
    ('skill/SKILL.md', r'批量：(\d+) 个模板全出深色版'),
    ('skill/README.md', r'（(\d+) 个，按需选）'),
    ('plugin/README.md', r'the (\d+) built-in templates'),
    ('plugin/README.md', r'(\d+) types across'),
    ('plugin/docs/DETAIL.md', r'内置的 (\d+) 个模板'),
    ('plugin/docs/DETAIL.md', r'共 (\d+) 种'),
    ('CONTRIBUTING.md', r'used by all (\d+) templates'),
    ('.github/ISSUE_TEMPLATE/config.yml', r'about: (\d+) 个图型'),
    ('.github/ISSUE_TEMPLATE/diagram-request.yml', r'速查表（(\d+) 个图型）'),
    ('plugin/locale/zh.json', r'内置 (\d+) 个'),
    ('plugin/locale/en.json', r'run (\d+) bundled'),
]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warns: list[str] = []
        self.lines: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warns.append(msg)

    def ok(self, msg: str) -> None:
        self.lines.append(f'[ok]   {msg}')


def template_names() -> list[str]:
    return sorted(p.stem for p in TPL.glob('*.py') if p.stem != 'run_all')


def compare_dirs(src: Path, dst: Path, label: str, rep: Report) -> None:
    """两侧源文件（.py/.json）必须逐字节一致，且分发目录不许有源目录没有的文件。"""
    missing, extra, differing = compare_trees(src, dst)
    if extra:
        rep.error(f'{label}: 分发目录有源目录没有的文件 {extra}（先补到 skill/ 再同步）')
    if missing:
        rep.error(f'{label}: 有文件没同步到分发目录 {missing}（跑 python tools/sync_assets.py）')
    if differing:
        rep.error(f'{label}: {len(differing)} 个文件内容不一致 {differing}'
                  f'（跑 python tools/sync_assets.py）')
    if not (missing or extra or differing):
        rep.ok(f'{label}: {len(sources(src))} 个源文件逐字节一致')


def check_js_descriptions(names: list[str], rep: Report) -> None:
    path = ROOT / 'plugin' / 'lib' / 'templates.js'
    text = path.read_text(encoding='utf-8')
    block = re.search(r'const DESCRIPTIONS = \{(.*?)\n\};', text, re.S)
    if not block:
        rep.error('plugin/lib/templates.js: 找不到 DESCRIPTIONS 常量')
        return
    keys = set(re.findall(r'^\s{2}([a-z0-9_]+):', block.group(1), re.M))
    missing, extra = sorted(set(names) - keys), sorted(keys - set(names))
    if missing:
        rep.error(f'plugin/lib/templates.js: 缺 {len(missing)} 个描述 {missing}')
    if extra:
        rep.error(f'plugin/lib/templates.js: 多出 {len(extra)} 个无效键 {extra}（模板已删？）')
    if not (missing or extra):
        rep.ok(f'plugin/lib/templates.js: 描述表覆盖 {len(keys)} 个模板')


def check_skill_table(names: list[str], rep: Report) -> None:
    text = (ROOT / 'skill' / 'SKILL.md').read_text(encoding='utf-8')
    listed = set(re.findall(r'`([a-z0-9_]+)\.py`', text))
    missing = sorted(set(names) - listed)
    if missing:
        rep.error(f'skill/SKILL.md: 速查表缺 {len(missing)} 个模板 {missing}')
    else:
        rep.ok(f'skill/SKILL.md: 速查表提到全部 {len(names)} 个模板')


def check_budget(names: list[str], rep: Report) -> None:
    path = SKILL_SCRIPTS / '_budget.json'
    try:
        budget = json.loads(path.read_text(encoding='utf-8'))
    except Exception as exc:  # noqa: BLE001
        rep.error(f'scripts/_budget.json 读不了：{exc}')
        return
    stale = sorted(set(budget) - set(names))
    if stale:
        rep.error(f'scripts/_budget.json: 有已删除模板的预算 {stale}')
    else:
        rep.ok(f'scripts/_budget.json: {len(budget)} 条预算都有对应模板')


def check_counts(names: list[str], rep: Report) -> None:
    expected = len(names)
    bad = 0
    for rel, pattern in COUNT_CLAIMS:
        path = ROOT / rel
        if not path.exists():
            rep.error(f'{rel}: 文件不存在（数量声明无法校验）')
            bad += 1
            continue
        hits = re.findall(pattern, path.read_text(encoding='utf-8'))
        if not hits:
            rep.error(f'{rel}: 找不到数量声明 /{pattern}/（文案改了就同步改这里）')
            bad += 1
            continue
        wrong = [n for n in hits if int(n) != expected]
        if wrong:
            rep.error(f'{rel}: 写着 {wrong[0]}，实际 {expected} 个模板（/{pattern}/）')
            bad += 1
    if not bad:
        rep.ok(f'文档数量声明: {len(COUNT_CLAIMS)} 处全部 = {expected}')


def check_catalog(names: list[str], rep: Report) -> None:
    """docs/map.html 是生成物（内联缩略图，要靠本机 Chrome 才能重建），落后只记 warn。

    PR 里不该因为"没装浏览器"就拦人，所以普通 CI 跑非 strict；
    每周定时任务用 --strict 把这条漂移暴露出来。
    """
    path = ROOT / 'docs' / 'map.html'
    if not path.exists():
        rep.warn('docs/map.html 不存在，跳过离线目录检查')
        return
    text = path.read_text(encoding='utf-8')
    block = re.search(r'const SNIPS = \{(.*?)\};', text, re.S)
    keys = set(re.findall(r'"([a-z0-9_]+)"\s*:', block.group(1))) if block else set()
    missing = sorted(set(names) - keys)
    if missing:
        rep.warn(f'docs/map.html: 离线目录落后，缺 {len(missing)} 个 {missing}；'
                 f'需在装有 Edge/Chrome 的机器上重建（见 CONTRIBUTING.md「Demo material」）')
    else:
        rep.ok(f'docs/map.html: 离线目录覆盖 {len(keys)} 个模板')


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='校验模板注册一致性')
    ap.add_argument('--strict', action='store_true', help='warn 也算失败（CI 用）')
    ap.add_argument('--quiet', action='store_true', help='只打印问题')
    args = ap.parse_args(argv)

    rep = Report()
    names = template_names()
    if not names:
        rep.error('skill/templates 下没有任何模板')
        names = []

    compare_dirs(TPL, ASSETS_TPL, '模板副本 skill/templates ↔ plugin/assets/templates', rep)
    compare_dirs(SKILL_SCRIPTS, ASSETS_SCRIPTS, '脚本副本 skill/scripts ↔ plugin/assets/scripts', rep)
    check_js_descriptions(names, rep)
    check_skill_table(names, rep)
    check_budget(names, rep)
    check_counts(names, rep)
    check_catalog(names, rep)

    if not args.quiet:
        print('== 模板注册一致性 ==')
        print(f'模板数：{len(names)}')
        for line in rep.lines:
            print(line)
    for msg in rep.warns:
        print(f'[warn] {msg}')
    for msg in rep.errors:
        print(f'[ERROR] {msg}')
    print(f'\n合计：{len(rep.errors)} error / {len(rep.warns)} warn')

    if rep.errors:
        return 1
    if args.strict and rep.warns:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
