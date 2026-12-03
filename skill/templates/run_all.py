# -*- coding: utf-8 -*-
"""批量渲染所有模板：python run_all.py [--theme blue|red|dark] [--only radar,heatmap] [--check]

渲染完会自动跑 scripts/check_svg.py 质检；有 error 时返回非 0（可用于 CI/门禁）。
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, '..', 'scripts')
PY = sys.executable


def main():
    ap = argparse.ArgumentParser(description='批量渲染 diagram-kit 模板')
    ap.add_argument('--theme', default='blue', choices=['blue', 'red', 'dark'])
    ap.add_argument('--only', help='只跑指定模板，逗号分隔，如 radar,heatmap')
    ap.add_argument('--check', action='store_true', help='渲染后跑质检（默认开启，--no-check 关闭）')
    ap.add_argument('--no-check', dest='check', action='store_false')
    ap.add_argument('--fix', action='store_true', help='质检时自动修复斜线与越界文字')
    ap.add_argument('--report', help='把质检明细写成 markdown（如 check-report.md）')
    ap.set_defaults(check=True)
    args = ap.parse_args()

    names = sorted(n[:-3] for n in os.listdir(HERE)
                   if n.endswith('.py') and n not in ('run_all.py',))
    if args.only:
        wanted = {x.strip() for x in args.only.split(',') if x.strip()}
        names = [n for n in names if n in wanted]

    failed = []
    for name in names:
        cmd = [PY, os.path.join(HERE, f'{name}.py'), '--theme', args.theme]
        proc = subprocess.run(cmd, capture_output=True)
        ok = proc.returncode == 0
        last = (proc.stdout or b'').decode('utf-8', 'replace').strip().splitlines()
        print(f'{"OK  " if ok else "FAIL"} {name:20} {last[-1] if last else ""}')
        if not ok:
            failed.append(name)

    print(f'\n渲染：主题 {args.theme}，{len(names) - len(failed)}/{len(names)} 成功')

    check_rc = 0
    if args.check:
        # 主题后缀必须带上：red/dark 产出 <name>-<theme>.svg，漏了就会去 lint 上一轮遗留的蓝色图
        suffix = '' if args.theme == 'blue' else f'-{args.theme}'
        svgs = [os.path.join(HERE, f'{n}{suffix}.svg') for n in names]
        svgs = [p for p in svgs if os.path.exists(p)]
        if svgs:
            print('\n质检：')
            check_args = [PY, os.path.join(SCRIPTS, 'check_svg.py'), *svgs]
            if args.fix:
                check_args.append('--fix')
            proc = subprocess.run(check_args, capture_output=True)
            out = (proc.stdout or b'').decode('utf-8', 'replace')
            tail = [ln for ln in out.splitlines() if ln.startswith('合计')]
            # 只打印有问题的图，避免刷屏
            block, keep = [], False
            for ln in out.splitlines():
                if ln.startswith('=='):
                    if block and keep:
                        print('\n'.join(block))
                    block, keep = [ln], ('OK' not in ln)
                elif ln.startswith('   '):
                    block.append(ln)
            if block and keep:
                print('\n'.join(block))
            print(tail[0] if tail else out.strip().splitlines()[-1:])
            check_rc = proc.returncode

            if args.report:
                rows, cur = [], None
                for ln in out.splitlines():
                    if ln.startswith('=='):
                        name = ln[3:].split(':')[0].strip()
                        stat = ln.split(':', 1)[1].strip() if ':' in ln else ''
                        cur = {'name': name, 'stat': stat, 'items': []}
                        rows.append(cur)
                    elif ln.startswith('   [') and cur is not None:
                        cur['items'].append(ln.strip())
                with open(args.report, 'w', encoding='utf-8') as f:
                    f.write('# diagram-kit 质检报告\n\n')
                    f.write(f'- 主题：{args.theme}\n- 图数：{len(svgs)}\n')
                    f.write(f'- 结论：{tail[0].strip() if tail else "n/a"}\n\n')
                    f.write('| 文件 | 结果 | 明细 |\n|---|---|---|\n')
                    for r in rows:
                        detail = '<br>'.join(r['items'][:6]) if r['items'] else '—'
                        f.write(f"| {r['name']} | {r['stat']} | {detail} |\n")
                print(f'报告已写入：{args.report}')

    if failed or check_rc:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
