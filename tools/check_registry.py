#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""校验 diagram-kit 的"到处注册"是否一致 —— 新增/删除模板后必跑。

模板手工维护 4 处，另 2 处由脚本生成（这里一并核对，防止有人手改生成物）：

| 位置 | 谁维护 |
|---|---|
| `skill/templates/*.py` | 手写（唯一真源） |
| `plugin/assets/templates/*.py` | `tools/sync_assets.py` 复制，必须逐字节一致 |
| `tools/catalog_meta.py`（CARDS + DESC） | 手写（策展信息：展示名/分组/场景/关键词/描述） |
| `skill/SKILL.md` 速查表 | 手写 |
| 文档里的模板数量（README / DETAIL / locale / issue 表单…） | 手写 |
| `plugin/lib/templates.js` 的 DESCRIPTIONS | `tools/gen_descriptions.py` 生成 |
| `docs/map.html` 离线目录 | `tools/build_catalog.py` 生成 |

另外还要检查 `scripts/_budget.json` 的键都有对应模板。

用法：
    python tools/check_registry.py            # 有 error 返回 1
    python tools/check_registry.py --strict   # warn 也算失败（发布前用）
    python tools/check_registry.py --quiet    # 只打印问题
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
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
    ('README.md', r'which of the (\d+) types fits'),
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
    """插件描述表由 tools/gen_descriptions.py 从 catalog_meta.DESC 生成，这里核对没被手改。"""
    try:
        import gen_descriptions as gd  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001
        rep.error(f'import tools/gen_descriptions.py 失败：{exc}')
        return
    path = gd.TARGET
    if not path.exists():
        rep.error('plugin/lib/templates.js 不存在')
        return
    text = path.read_text(encoding='utf-8')
    try:
        expected = gd.transform(text)
    except SystemExit as exc:              # DESC 与 CARDS 对不上
        rep.error(f'tools/catalog_meta.py 的 DESC 与 CARDS 不一致：{exc}')
        return
    if expected != text:
        rep.error('plugin/lib/templates.js 的描述表过期：python tools/gen_descriptions.py')
        return
    rep.ok(f'plugin/lib/templates.js: {len(names)} 条描述由 catalog_meta 生成')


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
    """docs/map.html 是生成物（内联缩略图），用 build_catalog.py --check 比对。

    重建需要本机 Edge/Chrome，所以这里只报 warn：PR 不该因为"没装浏览器"被拦，
    但会明确给出可执行的修复命令。每周定时任务会把它当失败跑一次。
    """
    script = ROOT / 'tools' / 'build_catalog.py'
    if not script.exists():
        rep.warn('tools/build_catalog.py 不存在，跳过离线目录检查')
        return
    env = dict(os.environ, PYTHONIOENCODING='utf-8')   # Windows 管道默认 cp1252，中文会炸
    try:
        proc = subprocess.run([sys.executable, str(script), '--check'],
                              capture_output=True, text=True, encoding='utf-8',
                              errors='replace', env=env)
    except OSError as exc:
        rep.warn(f'离线目录检查没跑起来：{exc}')
        return
    out = (proc.stdout or '') + (proc.stderr or '')
    if proc.returncode == 0:
        rep.ok('docs/map.html: 离线目录与模板一致')
        return
    detail = ' '.join(line.strip() for line in out.splitlines() if line.strip())
    # 元数据缺项 / 重复 / 多余属于"注册漏了"，跟目录过期是两件事，修复命令也不同
    if any(key in detail for key in ('catalog_meta.py 缺', '重复条目', '已删除的模板', '分组不在')):
        rep.error(f'tools/catalog_meta.py 与模板不一致：{detail[:260]}'
                  f'  修复：在 catalog_meta.py 里补/删条目后跑 python tools/build_catalog.py')
        return
    rep.warn(f'docs/map.html 落后：{detail[:260]}'
             f'  修复：python tools/build_catalog.py（需 Edge/Chrome）')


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
