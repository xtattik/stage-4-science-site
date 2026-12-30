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
| `workbooks/` | Source and builder for the printable workbooks (see `workbooks/README.md`) |
| `specs/`, `plans/` | Design spec and implementation plan |
| `tools/`, `tests/` | Image optimiser, the original Canvas-to-Markdown converter, and tests |
| `audit/`, `drafts/` | Syllabus audit, video reviews, image manifest and converter drafts (not published) |
| `mkdocs.yml` | Site configuration and nav |

## Syllabus mapping

Each topic page has a closed "Syllabus mapping" box under its title, for teachers. It lists the Stage 4 points that the page covers, with a link to each section. The boxes are left out of the site search.

To change what a page covers, edit `specs/syllabus-map.yaml` and run `python tools/syllabus_boxes.py`. It rewrites the boxes and the full list in [specs/stage-4-syllabus-map.md](specs/stage-4-syllabus-map.md). The tests check that every link goes to a real section, so renaming a heading that the map uses fails until the map is updated.

## Printable workbooks

There is one workbook for each topic rubric, plus four extension workbooks (circuits, climate, microbes, water cycle). After you change a workbook, a page's key words or a rubric, rebuild:

```powershell
venv\Scripts\python.exe workbooks/build.py          # every workbook
venv\Scripts\python.exe workbooks/build.py cells    # just one
```

It needs Chrome or Edge. Commit the PDFs in `docs/files/workbooks/`, because Cloudflare doesn't build them. The format is in `workbooks/README.md`.

## Adding images, downloads and videos

The pages were first converted from Canvas exports (the `Canvas Imports/` folder, retired on 2026-12-09; it is still in the git history if ever needed). Images and downloads now live only in `docs/`.

**Images.** Put the file in `docs/images/<branch>/<page>/` and use only images you are allowed to publish: your own, public domain or Creative Commons (Wikimedia Commons is the usual source). Add a credit line to every photo that isn't original:

```html
<figure markdown="span">
  ![Alt text describing the picture](../images/biology/cells/onion-cells.jpg)
  <figcaption>Caption.<br><span class="credit">Photo: <a href="COMMONS PAGE URL">Author</a>, <a href="LICENCE URL">CC BY-SA 4.0</a>, via Wikimedia Commons</span></figcaption>
</figure>
```

Wrap several figures in `<div class="figure-row" markdown>` ... `</div>` to show them side by side. Original diagrams are SVG (animated ones use CSS keyframes and respect reduced motion). In dark mode, SVG, PNG and GIF images under `images/biology/` and `images/skills/` get a white card behind them, and images under `images/physics/electrical-circuits/` are colour-inverted, so put coloured physics diagrams in `images/physics/electricity/` instead.

**Downloads.** Put the file in `docs/files/` and link it with `[Name](../files/name.pdf){ download }`.

**Videos.** Use the privacy-enhanced embed and trim to the relevant part with `start`/`end` (seconds):

```html
<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/VIDEO_ID?start=0&amp;end=180&amp;rel=0" title="Title (Channel)" loading="lazy" allowfullscreen></iframe></div>

<p class="video-caption">🎥 <strong>Title</strong> (Channel, 0:00 to 3:00; about 3 min)</p>
```

Record each pick, its syllabus outcome and any watch-outs in `audit/video-review-<branch>.md`.

## Keeping images a sensible size

Wide pictures slow pages down, so PNG and JPEG files are kept to 1000 px wide at most. After adding images, run:

```powershell
venv\Scripts\python.exe -m tools.optimise_images --dry-run   # report only, writes nothing
venv\Scripts\python.exe -m tools.optimise_images             # optimise everything under docs/images
venv\Scripts\python.exe -m tools.optimise_images docs/images/biology/body-systems --max-width 800
```

It shrinks anything wider than `--max-width` (default 1000) keeping the shape, never enlarges, keeps transparency, skips SVGs and animated images, and only replaces a file if the result is smaller. File names and formats stay the same. It needs Pillow, which is in `requirements-dev.txt` only (the site build does not use it).
