# dsh-diagram-kit

A [DSH](https://github.com/deepseek-ai) plugin that turns `diagram-kit` into four agent tools:
render SVG/HTML to 2× PNG, list the 40 built-in templates, run one template, and lint the result.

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

## Templates

40 types across architecture, behaviour, data charts and planning — see
[`lib/templates.js`](lib/templates.js) or the parent repository README.

## Configuration

Set `DSH_DIAGRAM_PYTHON` (or pass `python`) when `python` is not on `PATH`.

## License

MIT
