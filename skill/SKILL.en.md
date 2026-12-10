# diagram-kit — English quick reference

> This is the English companion to [`SKILL.md`](SKILL.md). `SKILL.md` is the
> authoritative, more detailed file (in Chinese); this one covers the decision
> path, the layout rules and the full template list in English.
> **Diagrams are code:** each template is a readable Python file you edit, not a
> config file you fill in.

## 0. When to use this

Reach for a diagram when the question is about **structure or comparison**, and
a sentence would take more than three clauses to explain:

- "how do these services talk to each other" → `c4_context`, `component_dependency`
- "where does this metric come from, and what breaks if I change the table" → `data_lineage`
- "is our latency actually fine" → `box_plot` (a mean hides the tail)
- "how much do we test, and where" → `test_pyramid`
- "what ships in v1" → `story_map`, `wbs`, `gantt`

Do **not** use it for: a single number (`kpi_cards` is the smallest thing here),
data that needs to stay editable by a non-coder (use a spreadsheet), or anything
that must be embedded live in a web page (this renders PNGs for documents).

## 1. Workflow (four steps, always)

1. **Pick the template** from the table in §4 by *what the reader must decide*,
   not by what the data looks like.
2. **Copy it** to your own file or edit the data block at the top. Every template
   documents its data in the docstring ("改哪里" = "what to edit").
3. **Render** and look at the PNG — layout bugs are invisible in the source:
   ```bash
   cd skill
   python templates/rag_pipeline.py --theme blue      # → rag_pipeline.png (2×)
   ```
4. **Lint before you deliver**:
   ```bash
   python scripts/check_svg.py "templates/rag_pipeline*.svg" --strict
   ```
   `0 error / 0 warn` is the bar. `--fix` repairs diagonal connectors and
   out-of-canvas text automatically, then re-checks.

## 2. Layout hard rules

These are rules 0–7 from `SKILL.md` §3, translated. They exist because each one
was learned from a rework.

0. **Size the container from the data, never from the sample.** Any list a reader
   might grow (table rows, cards, bullets, sample keys) must drive the canvas and
   row heights:
   ```python
   MAX_ROWS = max(len(nodes) for _l, nodes in LAYERS)
   CELL_H = HEAD_H + PAD_TOP + (max(len(c[4]) for c in CELLS) - 1) * STEP + PAD_BOTTOM
   H = BLOCK_BOTTOM + CALLOUT_H + FOOTNOTE_ROOM
   ```
   A hard-coded height fails two ways: content spills past the canvas (the linter
   catches it) or text punches through a card (nothing catches it). If the shape
   is genuinely fixed, raise a `ValueError` when the data no longer fits.
   `python tools/audit_fixed_sizes.py` lists templates that still have this risk.
1. **Text never overflows.** Estimate CJK at 1.0em per character and other
   characters at 0.55em; keep text ≤ box width − 32px. Wrap long strings into
   explicit lines with `text()`; there is no auto-wrap.
2. **Labels never sit on a line.** Put arrow labels 10px above the arrow; stagger
   the y of labels on parallel arrows.
3. **Legends go in empty space** (usually top-right), at least 40px from the
   first element — never on top of a card.
4. **Small segments still need their number.** If a stacked bar segment is
   narrower than 42px, list its value to the side instead of inside.
5. **Step / staircase diagrams:** card width ≤ (canvas − left margin) / steps −
   gap; split text on fixed lines, do not truncate (it cuts words).
6. **Return loops** run along the outer edge of the canvas, not through content.
7. **One template = one `build() -> str`**, and a `__main__` block that renders
   it, so a batch script can re-render everything with one loop.

Focus-colour discipline: **1–2 accent elements per figure**. Semantic colours are
allowed (green = good, orange = risk, red = blocker) but the same colour appears
at most twice; if you need to highlight four things, you have not decided which
one matters. Structural blue means "flow / system", not "important".

## 3. Themes and output

