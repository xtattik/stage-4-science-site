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
