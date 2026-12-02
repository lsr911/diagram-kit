# -*- coding: utf-8 -*-
"""check_env —— 配图环境自检：浏览器、字体、Python、目录权限。

同事换机器（尤其 Linux）先跑这个：

    python scripts/check_env.py

它会输出：系统信息、找到的浏览器与其版本、将采用的无头模式、中文字体情况、
以及一条可直接复制的"最小渲染命令"，用来确认链路是否通。
"""
from __future__ import annotations

import platform
import re
import shutil
import subprocess
import sys

from render_svg import CANDIDATES, PATH_NAMES, BROWSER_ENVS, browser_version, find_browser, headless_flag

CJK_FONTS = [
    'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', 'Source Han Sans SC',
    'WenQuanYi Micro Hei', 'Noto Sans SC', 'SimHei', 'Droid Sans Fallback',
]


def check_fonts() -> tuple[bool, str]:
    system = platform.system()
    try:
        if system == 'Linux':
            out = subprocess.run(['fc-list'], capture_output=True, timeout=20)
            text = (out.stdout or b'').decode('utf-8', 'replace')
            hits = [f for f in CJK_FONTS if f.lower() in text.lower()]
            return bool(hits), ', '.join(hits) if hits else '未发现中文字体（建议 apt install fonts-noto-cjk）'
        if system == 'Windows':
            out = subprocess.run(
                ['powershell', '-NoProfile', '-Command',
                 r'Add-Type -AssemblyName System.Drawing; '
                 r'(New-Object System.Drawing.Text.InstalledFontCollection).Families | '
                 r'ForEach-Object { $_.Name }'],
                capture_output=True, timeout=30, text=True, errors='replace')
            text = out.stdout or ''
            hits = [f for f in CJK_FONTS if f.lower() in text.lower()]
            return bool(hits), ', '.join(hits) if hits else '未发现中文字体'
        # macOS
        out = subprocess.run(['system_profiler', 'SPFontsDataType'], capture_output=True, timeout=60)
        text = (out.stdout or b'').decode('utf-8', 'replace')
        hits = [f for f in CJK_FONTS if f.lower() in text.lower()]
        return bool(hits), ', '.join(hits) if hits else '未发现中文字体（系统一般自带苹方）'
    except Exception as e:  # pragma: no cover - 环境探测失败不影响主流程
        return False, f'字体探测失败：{e}'


def main() -> int:
    print('== diagram-kit 环境自检 ==')
    print(f'系统      : {platform.system()} {platform.release()} ({platform.machine()})')
    print(f'Python    : {sys.version.split()[0]}  {sys.executable}')

    env_hits = {k: v for k, v in ((k, __import__('os').environ.get(k)) for k in BROWSER_ENVS) if v}
    print(f'环境变量  : {env_hits or "（未设置）"}')

    browser = None
    try:
        browser = find_browser()
        major, raw = browser_version(browser)
        flag = headless_flag(major)
        print(f'浏览器    : {browser}')
        print(f'版本      : {raw or "(读取失败)"}  主版本={major or "?"}')
        print(f'无头模式  : {flag}  ({"新版无头" if flag == "--headless=new" else "旧版无头，兼容 Chrome <109"})')
        if major and major < 90:
            print('提示      : 浏览器较旧，建议升级；若渲染异常可用 --legacy-headless')
    except SystemExit as e:
        print(f'浏览器    : 未找到 —— {e}')

    ok, fonts = check_fonts()
    print(f'中文字体  : {"OK" if ok else "缺失"} —— {fonts}')

    print(f'PATH 候选 : {", ".join(n for n in PATH_NAMES if shutil.which(n)) or "（无）"}')
    print(f'常见路径  : {next((p for p in CANDIDATES if __import__("os").path.exists(p)), "（无）")}')

    if browser:
        print('\n最小验证命令：')
        print(f'  python scripts/render_svg.py --demo')
        print('  看到 OK ... 且图片里中文正常，说明环境可用。')
        print('\n若中文变成方块：Linux 执行  sudo apt install fonts-noto-cjk')
        print('若报 "no usable sandbox"：加环境变量  DSH_DIAGRAM_NO_SANDBOX=1')
        print('若浏览器版本很旧（<109）：已自动使用 --headless，无需处理。')
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main())