`--theme blue|red|dark` on any template, or `theme=...` through the plugin.
Output is a 2× PNG next to the SVG; SVG is the source of truth in git and PNG is
what you paste into Word / Wiki / a slide.

Dark theme rule: never use raw `#FFFFFF` for a panel — use the `card` token, which
is white in blue/red and `#16233A` in dark. `rect()` normalises legacy literals
for you; hand-written `<rect fill="#FFFFFF">` does not get normalised.

## 4. Template list (63)

<!-- TEMPLATES:BEGIN -->

**Architecture & systems** (16)

| Template | What it shows |
|---|---|
| `arch_layers` — Layered architecture | Layers with cards inside each layer and arrows between them |
| `c4_context` — C4 context | C4 system context (external actors and systems) |
| `c4_container` — C4 container | C4 container (deployable units inside the boundary) |
| `deployment` — Deployment topology | Deployment topology (zones, nodes, traffic paths) |
| `sharding` — Consistent-hashing ring | Consistent-hashing ring (adding a node moves only 1/N) |
| `component_dependency` — Component dependencies | Component dependency graph with call directions |
| `dfd` — Data flow (DFD) | Data flow (entities, processes, stores) |
| `data_lineage` — Data lineage | Data lineage (source to mart to dashboard, with blast radius) |
| `rag_pipeline` — RAG pipeline | RAG / LLM pipeline (offline ingest + online answering, knobs and fallbacks) |
| `event_flow` — Event flow | Event flow between producers, bus and consumers |
| `architecture_delta` — Architecture delta | Architecture before vs after a change |
| `service_blueprint` — Service blueprint | Service blueprint (front stage, back stage, support) |
| `db_schema` — Table schema | Table schema with keys and relations |
| `uml_class` — UML class | UML class diagram (attributes, methods, relations) |
| `api_contract` — API contract | API contract card (request/response, error codes, auth, compatibility) |
| `er_diagram` — ER model | ER model (entities, cardinality, attributes) |

**Behaviour & process** (12)

| Template | What it shows |
|---|---|
| `swimlane` — Swimlane | Swimlane process by role and stage |
| `sequence` — Request sequence | Request sequence with per-step latency |
| `uml_sequence` — UML sequence | UML sequence (participants and messages) |
| `state_machine` — State machine | State machine with explicit transition points |
| `decision_tree` — Decision tree | Decision tree with yes/no branches |
| `flywheel` — Flywheel | Flywheel loop (steps that reinforce each other) |
| `user_journey` — User journey | User journey (stages, feelings, pain points) |
| `kanban` — Kanban board | Kanban board (columns, cards, WIP limits) |
| `flowchart` — Flowchart | Flowchart with decision branches |
| `test_pyramid` — Test pyramid | Test pyramid (layers, case share, run cost, anti-pattern) |
| `agent_loop` — Agent loop | Agent loop (plan, act, observe, evaluate) |
| `ci_pipeline` — CI/CD pipeline | CI/CD pipeline (stages, gates, failure rates) |

**Data & charts** (20)

| Template | What it shows |
|---|---|
| `bars_compare` — Bar comparison | Bar comparison plus a stacked share bar |
| `box_plot` — Latency box plot | Latency box plot (P25-P99 against an SLO line) |
| `grouped_bar` — Grouped bars | Grouped bars comparing several periods |
| `waterfall` — Waterfall | Waterfall (start, contributions, end) |
| `sankey` — Sankey | Sankey (flow volumes between stages) |
| `line_trend` — Trend line | Trend line over time |
| `radar` — Radar | Radar chart across dimensions |
| `radar_baseline` — Radar vs baseline | Radar chart against a baseline |
| `heatmap` — Heatmap matrix | Heatmap matrix (values written into cells) |
| `calendar_heatmap` — Calendar heatmap | Calendar heatmap (one cell per day, a quarter at a glance) |
| `capacity_gauge` — Capacity gauge | Capacity gauge with threshold bands |
| `capacity_plan` — Capacity planning | Capacity planning curve (capacity vs monthly cost, recommended tier) |
| `error_budget` — Error budget burn-down | Error budget burn-down (remaining budget, exhaustion projection) |
| `kpi_cards` — KPI cards | KPI cards with the headline numbers |
| `treemap` — Treemap | Treemap (area equals share) |
| `donut` — Donut | Donut (one hue ramp plus a single focus slice) |
| `funnel` — Funnel | Funnel with conversion at each stage |
| `fishbone` — Fishbone | Fishbone (cause categories and candidate causes) |
| `pareto` — Pareto | Pareto (descending bars with a cumulative line) |
| `slope` — Slope chart | Slope chart (change between two points in time) |

