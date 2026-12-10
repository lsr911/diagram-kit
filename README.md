# diagram-kit

[English](README.md) | [简体中文](README.zh-CN.md)

**Say it in your agent, get the diagram.** 63 hand-built diagram templates that an AI agent can
drive directly — architecture, flows, sequence, charts, planning — exported as clean 2× PNG.

> You: “画一张 RAG 链路图：离线入库和在线问答分开，标上每步的参数和兜底。”
> Agent: *calls* `diagram_template(rag_pipeline)` → `rag_pipeline.png (1700×700 @2x)`
>        → *runs* `check_svg --strict` → `0 error / 0 warn`

![Ask for a diagram, get a diagram](examples/diagram-demo.gif)

Two lanes, one parameter + one fallback per stage — and the linter checked it before it was handed over:

![RAG pipeline](examples/06-rag-pipeline.png)

## What you can ask for

| Say something like | You get |
|---|---|
| “画一张问答系统的技术架构图，深色主题” | C4 context / layered architecture / deployment topology |
| “把这份评测结果画成对比图，突出提升幅度” | bar compare + score-structure, waterfall contribution |
| “帮我做一页汇报方案 PPT 的图：现状、改造、排期” | architecture delta → gantt → risk matrix (a recipe) |
| “质量问题是从哪来的，画个根因分析” | fishbone, decision tree, sankey |
| “这次迁移影响哪些服务” | component dependency, architecture delta |
| “画一张 RAG 链路图：离线入库、在线问答分开” | RAG pipeline — per-stage parameters + fallbacks |
| “项目启动，把 WBS、RACI、SIPOC 都画了” | WBS (person-days) · RACI matrix · SIPOC |
| “一屏看这一个季度的问题分布” | calendar heatmap |
| “这次上线要过哪些门禁、卡在哪” | CI/CD pipeline with failure rates |
| “讲讲 Agent 的一轮在干什么” | agent loop (ReAct) with a hard budget |

Under the hood the agent picks one of the bundled templates, fills a data dict, renders SVG → 2× PNG,
and lints the result before handing it back.

## Language: English discovery, Chinese chrome

A quick honest map of what is translated, so you know what you are getting:

| Layer | Language |
|---|---|
| This README, `skill/SKILL.en.md`, `docs/intro.en.md`, plugin tool descriptions (`diagram_templates(lang="en")`), every template's name/keywords in `tools/catalog_meta.py` | **English** |
| Diagram **data** — the dict you fill in | any language (UTF-8) |
| Diagram **chrome** — the title, subtitle, footnote and fixed labels inside a template (e.g. `鉴权`, `请求体`) | **Chinese** (string literals in the template) |
| `SKILL.md`, `docs/map.html`, `docs/intro.zh-CN.md` | Chinese |

So: you can describe the figure you want in English, the agent can pick the
right template, and your English data renders correctly. For an English
title/footnote, edit the three constants at the top of the template you copied —
`TITLE`, `SUBTITLE`, `NOTE`. They are plain strings, so nothing moves:

```python
TITLE = 'RAG / LLM pipeline'
SUBTITLE = 'offline ingest and online answering'
NOTE = 'Note: sample values; tune to your corpus and SLA.'
```

Full comparison in [`skill/SKILL.en.md`](skill/SKILL.en.md) §6.

## Three ways to use it

**1. As a skill (Claude / Codex / any agent that reads `SKILL.md`)**

```bash
git clone https://github.com/lsr911/diagram-kit.git
cp -r diagram-kit/skill ~/.claude/skills/diagram-kit
python ~/.claude/skills/diagram-kit/scripts/check_env.py
```

Then just ask. The skill knows which type fits which question, what the layout rules are,
and how to verify the output.

**2. As a DSH plugin** — four tools: `diagram_render`, `diagram_templates`, `diagram_template`,
`diagram_check`; rendering runs the linter automatically (`fail_on_error: true` makes it a gate).

```bash
dsh plugin install ./diagram-kit/plugin
```

**3. Straight from the command line**

```bash
python templates/c4_context.py --theme dark     # → c4_context-dark.png (2×)
python templates/run_all.py --report report.md  # render all + quality report
```

