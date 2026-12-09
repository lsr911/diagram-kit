# -*- coding: utf-8 -*-
"""生成「图型地图」竖版海报（examples/00-map.png），数据全部取自 catalog_meta。

海报是给同事看 / 插 Word 的那一份：一屏看清有哪些图、各属哪一类、模板名是什么。
它是**生成物**——加模板后跑一次即可，别手工改图。

用法（仓库根）：
    python tools/build_map_poster.py              # 渲染 PNG + 写 00-map.json
    python tools/build_map_poster.py --check      # 只比对 JSON 与当前模板数，不渲染

`00-map.json` 记录生成时的模板数 / 版本 / 分组指纹，`check_registry.py` 用它对
海报是否落后（只比数字，不依赖 mtime——git 检出会刷新 mtime，不可信）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skill' / 'scripts'))

from catalog_meta import CARDS, GROUPS, VERSION  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'examples'
PNG = EXAMPLES / '00-map.png'
SIDECAR = EXAMPLES / '00-map.json'

COLS = 3
CHIP_W, CHIP_H, GAP = 380, 84, 18
PAD_X, PAD_TOP = 80, 210
GROUP_HEAD = 56
GROUP_GAP = 34


def group_fingerprint() -> str:
    """分组指纹：模板数与各组成员数一变，海报就该重建。"""
    payload = [(g[0], sum(1 for c in CARDS if c[2] == g[0])) for g in GROUPS]
    payload.append(('total', len(CARDS)))
    payload.append(('version', VERSION))
    return hashlib.sha1(json.dumps(payload, ensure_ascii=False).encode()).hexdigest()[:12]


def build_svg() -> str:
    from diagram_lib import C, rect, svg_close, svg_open, text

    width = PAD_X * 2 + COLS * CHIP_W + (COLS - 1) * GAP
    y = PAD_TOP
    blocks = []
    for gname, colour, tint in GROUPS:
        members = [c for c in CARDS if c[2] == gname]
        rows = (len(members) + COLS - 1) // COLS
        colw = CHIP_W

        blocks.append(text(PAD_X, y, gname, 20, colour, 'bold', 'start'))
        blocks.append(text(width - PAD_X, y, f'{len(members)} 个', 14, C['grey'], 'normal', 'end'))
        blocks.append(f'<line x1="{PAD_X}" y1="{y + 14}" x2="{width - PAD_X}" y2="{y + 14}" '
                      f'stroke="{tint}" stroke-width="3"/>\n')
        ry = y + GROUP_HEAD
        for i, card in enumerate(members):
            stem, title = card[0], card[1]
            col, row = i % COLS, i // COLS
            x = PAD_X + col * (colw + GAP)
            cy = ry + row * (CHIP_H + GAP)
            blocks.append(rect(x, cy, CHIP_W, CHIP_H, tint, colour, rx=10, sw=1.2))
            blocks.append(text(x + 18, cy + 34, title, 15, C['dark'], 'bold', 'start'))
            blocks.append(text(x + 18, cy + 60, stem, 11.5, C['grey'], 'normal', 'start'))
        y = ry + rows * (CHIP_H + GAP) + GROUP_GAP

    height = y + 90

    s = svg_open(width, height)
    s += text(PAD_X, 96, 'diagram-kit 图型地图', 34, C['dark'], 'bold', 'start')
    s += text(PAD_X, 132, f'{len(CARDS)} 个手写模板 · {len(GROUPS)} 类场景 · v{VERSION}',
              16, C['grey'], 'normal', 'start')
    s += text(width - PAD_X, 132, 'github.com/lsr911/diagram-kit', 13, C['grey'], 'normal', 'end')
    s += ''.join(blocks)
    s += text(PAD_X, height - 40,
              '说明：本图为生成物，模板增删后跑 python tools/build_map_poster.py 重建；'
              '可点版见 docs/map.html。', 12, C['grey'], 'normal', 'start')
    s += svg_close()
    return s


def main() -> int:
    ap = argparse.ArgumentParser(description='生成图型地图海报')
    ap.add_argument('--check', action='store_true', help='只校验 00-map.json 是否落后')
    args = ap.parse_args()

    want = {'count': len(CARDS), 'version': VERSION, 'fingerprint': group_fingerprint()}

    if args.check:
        if not SIDECAR.exists():
            print(f'[ERROR] 缺少 {SIDECAR.relative_to(ROOT)}，先跑 python tools/build_map_poster.py')
            return 1
        have = json.loads(SIDECAR.read_text(encoding='utf-8'))
        if have != want:
            print(f'[ERROR] examples/00-map.png 已落后：海报 {have} / 当前 {want}')
            print('        修：python tools/build_map_poster.py')
            return 1
        print(f'[ok]   图型地图海报：{want["count"]} 个模板（v{want["version"]}）')
        return 0

    from render_svg import render

    svg_text = build_svg()
    tmp = EXAMPLES / '.00-map.svg'
    tmp.write_text(svg_text, encoding='utf-8')
    try:
        out = render(str(tmp), str(PNG), scale=1.6)
        print(f'OK  {out}')
    finally:
        tmp.unlink(missing_ok=True)
    SIDECAR.write_text(json.dumps(want, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'OK  {SIDECAR.relative_to(ROOT)}  ({want["count"]} 个模板 · v{want["version"]})')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
