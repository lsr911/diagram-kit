# dsh-diagram-kit

A [DSH](https://github.com/deepseek-ai) plugin that turns `diagram-kit` into four agent tools:
render SVG/HTML to 2× PNG, list the built-in templates, run one template, and lint the result.

## Install

```bash
dsh plugin install ./plugin
# or: Plugins → Add plugin → choose this folder
```

Requires Python 3.9+ and a headless Chrome/Chromium/Edge.

## Tools

| Tool | Arguments | Returns |
|---|---|---|
| `diagram_render` | `svg` or `html`, `output`, `width`, `height`, `scale`, `python`, `check`, `fail_on_error` | `{path, width, height, scale, bytes, check}` |
| `diagram_templates` | — | `[{name, description}]` |
| `diagram_template` | `template`, `theme`, `python` | `{template, theme, png}` |
| `diagram_check` | `paths`, `max_nodes`, `strict`, `python` | `{errors, warnings, passed, report}` |

`diagram_render` runs the linter automatically; pass `fail_on_error: true` to make it a hard gate.

## Schema safety

DSH validates tool output schemas against a restricted JSON Schema subset. The rule that bit us:

> **every `type: "object"` node must declare `additionalProperties: true|false` explicitly.**

Miss one and `defineTool()` throws `JsonSchemaError` while the plugin registers its tools, which
surfaces as *"new session fails"* — the plugin takes the whole agent creation down with it.

What this plugin does about it:

- every object schema declares `additionalProperties` (strict `false` for our fixed shapes);
- `check` is `oneOf [null, {…}]`, because the linter can be switched off;
- `diagram_template` declares `log`, which the runtime always returns;
- `apply()` catches registration failures and degrades to "no tools" with a warning instead of
  letting the exception escape — a plugin must never break the host session.

Two checks ship with the plugin:

```bash
node tools/check-schema.mjs   # authoring rules + the exact shapes the tools return
node tools/smoke-tools.mjs    # loads the plugin against a stub SDK; also proves a broken
                              # schema degrades instead of throwing
```

## Templates

All types across architecture, behaviour, data charts and planning — see
[`lib/templates.js`](lib/templates.js) or the parent repository README.

## Language

`diagram_templates` takes an optional `lang`:

- `lang: "en"` → English titles and descriptions (use this when the user writes English);
- default (`zh`) → Chinese titles and descriptions.

Every entry still carries `description_zh`, so an English listing can fall back to the
Chinese text if a translation is missing. The **diagram chrome** (title, footnote, fixed
labels inside a template) stays Chinese regardless — see `skill/SKILL.en.md` §6.

## Bundled Python assets (and why they are duplicated)

`assets/scripts/` and `assets/templates/` are a committed copy of `skill/` at the
repository root. That is deliberate:

- `dsh plugin install ./plugin` installs **this folder**, so the Python files must
  exist here at install time — the plugin cannot read outside its own directory.
  Generating them on install would break clone → install, which is the advertised
  path, and would make installation depend on `npm` lifecycle scripts running.
- The duplication is cheap (72 files, ~0.28 MB of plain text) and is enforced
  rather than trusted: `tools/sync_assets.py --check` runs in CI on Linux and
  Windows and exits non-zero on any drift.

```bash
npm run build:assets    # python ../tools/sync_assets.py
npm run check:assets    # python ../tools/sync_assets.py --check
npm pack                # prepack re-syncs, so a tarball is never stale
```

Never edit `assets/` by hand — see [`assets/README.md`](assets/README.md).

## Configuration

Set `DSH_DIAGRAM_PYTHON` (or pass `python`) when `python` is not on `PATH`.

## License

MIT
