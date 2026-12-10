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
| 两个 README 首句里的模板数量 | 手写（其余文档不写死数字） |
| `plugin/lib/templates.js` 的描述/展示名（中英四张表） | `tools/gen_descriptions.py` 生成 |
| `docs/map.html` 离线目录 | `tools/build_catalog.py` 生成 |
| `examples/00-map.png` 图型地图海报 | `tools/build_map_poster.py` 生成 |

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

# (相对路径, 正则) —— 正则第 1 个分组必须是"模板数量"，且要等于实际数量。
#
# 这里只留 2 处：两个 README 的首句。模板数量是"店面广告牌"，值得精确；
# 其余文档一律不写死数字（用"全部模板"/"50+"），这样加模板时不必再追着一堆文案改。
# 新增带精确数字的文案时才登记到这里。
COUNT_CLAIMS = [
    ('README.md', r'(\d+) hand-built diagram templates'),
    ('README.zh-CN.md', r'(\d+) 个手写图模板'),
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


def check_en_metadata(names: list[str], rep: Report) -> None:
    """英文元数据（TITLE_EN / DESC_EN）必须与模板一一对应 —— 否则英文用户会看到空名。"""
    try:
        from catalog_meta import DESC_EN, TITLE_EN
    except ImportError as exc:                      # noqa: BLE001
        rep.warn(f'读不到 catalog_meta 的英文表：{exc}')
        return
    for label, table in (('TITLE_EN', TITLE_EN), ('DESC_EN', DESC_EN)):
        missing = sorted(set(names) - set(table))
        extra = sorted(set(table) - set(names))
        if missing or extra:
            rep.error(f'catalog_meta.{label} 与模板不一致：缺 {missing[:6]}，多 {extra[:6]}'
                      f'  修复：在 catalog_meta.py 补齐英文条目后跑 python tools/gen_descriptions.py')
            return
    rep.ok(f'英文元数据：TITLE_EN / DESC_EN 覆盖全部 {len(names)} 个模板')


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


def check_skill_en(rep: Report) -> None:
    """英文速查表的模板清单由 tools/gen_skill_en.py 生成，这里是它的 --check。"""
    script = ROOT / 'tools' / 'gen_skill_en.py'
    if not script.exists():
        rep.warn('tools/gen_skill_en.py 不存在，跳过英文速查表检查')
        return
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    try:
        proc = subprocess.run([sys.executable, str(script), '--check'],
                              capture_output=True, text=True, encoding='utf-8',
                              errors='replace', env=env)
    except OSError as exc:
        rep.warn(f'英文速查表检查没跑起来：{exc}')
        return
    if proc.returncode == 0:
        rep.ok('skill/SKILL.en.md: 英文模板清单与 catalog_meta 一致')
        return
    detail = ' '.join(line.strip() for line in
                      ((proc.stdout or '') + (proc.stderr or '')).splitlines() if line.strip())
    rep.error(f'{detail[:240]}  修复：python tools/gen_skill_en.py')


def check_poster(rep: Report) -> None:
    """examples/00-map.png 也是生成物，靠 examples/00-map.json 判是否落后。

    只比数字与分组指纹，不比 mtime（git 检出会刷新 mtime，不可信），也就不用
    为了校验去启动浏览器——渲染仍然只在真正重建时发生。
    """
    script = ROOT / 'tools' / 'build_map_poster.py'
    if not script.exists():
        rep.warn('tools/build_map_poster.py 不存在，跳过图型地图海报检查')
        return
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    try:
        proc = subprocess.run([sys.executable, str(script), '--check'],
                              capture_output=True, text=True, encoding='utf-8',
                              errors='replace', env=env)
    except OSError as exc:
        rep.warn(f'图型地图海报检查没跑起来：{exc}')
        return
    if proc.returncode == 0:
        rep.ok('examples/00-map.png: 图型地图海报与模板一致')
        return
    detail = ' '.join(line.strip() for line in
                      ((proc.stdout or '') + (proc.stderr or '')).splitlines() if line.strip())
    rep.warn(f'{detail[:260]}  修复：python tools/build_map_poster.py')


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
    check_en_metadata(names, rep)
    check_skill_table(names, rep)
    check_budget(names, rep)
    check_counts(names, rep)
    check_catalog(names, rep)
    check_poster(rep)
    check_skill_en(rep)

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