## The templates

**Architecture** — layered · C4 context · C4 container · deployment · sharding ring · component dependency · DFD · data lineage · event flow · RAG pipeline ·
architecture delta · service blueprint · DB schema · UML class · ER model · API contract

![Layered architecture](examples/01-architecture.png)

**Behaviour** — swimlane · request sequence · UML sequence · flowchart · CI/CD pipeline · agent loop · test pyramid · state machine ·
decision tree · flywheel · user journey · kanban

![Flywheel](examples/03-flywheel.png)

**Data** — bar compare · grouped bar · box plot · waterfall · pareto · sankey · slope · line trend · radar ·
radar+baseline · heatmap · calendar heatmap · capacity gauge · capacity plan · error budget · KPI cards · treemap · donut · funnel · fishbone

![Sankey](examples/02-sankey.png)

One cell per day, a quarter at a glance:

![Calendar heatmap](examples/08-calendar-heatmap.png)

**Planning** — timeline · release timeline · gantt · on-call roster · comparison matrix · ADR · RACI matrix · SWOT · priority matrix ·
risk matrix · WBS · SIPOC · story map · tree · org chart

![Architecture delta](examples/04-architecture-delta.png)

Goal → phase → work package, with person-days:

![WBS](examples/07-wbs.png)

Browse them in `docs/map.html` (offline single file: search, three-theme thumbnails, one-click copy
of each data dict). It is a generated artifact — `python tools/build_catalog.py` rebuilds it
(`--check` only reports whether it is stale).

![Diagram map](examples/00-map.png)

## 3 themes, one parameter

```bash
python templates/radar.py --theme blue   # default
python templates/radar.py --theme red    # vermilion — covers & review decks
python templates/radar.py --theme dark   # dark background — projection
```

![Themes](examples/05-themes.png)

Same diagram, three themes — regenerate this clip with `python tools/make_demo_gif.py`:

![Theme switch](examples/theme-switch.gif)

## Quality gate (why the output looks tidy)

```bash
python scripts/check_svg.py out/fig1.svg      # a11y, overflow, diagonals, text-on-line, overlaps, budget, fonts
python scripts/check_svg.py out/*.svg --fix   # auto-repair, then re-check
```

`--fix` turns diagonal connectors into orthogonal ones and pulls overflowing labels back inside the
canvas — the two things that make a hand-made diagram look careless:

![Auto-fix](examples/fix-before-after.gif)

Current state: **all templates, 0 errors, 0 warnings.** Every figure carries a footnote, uses one
accent colour, and routes connectors orthogonally.

The linter also catches theme mistakes — for example a hard-coded `fill="#FFFFFF"` that would turn
into a white patch on the dark canvas:

```text
[warn] 深色底上用了浅色填充 #FFFFFF（面积 15%）—— 改用 C['card'] / C['lighter'] 等主题令牌
```

## Contributing

New diagram types, fixes and demo material all welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
Adding a template means editing it, the SKILL.md table, the doc counts and one curated metadata
file — the plugin description table and the offline catalog are generated from that metadata:

```bash
python tools/check_registry.py     # templates ↔ metadata ↔ SKILL.md ↔ doc counts
python tools/sync_assets.py        # mirror skill/ into plugin/assets/
python tools/gen_descriptions.py   # plugin/lib/templates.js
python tools/build_catalog.py      # docs/map.html (needs Edge/Chrome)
python tools/make_demo_gif.py      # demo GIF (needs Edge/Chrome)
```

## For humans too

Edit the data dict at the top of any template and re-run — no design work needed:

```python
ROWS = [('Query', 71.0, 94.0), ('Docs', 68.4, 88.0), ('Search', 74.2, 95.0)]
```

`docs/map.html` is an offline catalog: search, scenario filters, multi-diagram recipes,
three-theme thumbnails, one-click copy of the command or the data dict.

## Credits

Design discipline (single accent, deletion over decoration, complexity budget, anti-patterns)
inspired by [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (MIT).
That one targets browser HTML; this one targets PNG for documents.

MIT — see [LICENSE](LICENSE).
