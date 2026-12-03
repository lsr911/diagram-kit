#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 README 用的演示 GIF（需要本机 Edge/Chrome；不联网、不依赖文生图）。

为什么做成脚本：GIF 是"最容易过期"的素材——模板改了、主题改了，手工录的 GIF 就骗人了。
跑一次脚本既能重生成，也能顺带证明渲染链路没坏。

用法：
    python tools/make_demo_gif.py                       # 三主题切换 → examples/theme-switch.gif
    python tools/make_demo_gif.py --mode fix            # --fix 前后对比 → examples/fix-before-after.gif
    python tools/make_demo_gif.py --mode themes --templates radar,sankey --width 1100
    python tools/make_demo_gif.py --dry-run             # 只打印生成计划，不渲染

依赖：
    渲染：本机 Edge / Chrome（render_svg.py 会自动找）
    合成：Pillow（pip install pillow）或 ffmpeg；两个都没有就只生成帧文件夹，自己拿去看
"""
from __future__ import annotations

import argparse
import importlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skill'
SCRIPTS = SKILL / 'scripts'
TEMPLATES = SKILL / 'templates'

BROKEN_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="560">
<rect width="1100" height="560" fill="#FFFFFF"/>
<text x="48" y="64" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="26"
      font-weight="bold" fill="#1F3864">修图前：斜线连接 + 文字压线 + 文字越界</text>
<rect x="80" y="140" width="240" height="96" rx="10" fill="#EAF2FB" stroke="#2E75B6" stroke-width="1.6"/>
<text x="200" y="196" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="16"
      text-anchor="middle" fill="#1F3864">节点 A</text>
<rect x="600" y="300" width="240" height="96" rx="10" fill="#EAF2FB" stroke="#2E75B6" stroke-width="1.6"/>
<text x="720" y="356" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="16"
      text-anchor="middle" fill="#1F3864">节点 B</text>
<line x1="320" y1="188" x2="600" y2="348" stroke="#2E75B6" stroke-width="1.8"/>
<text x="470" y="262" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="13"
      text-anchor="middle" fill="#6B7280">这条线是斜的，标签还压在线上</text>
<text x="940" y="300" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="15"
      fill="#C00000">这段文字已经超出画布右边界被截断</text>
</svg>
'''


def import_render():
    sys.path.insert(0, str(SCRIPTS))
    import render_svg  # noqa: PLC0415

    return render_svg


def frame_template(render_svg, name: str, theme: str, out_png: Path,
                   work: Path) -> Path:
    """跑一个模板的 build() → SVG → PNG（帧产物落在调用方的 work 目录，不污染 templates/）。"""
    sys.path.insert(0, str(TEMPLATES))
    sys.argv = [name, '--theme', theme]
    diagram_lib = importlib.import_module('diagram_lib')
    diagram_lib.use_theme(theme)
    module = importlib.import_module(name)
    # 模板在模块级就把 C[...] 烘焙进常量（SERIES / STYLE / CARD…），
    # 同进程只 import 一次会一直用第一套主题，必须 reload 让模块体重新执行。
    if name in sys.modules:
        module = importlib.reload(module)
    svg = module.build()

    svg_path = work / f'{name}-{theme}.svg'
    svg_path.write_text(svg, encoding='utf-8')
    # 不能把 GIF 目标宽度传给 render()：它只设浏览器视口，SVG 仍按自身宽度画，
    # 1500/1700 宽的模板会被裁掉右边。按 scale=1 原尺寸出图，缩放在 assemble 里做。
    return Path(render_svg.render(str(svg_path), str(out_png), scale=1.0))


def frame_fix(render_svg, out_dir: Path, work: Path) -> list[Path]:
    """把一段"故意画坏"的 SVG 渲染两次：原始 vs check_svg --fix 之后。"""
    raw = work / 'broken.svg'
    raw.write_text(BROKEN_SVG, encoding='utf-8')

    before = Path(render_svg.render(str(raw), str(out_dir / 'fix-1-before.png'), scale=1.0))

    fixed_svg = work / 'broken-fixed.svg'
    shutil.copyfile(raw, fixed_svg)
    subprocess.run([sys.executable, str(SCRIPTS / 'check_svg.py'), str(fixed_svg), '--fix'],
                   check=False)
    after = Path(render_svg.render(str(fixed_svg), str(out_dir / 'fix-2-after.png'), scale=1.0))
    return [before, after]


def assemble(frames: list[Path], out: Path, fps: int, hold: float, width: int,
             work: Path) -> str:
    """用 Pillow 或 ffmpeg 合成 GIF；都没有就保留帧目录并说明怎么装。"""
    try:
        from PIL import Image  # noqa: PLC0415
    except ImportError:
        Image = None

    if Image is not None:
        images = []
        for path in frames:
            img = Image.open(path).convert('RGB')
            if img.width > width:
                img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
            images.append(img.quantize(colors=128, method=Image.MEDIANCUT))
        per = max(1, int(1000 / fps))
        durations = [per] * len(images)
        durations[-1] = int(hold * 1000)
        images[0].save(out, save_all=True, append_images=images[1:], duration=durations,
                       loop=0, optimize=True, disposal=2)
        return f'Pillow → {out}'

    ffmpeg = shutil.which('ffmpeg')
    if ffmpeg:
        seq = work / '_frames'
        seq.mkdir(parents=True, exist_ok=True)
        for i, path in enumerate(frames):
            shutil.copyfile(path, seq / f'{i:04d}.png')
        palette = work / '_palette.png'          # 中间产物只进临时目录，不进 examples/
        subprocess.run([ffmpeg, '-y', '-i', str(seq / '%04d.png'),
                        '-vf', f'fps={fps},scale={width}:-1:flags=lanczos,palettegen', str(palette)],
                       check=True, capture_output=True)
        subprocess.run([ffmpeg, '-y', '-i', str(seq / '%04d.png'), '-i', str(palette),
                        '-lavfi', f'fps={fps},scale={width}:-1:flags=lanczos[x];[x][1:v]paletteuse',
                        '-loop', '0', str(out)], check=True, capture_output=True)
        return f'ffmpeg → {out}'

    print(f'合成依赖都没装，帧保留在 {frames[0].parent}。')
    print('  装一个即可：pip install pillow   或   winget install Gyan.FFmpeg')
    return ''


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='生成 diagram-kit 演示 GIF')
    ap.add_argument('--mode', default='themes', choices=['themes', 'fix'],
                    help='themes=同图换主题切换；fix=--fix 前后对比')
    ap.add_argument('--templates', default='radar',
                    help='themes 模式下要展示的模板，逗号分隔（默认 radar）')
    ap.add_argument('--themes', default='blue,red,dark', help='要轮播的主题')
    ap.add_argument('--out', help='输出 GIF 路径（默认 examples/theme-switch.gif）')
    ap.add_argument('--width', type=int, default=1200, help='输出宽度（像素，默认 1200）')
    ap.add_argument('--fps', type=int, default=12, help='每帧停留的基准帧率')
    ap.add_argument('--hold', type=float, default=1.2, help='最后一帧停留秒数')
    ap.add_argument('--dry-run', action='store_true', help='只打印计划，不渲染')
    args = ap.parse_args(argv)

    names = [n.strip() for n in args.templates.split(',') if n.strip()]
    themes = [t.strip() for t in args.themes.split(',') if t.strip()]
    out = Path(args.out) if args.out else ROOT / 'examples' / (
        'theme-switch.gif' if args.mode == 'themes' else 'fix-before-after.gif')

    plan = ([f'{n} · {t}' for n in names for t in themes] if args.mode == 'themes'
            else ['broken.svg（原始）', 'broken.svg（check_svg --fix 之后）'])
    print(f'模式：{args.mode}；{len(plan)} 帧 → {out}')
    for item in plan:
        print(f'  - {item}')
    if args.dry_run:
        print('（--dry-run：未渲染）')
        return 0

    render_svg = import_render()
    out.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='demo-frames-'))
    frames: list[Path] = []
    kept: list[Path] = []
    try:
        if args.mode == 'themes':
            # 串行是刻意的：模板把主题色烘焙进模块级常量，共享全局 C，线程并行会串色
            for name in names:
                for theme in themes:
                    print(f'render {name} · {theme}')
                    frames.append(frame_template(render_svg, name, theme,
                                                 work / f'{name}-{theme}.png', work))
        else:
            print('render before / after')
            frames = frame_fix(render_svg, work, work)

        done = assemble(frames, out, args.fps, args.hold, args.width, work)
        if done:
            size_kb = out.stat().st_size // 1024
            print(f'{done}  ({size_kb} KB)')
            if size_kb > 2000:
                print('提示：超过 2 MB 的 GIF 建议压一下（gifsicle -O3 --lossy=80）或改录 MP4/WebM。')
        else:
            # 没有合成器时帧目录就是唯一产物，别在 finally 里删掉它
            kept.append(work)
    finally:
        for path in (work,):
            if path not in kept:
                shutil.rmtree(path, ignore_errors=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
