# Generated — do not edit by hand

Everything under `assets/` is a **copy** of `skill/` at the repository root:

| here | source |
|---|---|
| `assets/scripts/` | `skill/scripts/` |
| `assets/templates/` | `skill/templates/` |

Edit the files in `skill/`, then sync:

```bash
python tools/sync_assets.py          # copy skill/ -> plugin/assets/
python tools/sync_assets.py --check  # verify, exit 1 on drift
```

Or from this folder: `npm run build:assets` / `npm run check:assets`.

## Why keep a committed copy at all

`dsh plugin install ./plugin` installs **this folder**, so the Python files have to
exist here at install time — the plugin cannot reach outside its own directory.
A generated-on-install copy would break exactly the simple case (clone → install)
that this project advertises, so the copy stays in git and CI keeps it honest:
`tools/check_registry.py` and the `registry` CI job both run
`sync_assets.py --check`, and `prepack` re-syncs before any tarball is built.

If you are looking at a file here and wondering where to change it: change
`skill/…` instead. Anything edited here is reverted by the next sync.
