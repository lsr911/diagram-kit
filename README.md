# diagram-kit

**Editorial-grade technical diagrams as code — 40 hand-built SVG templates, 3 themes, one command to PNG.**

No Mermaid look. No shadowy gradients. No drag-and-drop. You edit a Python dict, run one command,
and get a 2× PNG that looks like it belongs in a design-conscious deck.

```bash
python templates/arch_layers.py          # → arch_layers.svg + arch_layers.png (2×)
python templates/run_all.py --theme dark # render all 40 + lint them
```

![Diagram catalog](examples/00-map.png)

---

## Why another diagram tool

Mermaid and PlantUML are great for quick sketches, and terrible for the slide that goes to your VP.
Everything is the same weight, the same grey, the same box. This project takes the opposite bet:

- **Layout is hand-tuned per type.** Each of the 40 templates places every box on purpose.
- **One accent, two callouts.** Colour means something: green = good, orange = risk, red = blocked.
- **Labels sit on a white halo** so a connector can pass behind text without making it unreadable.
- **Diagrams are source code.** Diffable, reviewable, regenerable, no binary file drift.

## What you get

| | |
|---|---|
| **40 templates** | architecture, flows, sequence, data charts, planning & decision diagrams — see below |
| **3 themes** | tech blue, vermilion, dark — semantic colours keep their meaning in all three |
| **PNG / SVG output** | 2× device scale by default, CJK-friendly font stack, no external assets |
| **Quality gate** | `check_svg.py` catches missing a11y contract, overflow, diagonal connectors, text-on-line, overlaps, budget, fonts |
| **Auto-fix** | `check_svg.py --fix` converts diagonals to orthogonal paths and pulls stray text back inside the canvas |
| **Clickable catalog** | `docs/map.html` — search, scenario filter, multi-diagram recipes, three-theme thumbnails |
| **Agent-ready** | ships as a Claude-style **skill** and as a **DSH plugin** with 4 tools |

## Install

### As an agent skill

```bash
mkdir -p ~/.claude/skills && cp -r skill ~/.claude/skills/diagram-kit
python ~/.claude/skills/diagram-kit/scripts/check_env.py   # verifies Python + a headless browser
```

Requirements: Python 3.9+, Chrome / Chromium / Edge (headless). On Linux, install `fonts-noto-cjk`.

### As a DSH plugin

```bash
dsh plugin install ./plugin     # or: Plugins → Add plugin → pick this folder
```

It registers four tools: `diagram_render`, `diagram_templates`, `diagram_template`, `diagram_check`.
`diagram_render` runs the linter automatically and returns `check: {errors, warnings, passed}`.

## The 40 templates

**Architecture & systems** — layered architecture · C4 context · deployment topology · component
dependency · data-flow (DFD) · event/message flow · architecture delta · service blueprint ·
database schema · UML class · ER model

**Behaviour & process** — swimlane · request sequence · UML sequence · state machine · decision
tree · flywheel · user journey · kanban

**Data & charts** — bar compare · grouped bar · waterfall · sankey · line trend · radar ·
radar + baseline · heatmap · capacity gauge · KPI cards · treemap · funnel · fishbone

**Planning & decisions** — timeline · release timeline · gantt · comparison matrix · priority
matrix · risk matrix · tree · org chart

## Themes

```bash
python templates/radar.py --theme blue   # default
python templates/radar.py --theme red    # vermilion, for covers & review decks
python templates/radar.py --theme dark   # dark background, for projection
```

![Themes](examples/05-themes.png)

## Quality gate

```bash
python scripts/check_svg.py out/fig1.svg              # 7 rule families, non-zero exit on error
python scripts/check_svg.py out/*.svg --fix           # auto-repair, then re-check
python templates/run_all.py --report report.md        # render 40 + markdown report
```

Rules: accessibility contract (`role="img"`, `<title>`, `<desc>`), content outside the canvas,
diagonal connectors, text sitting on a line, overlapping boxes, node budget (per-template, see
`scripts/_budget.json`), CJK font fallback.

Current state: **40 templates, 0 errors, 0 warnings.**

## Making a new template

```bash
cp templates/bars_compare.py templates/my_chart.py
# edit the data dict, then:
python templates/my_chart.py
python scripts/check_svg.py templates/my_chart.svg
```

Register it in `SKILL.md` (§4.1) and `plugin/lib/templates.js`, so agents can discover it.

## Layout rules worth knowing

- Chinese text ≈ `font-size` px per character; canvas ≤ 1500 px for wiki embedding.
- Orthogonal connectors only; route around boxes with an explicit corridor x/y.
- Every figure needs a footnote (source / unit / scope) — a diagram must be readable on its own.
- Legend ≥ 40 px away from the first element; boxes < 42 px wide list values outside.

## Demo catalog

`docs/map.html` is a single self-contained file (~3 MB, all thumbnails inlined): open it by
double-clicking. It gives you search, scenario filters, multi-diagram recipes, three-theme
previews, and one-click copy of either the generate command or the template's data dict.

## Credits

The design discipline (one accent, deletion over decoration, complexity budget, anti-pattern list)
was inspired by [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (MIT).
That project targets self-contained HTML for browsers; this one targets PNG for documents, so the
renderer, the accessibility layer and the linter are different code.

## License

MIT — see [LICENSE](LICENSE).
