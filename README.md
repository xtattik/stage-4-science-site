# Stage 4 Science

A MkDocs Material textbook site for NSW Stage 4 (Years 7-8) science, organised by branch: Skills, Biology, Chemistry, Physics, Earth and Space, plus Resources. Equations are LaTeX rendered by MathJax (with `mhchem` for `\ce{...}`).

## Setup

Python 3.13 (see `.python-version`). From the repo root on Windows:

```powershell
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
```

`requirements.txt` is the build/preview set (also what Cloudflare installs); `requirements-dev.txt` adds converter and test tooling.

## Preview and build

```powershell
venv\Scripts\python.exe -m mkdocs serve          # live preview at http://127.0.0.1:8000
venv\Scripts\python.exe -m mkdocs build --strict # must exit 0 with no warnings
```

## Deployment

The live site is https://stage-4-science-help.xtattik.workers.dev/ (set as `site_url` in `mkdocs.yml`, which gives correct canonical links and a sitemap).

It is a Cloudflare Workers project, `stage-4-science-help`, connected to this GitHub repo. Every push to `main` rebuilds and redeploys it automatically, usually within a couple of minutes:

- Build command: `pip install -r requirements.txt && mkdocs build`
- `wrangler.jsonc` serves the built `site/` folder as static assets.
- Python version: 3.13 (from `.python-version`).

Before pushing, run the strict build and the tests so a broken page never goes live:

```powershell
venv\Scripts\python.exe -m mkdocs build --strict
venv\Scripts\python.exe -m pytest -q
node --test tests/prompt-builder.test.mjs
```

If you add a custom domain in Cloudflare, update `site_url` to match.

## Layout

| Path | Purpose |
|---|---|
| `docs/` | The published site (pages at `docs/<branch>/<slug>.md`) |
| `docs/stylesheets/`, `docs/javascripts/` | Site CSS and MathJax config |
| `Canvas Imports/` | Canvas exports and Nathan's staging folders for images and downloads |
| `specs/`, `plans/` | Design spec and implementation plan |
| `tools/`, `tests/` | Canvas-to-Markdown converter and its tests (added later) |
| `audit/`, `drafts/` | Image manifest and converter drafts (not published) |
| `mkdocs.yml` | Site configuration and nav |

## Adding images and downloads

Canvas pictures are login-gated, so each one is a placeholder comment (`<!-- IMAGE TODO ... -->`) in its page until a copy is supplied. Put the files in `Canvas Imports/images/` (downloads in `Canvas Imports/resources/`). They can sit in any subfolder (`bio/cells/`, `Skills/`, ...). Match a file to its placeholder in either way:

- start the file name with the Canvas file ID listed in `audit/image-manifest.md` (`8256453.png`, `8256453 animal cell.png`), or
- add an entry to `Canvas Imports/images/image-map.json`, which maps the placeholder stem to the file's path inside `Canvas Imports/images/`, using forward slashes:

```json
{
  "images/biology/cells/8256453": "bio/cells/animal-cell-example-1.png"
}
```

A map entry wins over an ID match. Then run:

```powershell
venv\Scripts\python.exe -m tools.canvas2md resolve            # copy files into docs/ and rewrite the placeholders
venv\Scripts\python.exe -m tools.canvas2md resolve --strict   # also exit 1 if any placeholder is left
```

The resolver copies each file to `docs/images/<branch>/<page>/<Canvas ID>.<ext>`, keeps the placeholder's alt text (edit it in the page afterwards if it is empty or poor), never overwrites a file already in `docs/`, and can be re-run safely. A map entry whose file is missing, or a map file that is not valid JSON, is reported as a problem (exit 1 or 2); two placeholders mapped to one file only warns. `docs/` never refers back to `Canvas Imports/`.

## Keeping images a sensible size

Wide pictures slow pages down, so PNG and JPEG files are kept to 1000 px wide at most. After adding images, run:

```powershell
venv\Scripts\python.exe -m tools.optimise_images --dry-run   # report only, writes nothing
venv\Scripts\python.exe -m tools.optimise_images             # optimise everything under docs/images
venv\Scripts\python.exe -m tools.optimise_images docs/images/biology/body-systems --max-width 800
```

It shrinks anything wider than `--max-width` (default 1000) keeping the shape, never enlarges, keeps transparency, skips SVGs and animated images, and only replaces a file if the result is smaller. File names and formats stay the same. It needs Pillow, which is in `requirements-dev.txt` only (the site build does not use it).
