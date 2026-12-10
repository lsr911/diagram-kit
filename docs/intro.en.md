# One-paragraph pitch (copy-paste ready)

> **diagram-kit** — technical diagrams that look designed, written as code.
> 60+ hand-built SVG templates (architecture, process, sequence, data charts,
> planning), three themes, one command to a 2× PNG; a built-in linter for
> accessibility, overflow, diagonal connectors, text-on-line, overlaps and node
> budget — with `--fix` to repair the two most common ones. Data lives in a
> Python dict, so a diagram is source, not a binary: it diffs, it reviews, it
> regenerates. Ships as an agent skill and as a DSH plugin. MIT licensed:
> https://github.com/lsr911/diagram-kit

## 200-word version (mailing list / internal forum)

Writing a design review, the slow part is rarely the thinking — it is making the
diagram look deliberate: uneven strokes, labels sitting on connector lines,
legends dropped on top of boxes, and a redraw every time the numbers change.
diagram-kit turns that into "edit one dict, run one command": 60+ hand-built
templates across architecture, process, sequence, data charts and planning,
three themes from one flag, 2× PNG you can paste into Word, a deck or a wiki.
The linter checks the things reviewers actually complain about — missing
accessible names, content outside the canvas, diagonal connectors, text on
lines, overlapping boxes, too many nodes — and can fix some of them itself.
Because a diagram is a Python file, it diffs, reviews and batch-regenerates.
Install it as a CLI, as an agent skill, or as a DSH plugin. MIT.

## Three-part version (announcement / email)

1. **The problem.** Diagrams are harder to maintain than text: one number changes
   and you redraw, and the style drifts every time.
2. **The approach.** Each diagram type is a Python template — data is a dict,
   layout is code, theme is a parameter — plus a linter that catches the review
   checklist automatically and repairs the common cases.
3. **The result.** 60+ diagram types, three themes, one command per figure, and
   the same data re-themed by changing one argument.

## Usage

```bash
# 1) run a bundled template
git clone https://github.com/lsr911/diagram-kit.git
cd diagram-kit/skill
python templates/arch_layers.py                 # → arch_layers.png (2×)

# 2) switch theme
python templates/bars_compare.py --theme dark   # → bars_compare-dark.png

# 3) render everything and get a quality report
python templates/run_all.py --report report.md

# 4) draw your own: copy a template, edit the dict
cp templates/bars_compare.py templates/my_chart.py
python templates/my_chart.py
python scripts/check_svg.py templates/my_chart.svg
```

## As an agent skill

```bash
cp -r skill ~/.claude/skills/diagram-kit
```

Then just ask: "draw a sequence diagram for the question-answering link, dark
theme". The skill picks the template, renders, lints, and hands back the PNG.
See [`skill/SKILL.en.md`](../skill/SKILL.en.md) for the English decision guide.

## When it fits

- Material that goes into a design doc, a review or a deck, where the figure has
  to look considered;
- Figures whose data changes repeatedly (monthly, per release, per batch) and
  that should regenerate from one edit;
- A team where several people draw diagrams and the style has to stay consistent
  and the structure reviewable.

## When it does not

- Whiteboard sketching — paper or Mermaid is faster;
- Free-form layouts with drag-and-drop precision — use Figma or draw.io.

## A note on language

Discovery metadata (template names, descriptions, this file, `README.md`) and the
plugin's `diagram_templates(lang="en")` are English. The **diagram chrome** —
title, subtitle, footnote and the fixed labels inside a template — is currently
Chinese, because those are string literals in each template. Diagram *data* can be
any language. To deliver an English figure, edit the `frame(...)` and
`footnote(...)` strings at the top of the template you copied; see §6 of
[`skill/SKILL.en.md`](../skill/SKILL.en.md).

## License

MIT. Design discipline inspired by
[cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (MIT).
