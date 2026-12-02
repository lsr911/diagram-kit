# -*- coding: utf-8 -*-
"""render_svg —— 把 SVG/HTML 渲染成 2x PNG（无头 Edge/Chrome，跨 Windows/macOS/Linux）。

用法：
    python render_svg.py input.svg                       # 输出同名 .png
    python render_svg.py input.svg -o fig.png --scale 2
    python render_svg.py input.svg --width 1600 --height 900
    python render_svg.py --demo                          # 生成示例图，自检环境
    python render_svg.py input.svg --browser /snap/bin/chromium
    python render_svg.py input.svg --legacy-headless     # 强制旧版无头模式

兼容性（重要）：
* Chrome/Edge 109+ 用 `--headless=new`；更老的版本自动退回 `--headless`；
* 新版失败时会自动用旧模式重试一次；
* Linux 上自动加 `--disable-dev-shm-usage`；以 root 运行时自动加 `--no-sandbox`
  （也可用环境变量 DSH_DIAGRAM_NO_SANDBOX=1 显式打开）；
* 浏览器可按优先级发现：环境变量 → 显式参数 → 常见安装路径 → PATH 里的命令名。
"""
from __future__ import annotations

import argparse
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile

# ---------- 浏览器发现 ----------
BROWSER_ENVS = (
    'DSH_DIAGRAM_BROWSER',
    'CHROME_PATH',
    'GOOGLE_CHROME_SHIM',
    'PUPPETEER_EXECUTABLE_PATH',
)

CANDIDATES = [
    # Windows
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe'),
    os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe'),
    # macOS
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    # Linux：发行版包 / snap / flatpak / 手动安装
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    '/usr/bin/microsoft-edge',
    '/usr/bin/microsoft-edge-stable',
    '/snap/bin/chromium',
    '/snap/bin/google-chrome',
    '/var/lib/flatpak/exports/bin/com.google.Chrome',
    '/opt/google/chrome/chrome',
    '/usr/lib/chromium/chromium',
    '/usr/lib/chromium-browser/chromium-browser',
]

PATH_NAMES = (
    'google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser',
    'chrome', 'microsoft-edge', 'microsoft-edge-stable', 'msedge',
)

HTML_TPL = ('<!doctype html><html><head><meta charset="utf-8">'
            '<style>html,body{{margin:0;padding:0;background:#fff}}'
            'svg{{display:block}}</style></head><body>{body}</body></html>')


def find_browser(explicit: str | None = None) -> str:
    """按优先级找一个可用的 Chromium 内核浏览器，返回可执行文件路径。"""
    for env_name in BROWSER_ENVS:
        value = os.environ.get(env_name)
        if value and os.path.exists(value):
            return value

    if explicit:
        if os.path.exists(explicit):
            return explicit
        found = shutil.which(explicit)
        if found:
            return found
        raise SystemExit(f'指定的浏览器不存在: {explicit}')

    for path in CANDIDATES:
        if path and os.path.exists(path):
            return path

    for name in PATH_NAMES:
        found = shutil.which(name)
        if found:
            return found

    raise SystemExit(
        '未找到 Chrome/Chromium/Edge。请安装其一，或用 --browser 指定路径，'
        '或设置环境变量 DSH_DIAGRAM_BROWSER。已尝试: '
        + ', '.join(CANDIDATES[:6]) + ' ... 以及 PATH 中的 ' + ', '.join(PATH_NAMES)
    )


def browser_version(exe: str) -> tuple[int, str]:
    """读取主版本号（失败返回 (0, '')，调用方按最保守策略处理）。"""
    try:
        out = subprocess.run([exe, '--version'], capture_output=True, timeout=20)
        raw = (out.stdout or out.stderr or b'').decode('utf-8', 'replace').strip()
    except Exception:
        return 0, ''
    m = re.search(r'(\d+)\.\d+', raw)
    return (int(m.group(1)), raw) if m else (0, raw)


def headless_flag(major: int, force_legacy: bool = False) -> str:
    """109+ 使用新版无头；更老的版本用旧版无头（旧版没有 --headless=new）。"""
    if force_legacy:
        return '--headless'
    return '--headless=new' if major >= 109 else '--headless'


def extra_flags() -> list[str]:
    """容器/CI 与 Linux 上常见的补丁参数。"""
    flags = ['--no-first-run', '--no-default-browser-check', '--disable-extensions']
    if platform.system() == 'Linux':
        flags.append('--disable-dev-shm-usage')
        is_root = hasattr(os, 'geteuid') and os.geteuid() == 0
        if is_root or os.environ.get('DSH_DIAGRAM_NO_SANDBOX') == '1':
            flags.append('--no-sandbox')
    if os.environ.get('DSH_DIAGRAM_NO_SANDBOX') == '1' and '--no-sandbox' not in flags:
        flags.append('--no-sandbox')
    return flags


def svg_size(svg: str) -> tuple[int, int]:
    w = re.search(r'<svg[^>]*\bwidth="([\d.]+)"', svg)
    h = re.search(r'<svg[^>]*\bheight="([\d.]+)"', svg)
    if not w or not h:
        raise SystemExit('无法从 SVG 读取 width/height，请用 --width/--height 指定')
    return int(float(w.group(1))), int(float(h.group(1)))


