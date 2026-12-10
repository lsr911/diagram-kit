# Contributing

Thanks for helping! Most contributions are one of two things: **a new diagram type** or **a fix to
an existing one**. Both go through the same gate.

## Setup

```bash
git clone https://github.com/lsr911/diagram-kit.git
cd diagram-kit
python skill/scripts/check_env.py     # Python + Edge/Chrome + CJK fonts
python tools/check_registry.py        # registries must agree before you start
```

No third-party Python packages are required. Rendering uses the Edge/Chrome already on your machine.

## Adding a diagram type

1. **Copy the closest template** in `skill/templates/` and change its data dict. Every template is
   `build() -> str`; the data lives at the top of the file.
2. **Render and look at it** (in `skill/`) — `cd skill && python templates/your_type.py --theme dark`.
   Fix overflow, labels on lines, or arrows crossing boxes; usually 1–3 rounds.
3. **Make it pass the gate** (still in `skill/` for the lint, then back at the repo root):
   ```bash
   cd skill
   python scripts/check_svg.py templates/your_type.svg --strict     # 0 error / 0 warn
   cd ..
   python tools/sync_assets.py                                      # copy to plugin/assets/
   python tools/check_registry.py                                   # all registries in sync
   ```
4. **Register it in the same commit** (repo root) — `check_registry.py` fails loudly if you forget:
   - `skill/templates/your_type.py` (source of truth) and its copy under `plugin/assets/templates/`
   - `tools/catalog_meta.py` → display name, group, scene tags, search keywords **and the
     plugin description** (`DESC`); the plugin's description table and the catalog are both
     generated from this file
   - `tools/catalog_meta.py` → also `TITLE_EN` and `DESC_EN` (one line each). They are not
     optional: `check_registry.py` fails if the English tables and the templates disagree, and
     they feed `diagram_templates(lang="en")` and the English skill table
   - `skill/SKILL.md` → the scenario table
   - the two READMEs: add the type to its group line, and bump the count in the first sentence
     (the only places that state a number — everything else says "all templates")

   > **Don't write the template count into other docs.** `docs/intro.zh-CN.md`, the plugin
   > README/DETAIL, the locale files and the issue forms deliberately say "50+" or "all
   > templates", so adding a template never turns into a repo-wide search-and-replace.
5. **Regenerate the two generated artifacts** (repo root):
   ```bash
   python tools/gen_descriptions.py     # plugin/lib/templates.js
   python tools/build_catalog.py        # docs/map.html (needs Edge/Chrome; --only your_type is faster)
python tools/build_map_poster.py     # examples/00-map.png poster (also needs a browser)
   ```
   `--check` on either script tells you whether it is stale without writing anything.
6. **Demo material (optional but welcome)**:
   ```bash
   python tools/make_demo_gif.py --mode themes --templates radar,bars_compare
   ```
   Keep GIFs under ~2 MB; prefer a static PNG for a single chart.

### Size from the data, not from the sample

Before you pick a canvas height or a card height, ask what happens when someone
adds one row to your data list:

- canvas height, row height and band height must be computed from `len()` /
  `max(len())`, not typed in - otherwise the fifth bullet or the fifth error code
  falls off the page;
- if the shape really is fixed (radar axes, a hash ring), raise a clear
  `ValueError` when the data no longer fits instead of quietly drawing it wrong.

This is rule 0 in `skill/SKILL.md`; it came from four separate reworks (SWOT,
ADR, story map, API contract). `python tools/audit_fixed_sizes.py` lists the
templates that are still fixed-canvas with data-driven content.

### House rules (they are what makes the output look designed)

| Rule | Why |
|---|---|
| One accent colour, at most two emphasis elements | if everything is highlighted, nothing is |
| ≤ 9 boxes (≤ 12 for genuinely complex diagrams) | more than that and it stops being readable |
| Connectors orthogonal, labels get a background | this is what the linter enforces |
| Every figure has a footnote: scope / source / unit | the chart must survive leaving its page |
| Colours come from `C[...]` tokens, never literals | literals break the dark theme |

## Changing a shared primitive

`skill/scripts/diagram_lib.py` and `check_svg.py` are used by every template, so after editing run:

```bash
cd skill
for theme in blue red dark; do python templates/run_all.py --theme $theme; done
python scripts/check_svg.py templates/*.svg --strict
cd ..
python tools/sync_assets.py && python tools/check_registry.py
```

## Two copies of the Python side (`skill/` and `plugin/assets/`)

`plugin/assets/` is a committed copy of `skill/`. It is **deliberate**, not an
oversight:

- `dsh plugin install ./plugin` installs that folder on its own, so the Python
  scripts and templates have to be inside it at install time. A copy generated
  during install would break clone → install (the path the README advertises)
  and would make installing depend on npm lifecycle scripts running.
- The cost is small and bounded: ~72 text files, ~0.28 MB. Nothing binary is
  duplicated.
- Drift is prevented, not hoped for: `tools/sync_assets.py --check` runs in the
  `registry` CI job on **both** Linux and Windows, and `plugin/package.json` runs
  the same sync as `prepack`, so a tarball is never stale.

So: edit `skill/…`, then `python tools/sync_assets.py`. Never hand-edit
`plugin/assets/` — the next sync reverts it.

## Pull requests

- One diagram type (or one concern) per PR — easier to review, easier to revert.
- Fill in the PR template checklist; CI runs the same commands.
- Generated files (`*.svg`, `*.png` next to templates) must not be committed. `examples/` is the
  only place for media.

## 中文补充

- 图型速查表在 `skill/SKILL.md`；`docs/map.html` 是离线目录、`examples/00-map.png` 是竖版海报，
  两者都是生成物（`python tools/build_catalog.py` / `python tools/build_map_poster.py` 重建）。
- 提交前跑这一组即可（先 `cd skill` 渲染与质检，再回仓库根跑门禁与生成）：
  ```bash
  cd skill
  python templates/run_all.py --theme dark
  python scripts/check_svg.py "templates/*.svg" --strict
  cd ..
  python tools/sync_assets.py
  python tools/gen_descriptions.py
  python tools/build_catalog.py
  python tools/build_map_poster.py
  python tools/check_registry.py
  ```
  `check_svg.py` 会自己展开通配符，所以 PowerShell / bash 下写法一致。
- 新增模板时**不要手改** `plugin/lib/templates.js`（文件头有"不要手改"横幅）和 `docs/map.html`，
  它们由上面的生成命令写出。
- 新图型请一个 PR 只放一个，并在 PR 描述里贴一张出图效果。