**Planning & decisions** (15)

| Template | What it shows |
|---|---|
| `oncall_roster` — On-call roster | On-call roster (month grid, primary and backup, weekly handover) |
| `timeline` — Timeline | Timeline of milestones |
| `release_timeline` — Release timeline | Release timeline with versions and windows |
| `gantt` — Gantt | Gantt (phases, duration, progress) |
| `matrix_compare` — Comparison matrix | Comparison matrix with symbols coloured automatically |
| `adr_card` — ADR record | ADR record (options, decision, cost, revisit conditions) |
| `raci_matrix` — RACI matrix | RACI matrix (tasks by roles, R/A/C/I coloured) |
| `priority_matrix` — Priority matrix | Priority scatter (impact vs effort) |
| `swot` — SWOT | SWOT (internal/external by helpful/harmful, ending in actions) |
| `risk_matrix` — Risk matrix | Risk matrix (probability vs impact) |
| `tree` — Tree | Classification tree (root, branches, leaves) |
| `wbs` — WBS | WBS (goal, phases, work packages with person-days) |
| `story_map` — Story map | Story map (journey stages by release slices, MVP line) |
| `sipoc` — SIPOC | SIPOC (suppliers, inputs, process, outputs, customers) |
| `org_chart` — Org chart | Org chart (reporting lines, teams, owners) |

<!-- TEMPLATES:END -->

## 5. Verification you can rely on

| Check | Command | Gate |
|---|---|---|
| Accessibility contract, overflow, diagonal connectors, text on line, overlaps, node budget, font fallback, dark-theme fills | `python scripts/check_svg.py "templates/*.svg" --strict` | 0 error / 0 warn |
| Registry consistency (template ↔ plugin copy ↔ catalog ↔ count claims ↔ budget) | `python tools/check_registry.py` | 0 error / 0 warn |
| Generated artifacts are current | `tools/build_catalog.py --check`, `tools/gen_descriptions.py --check`, `tools/build_map_poster.py --check` | exit 0 |

## 6. Language and i18n — what is English today

Be aware of this before shipping a figure to an English-speaking audience:

| Layer | Status |
|---|---|
| Template **names and descriptions** for discovery (`diagram_templates(lang="en")`), this file, `README.md`, the plugin's `locale/en.json` | **English** |
| Diagram **data** (labels you pass in) | any language — UTF-8, and the linter's width estimate handles Latin text |
| Diagram **chrome**: title, subtitle, footnote and the fixed labels inside a template (e.g. "鉴权", "请求体") | **Chinese**, because they are string literals in the template |
| `SKILL.md`, `docs/map.html`, `docs/intro.zh-CN.md` | Chinese |

To get an English figure, edit the three constants at the top of the template
you copied:

```python
# ---- chrome text: edit these three lines to re-label the figure ----
TITLE = 'RAG / LLM pipeline'
SUBTITLE = 'offline ingest and online answering; per-stage knobs and fallbacks'
NOTE = 'Note: sample values; tune to your corpus and SLA. Arrows show flow, not latency.'
```

They are ordinary literals, so changing them cannot move a box. Any remaining
fixed label inside `build()` (things like `鉴权`, `请求体`) is also a plain
string — grep it and translate in place.

## 7. Delivering the figure

Say what it shows and what it does **not** show. A figure that silently drops
the exception path is worse than no figure. The footnote line in every template
exists for exactly this: state the scope, the unit and the source.