def _run_shot(exe: str, flag: str, width: int, height: int, scale: float,
              out_png: str, html_path: str, profile_dir: str) -> tuple[bool, str]:
    cmd = [
        exe, flag, '--disable-gpu', '--hide-scrollbars',
        '--allow-file-access-from-files',
        f'--user-data-dir={profile_dir}',   # 独立 profile，避免被已有实例接管
        *extra_flags(),
        f'--window-size={width},{height}',
        f'--force-device-scale-factor={scale}',
        f'--screenshot={out_png}',
        'file:///' + html_path.replace('\\', '/'),
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=180)
    if os.path.exists(out_png) and os.path.getsize(out_png) > 0:
        return True, ''
    err = (proc.stderr or proc.stdout or b'').decode('utf-8', 'replace')
    return False, err[-500:]


def render(src: str, out_png: str | None = None, width: int | None = None,
           height: int | None = None, scale: float = 2.0,
           browser: str | None = None, keep_html: bool = False,
           legacy_headless: bool = False, a11y: bool = True,
           title: str | None = None, desc: str | None = None) -> str:
    if not os.path.exists(src):
        raise SystemExit(f'输入文件不存在: {src}')
    with open(src, encoding='utf-8') as f:
        body = f.read()

    if body.lstrip().lower().startswith('<!doctype') or '<html' in body[:200].lower():
        html = body
        w, h = width, height
        if not w or not h:
            raise SystemExit('HTML 输入必须提供 --width/--height')
    else:
        if a11y:
            from svg_a11y import ensure_a11y
            slug = os.path.splitext(os.path.basename(src))[0]
            body = ensure_a11y(body, title=title, desc=desc, slug=slug)
            with open(src, 'w', encoding='utf-8') as f:
                f.write(body)
        w, h = svg_size(body)
        w = width or w
        h = height or h
        html = HTML_TPL.format(body=body)

    out_png = os.path.abspath(out_png or os.path.splitext(src)[0] + '.png')

    tmp_dir = tempfile.mkdtemp(prefix='diagram-kit-')
    html_path = os.path.join(tmp_dir, 'render.html')
    profile_dir = os.path.join(tmp_dir, 'profile')
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)

    exe = find_browser(browser)
    major, raw_version = browser_version(exe)
    flag = headless_flag(major, legacy_headless)

    ok, err = _run_shot(exe, flag, w, h, scale, out_png, html_path, profile_dir)
    if not ok and flag == '--headless=new':
        # 有些构建/容器里新版无头不可用，退回旧版再试一次
        ok, err = _run_shot(exe, '--headless', w, h, scale, out_png, html_path, profile_dir)
        if ok:
            flag = '--headless(回退)'

    if not ok:
        raise SystemExit(
            f'渲染失败（{os.path.basename(exe)} {raw_version or ""} {flag}）:\n{err}'
        )

    if not keep_html:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    size_kb = os.path.getsize(out_png) // 1024
    print(f'OK  {out_png}  ({w}x{h} @{scale}x, {size_kb} KB, {os.path.basename(exe)} '
          f'{major or "?"} {flag})')
    return out_png


DEMO_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420" viewBox="0 0 900 420">
<rect width="900" height="420" fill="#FFFFFF"/>
<text x="40" y="52" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="22" fill="#1F3864" font-weight="bold">render_svg 自检</text>
<rect x="40" y="100" width="240" height="90" rx="10" fill="#EAF2FB" stroke="#2E75B6" stroke-width="1.6"/>
<text x="160" y="152" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="16" fill="#1F3864" font-weight="bold" text-anchor="middle">左卡片</text>
<line x1="290" y1="145" x2="360" y2="145" stroke="#2E75B6" stroke-width="2"/>
<rect x="370" y="100" width="240" height="90" rx="10" fill="#EAF2FB" stroke="#2E75B6" stroke-width="1.6"/>
<text x="490" y="152" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="16" fill="#1F3864" font-weight="bold" text-anchor="middle">中间卡片</text>
<text x="40" y="380" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="13" fill="#6B7280">能看到卡片与中文，说明渲染链路正常（Linux 若中文变方块，安装 fonts-noto-cjk）</text>
</svg>'''


def main(argv=None):
    ap = argparse.ArgumentParser(description='SVG/HTML → PNG（无头 Chrome/Chromium/Edge）')
    ap.add_argument('input', nargs='?', help='输入 .svg 或 .html')
    ap.add_argument('-o', '--output', help='输出 PNG 路径（默认同名 .png）')
    ap.add_argument('--width', type=int)
    ap.add_argument('--height', type=int)
    ap.add_argument('--scale', type=float, default=2.0)
    ap.add_argument('--browser', help='浏览器可执行文件路径（也可用 DSH_DIAGRAM_BROWSER 环境变量）')
    ap.add_argument('--legacy-headless', action='store_true', help='强制旧版 --headless（老浏览器）')
    ap.add_argument('--keep-html', action='store_true', help='保留中间 HTML 便于调试')
    ap.add_argument('--title', help='图的标题（写入 SVG <title>，无障碍与分享卡片用）')
    ap.add_argument('--desc', help='一句话描述（写入 SVG <desc>）')
    ap.add_argument('--no-a11y', action='store_true', help='不自动补无障碍契约')
    ap.add_argument('--demo', action='store_true', help='生成示例 SVG 并渲染，自检环境')
    args = ap.parse_args(argv)

    if args.demo:
        tmp = os.path.join(os.getcwd(), '_diagram_kit_demo.svg')
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(DEMO_SVG)
        render(tmp, os.path.join(os.getcwd(), '_diagram_kit_demo.png'),
               scale=args.scale, browser=args.browser,
               legacy_headless=args.legacy_headless)
        return 0

    if not args.input:
        ap.print_help()
        return 1
    render(args.input, args.output, args.width, args.height,
           args.scale, args.browser, args.keep_html, args.legacy_headless,
           a11y=not args.no_a11y, title=args.title, desc=args.desc)
    return 0


if __name__ == '__main__':
    sys.exit(main())
