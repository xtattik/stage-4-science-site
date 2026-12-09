# Stage 4 Science Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A branch-organised Stage 4 science "textbook site" (MkDocs Material) built from 19 Canvas HTML exports, deployed to Cloudflare Pages, with a syllabus gap audit at the end.

**Architecture:** A small Python converter (`tools/canvas2md`) turns each Canvas page into a clean draft `.md` in `drafts/`. Each draft is then restructured by hand with Nathan and moved into `docs/<branch>/<slug>.md`. Canvas images become machine-readable TODO comments that a resolver swaps for real images once files exist. The site, theme and prompt builder are adapted from `C:\Code Projects\Senior_Science_Site`.

**Tech Stack:** Python 3.13, MkDocs Material, pymdown-extensions, BeautifulSoup4 + pytest (converter only), vanilla JS + `node --test` (prompt builder), Cloudflare Pages git integration.

**Spec:** `specs/2026-12-06-stage-4-science-site-design.md`

## Global Constraints

- `docs/` is the published site. Everything else (`specs/`, `plans/`, `audit/`, `drafts/`, `tools/`, `tests/`, `Canvas Imports/`) lives outside it.
- Nav tabs, in order: Skills, Biology, Chemistry, Physics, Earth and Space, Resources. No year nesting. Folders are `skills/ biology/ chemistry/ physics/ earth-and-space/ resources/`.
- Pages live at `docs/<branch>/<slug>.md`, so image refs are `../images/<branch>/<slug>/<name>.<ext>`. Downloads live in `docs/files/`.
- No slide decks, practicals, practice questions, "Check Yourself" blocks, syllabus-mapping boxes, or Core/Advanced/Extension tiers.
- Keep external links (YouTube, PhET, games, escape rooms, Google Forms). Drop links to other Canvas pages. Canvas file links become links to `docs/files/`.
- Never hotlink a Canvas URL (`learn.sasc.nsw.edu.au`) in anything under `docs/`.
- Equations are LaTeX rendered by MathJax (kept from the senior site, including `mhchem` for `\ce{...}`): inline `\( ... \)`, display `\[ ... \]` at top level only (display maths nested inside admonitions or tabs renders unreliably, so use inline there). Example: density is `\(\rho = \dfrac{m}{V}\)`. Canvas pages hold equations as plain text (`D = M &divide; V`), so equations are rewritten as LaTeX during restructuring.
- Nathan's working folders: `Canvas Imports/images/` and `Canvas Imports/resources/` are where he drops extracted, converted or redrawn images and his own downloadable files. The resolver copies from them into `docs/images/...` and `docs/files/`, so nothing under `docs/` ever depends on `Canvas Imports/`. Nathan will delete `Canvas Imports/` once everything is done: tests and tools that read it must skip cleanly when it is absent.
- Staged image naming: a file's name starts with the Canvas file ID shown in `audit/image-manifest.md` (`8256450.png`, `8256450-cell.jpg` and `8256450 cell.png` all match). Staged downloads match either the Canvas file ID prefix or the slug of the link text (`Interactive Mr Men Key.xlsx` matches `interactive-mr-men-key`).
- Prompt builder is client-side only; no back end.
- Dependencies match the senior site: `mkdocs-material>=9.7,<10`, `pymdown-extensions>=11,<12`. Converter-only deps live in `requirements-dev.txt`, never in `requirements.txt` (Cloudflare installs that one).
- Python 3.13 venv at `venv/` (gitignored, as is `site/`). Everything else is committed.
- Syllabus text is paraphrased, never quoted at length.
- **Nothing is pushed without Nathan saying so.** Remote `origin` is `https://github.com/xtattik/stage-4-science-site.git`. Nathan does the Cloudflare dashboard step himself.
- Commit messages end with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- Run Python as `venv/Scripts/python.exe`. Never use `$HOME\Desktop` in commands (Desktop is in OneDrive).

## Review Focus

Failure modes the spec implies but a casual test list would miss. Each has a test in the task that owns the code.

1. Image alt text containing `--`, `|`, quotes or newlines must not break the TODO comment or a Markdown table cell (Tasks 2, 3).
2. A Canvas panel with an unrecognised heading must become a `###` section, never be silently dropped. Only "Check Yourself" (with its "Show answers") is dropped (Task 4).
3. Re-running the converter after Nathan has restructured a page must never overwrite `docs/` Markdown (Task 5).
4. Empty `&nbsp;` paragraphs, styled `<span>`s, and `<br>` inside table cells must not produce broken Markdown tables (Task 2).
5. Canvas file links (e.g. the Mr Men key) and non-Canvas images must be reported, not silently turned into dead links or hotlinks (Tasks 3, 5).

## File Structure

| Path | Responsibility |
|---|---|
| `mkdocs.yml`, `requirements.txt`, `requirements-dev.txt`, `.python-version`, `.gitignore`, `README.md` | Site config and tooling |
| `.claude/launch.json` | Dev-server entry for `mkdocs serve` |
| `docs/stylesheets/extra.css` | Misconception admonition, prompt-builder styles, `.video` embed, `.circuit-symbol` |
| `docs/javascripts/mathjax.js` | MathJax config (copied from the senior site) |
| `docs/javascripts/prompt-builder.js` | Prompt builder (Task 12) |
| `Canvas Imports/images/`, `Canvas Imports/resources/` | Nathan's staging folders for images and downloads (resolver copies from them) |
| `docs/_template/page-template.md` | Page-shape reference (excluded from build) |
| `tools/canvas2md/inline.py` | HTML fragment to Markdown (text, lists, tables) |
| `tools/canvas2md/assets.py` | Link classification, image/SVG/iframe handling, `AssetRef` |
| `tools/canvas2md/page.py` | Canvas page structure to a draft (`convert_page`) |
| `tools/canvas2md/resolve.py` | Swap image TODO comments for real images |
| `tools/canvas2md/cli.py`, `__main__.py` | Batch run, manifest, `resolve` subcommand |
| `tests/` | pytest suites and small HTML fixtures; `tests/prompt-builder.test.mjs` |
| `audit/` | `image-manifest.md`, `syllabus-content.md`, `syllabus-gaps.md` |
| `drafts/<branch>/<slug>.md` | Converter output (working files, not published) |

## Shared types (defined in Task 3, used by Tasks 4-5)

```python
@dataclass(frozen=True)
class AssetRef:
    kind: Literal["image", "svg", "file"]
    source: str     # Canvas URL, or "inline-svg"
    path: str       # docs-relative stem or path, e.g. "images/biology/cells/8256450"
    alt: str
    heading: str    # nearest preceding heading text
    page: str       # "biology/cells"

@dataclass
class ConvertResult:
    markdown: str
    assets: list[AssetRef]
    svgs: dict[str, str]    # docs-relative path -> SVG text
    warnings: list[str]
```

---

### Task 1: Scaffold the site

**Files:**
- Create: `.gitignore`, `.python-version` (`3.13`), `requirements.txt`, `requirements-dev.txt` (`beautifulsoup4`, `pytest`), `README.md`, `mkdocs.yml`, `.claude/launch.json`, `docs/index.md`, `docs/<branch>/index.md` for the five branches, `docs/resources/index.md`, `docs/stylesheets/extra.css`, `docs/javascripts/mathjax.js`, `Canvas Imports/images/.gitkeep`, `Canvas Imports/resources/.gitkeep`
- Reference (copy and trim): `C:\Code Projects\Senior_Science_Site\{mkdocs.yml, docs/stylesheets/extra.css, docs/javascripts/mathjax.js, .claude/launch.json, requirements.txt}`

**Interfaces:**
- Produces: a building site; `mkdocs.yml` nav with Home, Skills, Biology, Chemistry, Physics, Earth and Space, Resources, each pointing at its `index.md`.

- [ ] **Step 1: Create the venv and install**

```powershell
& "C:\Users\Nathan\AppData\Local\Programs\Python\Python313\python.exe" -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
```

Expected: install succeeds; `venv\Scripts\python.exe -m mkdocs --version` prints a version.

- [ ] **Step 2: Write `mkdocs.yml`**

`site_name: Stage 4 Science`. Copy the senior theme block (Material, indigo, light/dark toggle, `navigation.tabs`, `navigation.indexes`, search features, `content.tooltips`). Keep markdown extensions `admonition`, `pymdownx.details`, `pymdownx.superfences`, `pymdownx.tabbed`, `attr_list`, `md_in_html`, `tables`, `toc` (permalink), `abbr`, and `pymdownx.arithmatex` with `generic: true`. Drop `snippets` and emoji. `extra_javascript`: `javascripts/mathjax.js` then `https://unpkg.com/mathjax@3/es5/tex-mml-chtml.js` (as the senior site). Copy `mathjax.js` unchanged (mhchem and the `document$` re-typeset hook). `plugins: [search]`. `exclude_docs: _template/`. Leave `site_url` unset until Task 15. Nav lists the seven entries above.

- [ ] **Step 3: Write `docs/stylesheets/extra.css`**

Copy from the senior CSS only: the `misconception` admonition block, the `.psb-*` prompt-builder block, and `.md-typeset table img.circuit-symbol`. Add a `.video` rule (responsive 16:9 wrapper: `position: relative; aspect-ratio: 16/9`, child `iframe` fills it). Drop advanced/extension/depth-study rules.

- [ ] **Step 4: Write stub pages**

`docs/index.md`: one-paragraph welcome plus a link list to the five branches. Each branch `index.md`: a title and one sentence ("Pages coming soon"). `docs/resources/index.md`: title only. `docs/index.md` also holds one throwaway test equation, `\(\rho = \dfrac{m}{V}\)`, removed in Task 6 once the pilot page proves MathJax. `README.md`: what the site is, venv setup, `mkdocs serve`, `mkdocs build --strict`, and a layout table.

- [ ] **Step 5: Build strict**

Run: `venv\Scripts\python.exe -m mkdocs build --strict`
Expected: exit 0, no warnings, `site/index.md`-equivalent HTML exists.

- [ ] **Step 6: Commit**

```bash
git symbolic-ref HEAD refs/heads/main
git add .gitignore .python-version requirements*.txt README.md mkdocs.yml .claude docs "Canvas Imports" specs plans
git commit -m "Scaffold Stage 4 science site"
```

---

### Task 2: Converter: HTML fragment to Markdown

**Files:**
- Create: `tools/__init__.py`, `tools/canvas2md/__init__.py`, `tools/canvas2md/inline.py`, `tests/test_inline.py`

**Interfaces:**
- Produces: `html_to_md(fragment: str, *, heading_offset: int = 0) -> str` (no trailing newline). `heading_offset`: Canvas `<hN>` inside body content maps to `#` × `max(3, min(6, N + heading_offset))`.
- Produces: `md_escape_cell(text: str) -> str` (escapes `|`, collapses newlines to `<br>`).

- [ ] **Step 1: Write failing tests in `tests/test_inline.py`**

Each asserts the exact output string:
- `test_emphasis`: `<p>Hi <strong>big</strong> <em>world</em>.</p>` gives `Hi **big** *world*.`
- `test_nbsp_paragraphs_dropped`: `<p>a</p><p>&nbsp;</p><p>b</p>` gives `a\n\nb`
- `test_lists`: `<ul><li>one</li><li>two</li></ul>` gives `- one\n- two`; `<ol>` gives `1. one\n2. two`; a nested `<ul>` inside an `<li>` is indented 4 spaces.
- `test_table_pipe_in_cell`: header row `A|B`, body cell `2 | 3` gives `| A | B |\n| --- | --- |\n| 1 | 2 \| 3 |`
- `test_br_in_cell_becomes_html_br`: `<td>x<br />y</td>` cell renders `x<br>y`
- `test_br_in_paragraph`: gives `x  \ny`
- `test_styled_span_stripped`: `<span style="color:red">hot</span>` gives `hot`
- `test_sub_sup_kept`: `H<sub>2</sub>O` stays `H<sub>2</sub>O`
- `test_monospace_paragraph_is_code_block`: `<p style="font-family: monospace">●●<br />●●</p>` gives a fenced `text` block with two lines
- `test_heading_offset`: `<h4>T</h4>` gives `### T` at offset -1 and `#### T` at offset 0
- `test_cell_alt_pipe`: `md_escape_cell("a|b\nc") == "a\\|b<br>c"`

- [ ] **Step 2: Run to verify failure**

Run: `venv\Scripts\python.exe -m pytest tests/test_inline.py -v`
Expected: FAIL (module not found).

- [ ] **Step 3: Implement `html_to_md` and `md_escape_cell` in `inline.py`**

Walk a BeautifulSoup tree (`html.parser`). Block elements separated by one blank line. Decode entities (`&ndash;`, `&sup3;`, `&nbsp;`). Unknown tags: recurse into children, emit nothing for the tag itself. `img`, `a`, `svg`, `iframe` are delegated to a hook parameter filled in by Task 3 (default hook: emit text content only), so this task stays self-contained.

- [ ] **Step 4: Run to verify pass**

Run: `venv\Scripts\python.exe -m pytest tests/test_inline.py -v`
Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
git add tools tests
git commit -m "Converter: HTML fragment to Markdown"
```

---

### Task 3: Converter: links, images, SVG, video

**Files:**
- Create: `tools/canvas2md/assets.py`, `tests/test_assets.py`
- Modify: `tools/canvas2md/inline.py` (wire the hook to these functions)

**Interfaces:**
- Consumes: `html_to_md` hook from Task 2.
- Produces: `AssetRef`, `ConvertResult` (see Shared types); `classify_link(href: str) -> Literal["canvas-page", "canvas-file", "external"]`; `render_link(href: str, text: str, ctx: PageContext) -> str`; `render_image(src: str, alt: str, ctx: PageContext) -> str`; `render_svg(svg_markup: str, ctx: PageContext) -> str`; `render_iframe(src: str) -> str`. `PageContext(branch: str, slug: str, docs_dir: Path | None, heading: str)` collects `assets`, `svgs`, `warnings`.

- [ ] **Step 1: Write failing tests in `tests/test_assets.py`**

- `test_classify_link`: `https://learn.sasc.nsw.edu.au/courses/55418/pages/cells` is `canvas-page`; `.../files/8256504?wrap=1` and `.../files/folder/Classification` are `canvas-file`; `https://phet.colorado.edu/en/simulations/build-an-atom`, a `docs.google.com/forms/...` URL and `https://youtu.be/aGDFNZApXXI` are `external`.
- `test_canvas_page_link_becomes_text`: `render_link(<canvas page>, "Cells", ctx) == "Cells"`
- `test_external_link_kept`: gives `[PhET Build an Atom](https://phet.colorado.edu/en/simulations/build-an-atom)`
- `test_canvas_file_link_becomes_todo`: for `.../files/8256504?wrap=1` with text "Interactive Mr Men Key", output is `Interactive Mr Men Key<!-- FILE TODO {"stem": "files/8256504", "text": "Interactive Mr Men Key", "source": "<url>"} -->`; appends `AssetRef(kind="file", path="files/8256504", ...)`; adds one warning naming the URL. A Canvas *folder* link (`.../files/folder/Classification`) has no file id: output is the text only plus a warning "Canvas folder link".
- `test_image_placeholder_comment`: for `https://learn.sasc.nsw.edu.au/courses/55418/files/8256450/preview` and a missing file, output is `<!-- IMAGE TODO {"stem": "images/biology/cells/8256450", "alt": "...", "heading": "..."} -->`, with an `AssetRef(kind="image")`. File-id parsing also works for `/files/8854064/preview` and `/files/8256362/download`.
- `test_image_exists_becomes_markdown`: with `docs_dir/images/biology/cells/8256450.jpg` present, output is `![alt](../images/biology/cells/8256450.jpg)`.
- `test_alt_text_is_safe`: alt `a -- "b" | c\nd` yields a TODO comment that contains no `--` before the closing `-->`, valid JSON, and the Markdown form (when file exists) has no `|` or newline in the alt.
- `test_non_canvas_image_kept_with_warning`: `https://upload.example.org/x.png` gives `![alt](https://upload.example.org/x.png)` and a "hotlinked image" warning.
- `test_inline_svg_extracted`: an `<svg aria-label="Wire symbol">` yields `![Wire symbol](../images/physics/electrical-circuits/wire-symbol.svg)`, stores the verbatim SVG in `ctx.svgs["images/physics/electrical-circuits/wire-symbol.svg"]`; a second SVG with the same label gets `-2`.
- `test_youtube_iframe`: `render_iframe("https://www.youtube.com/embed/T91MS_2fhQ8?si=abc")` returns a `<div class="video">` wrapping an iframe whose `src` keeps the `?si=abc` query.

- [ ] **Step 2: Run to verify failure**

Run: `venv\Scripts\python.exe -m pytest tests/test_assets.py -v`
Expected: FAIL.

- [ ] **Step 3: Implement `assets.py` and wire the hook in `inline.py`**

Host check for Canvas is `learn.sasc.nsw.edu.au`. Alt sanitising: replace `--` with an en dash, newlines with spaces, `|` with `/`. Slugs lowercase, non-alphanumerics to `-`. TODO payload is `json.dumps` with `ensure_ascii=False`.

- [ ] **Step 4: Run to verify pass**

Run: `venv\Scripts\python.exe -m pytest tests -v`
Expected: all PASS (Task 2 tests still pass).

- [ ] **Step 5: Commit**

```bash
git add tools tests
git commit -m "Converter: links, images, SVG and video handling"
```

---

### Task 4: Converter: Canvas page structure

**Files:**
- Create: `tools/canvas2md/page.py`, `tests/fixtures/mini-canvas-page.html`, `tests/test_page.py`

**Interfaces:**
- Consumes: `html_to_md`, `PageContext`, `ConvertResult`.
- Produces: `convert_page(html: str, branch: str, slug: str, docs_dir: Path | None = None) -> ConvertResult`.

Canvas structure to map (confirmed from `Chem/density-page.html`): `header.dp-header` holds the title; the first bordered `dp-content-block` is an intro box ("What's on this page" list plus a "Key idea" paragraph); top-level `dp-panel-group`s under the `dp-tabs-pills` wrapper are the topic tabs (`h3.dp-panel-heading`); inside each tab, nested `dp-panel-group`s are "Prior Learning", content panels, "Key Words", "Common Mix-ups", "Check Yourself" (which itself contains a "Show answers" panel).

- [ ] **Step 1: Write the fixture and failing tests**

`mini-canvas-page.html`: a trimmed copy of that structure with title "Mini Topic", two tabs ("Tab One", "Tab Two"), a Prior Learning panel, a content panel with an `<h4>`, a Canvas image and an external link, an "Extra Stuff" panel, Key Words with two `<strong>Term</strong> &ndash; meaning` items, Common Mix-ups with two ❌/✅ paragraph pairs, and Check Yourself with a nested Show answers panel. Tests:
- `test_title_and_tabs`: output starts `# Mini Topic\n`; contains `## Tab One` and `## Tab Two`.
- `test_intro`: the "Key idea" paragraph survives; the "What's on this page" heading and list and the "Each tab ends with..." paragraph are gone.
- `test_prior_learning_admonition`: contains `!!! info "Before you start"` with the items indented four spaces.
- `test_key_words_table`: contains `### Key words` then `| Term | Meaning |` and `| Mass | how much matter is in an object |`-style rows.
- `test_mixups`: two `!!! misconception "Common mix-up"` blocks, each with `**Wrong idea:**` and `**Actually:**`, emoji and surrounding quotes handled (the ❌/✅ characters are removed).
- `test_unknown_panel_kept`: "Extra Stuff" becomes `### Extra Stuff` with its content.
- `test_check_yourself_dropped`: output contains neither "Check Yourself" nor "Show answers" nor their question text.
- `test_clean_output`: no `dp-`, `style=`, `data-api`, `learn.sasc.nsw.edu.au` anywhere.
- `test_heading_tracking`: the image asset's `heading` is the nearest heading ("Tab One" or the `###` panel title).
- `test_unparseable_mixup_warns`: a Mix-ups paragraph without the ❌/✅ pattern is kept as plain text and adds a warning.
- `test_real_exports_smoke` (parametrised over every `Canvas Imports/*/*-page.html`): `convert_page` runs without exception, the title is non-empty, and `test_clean_output`'s forbidden strings are absent. Skips cleanly (`pytest.skip`, not error) when `Canvas Imports/` does not exist, since Nathan will delete it at the end.
- `test_equation_text_passes_through`: `Density = Mass &divide; Volume` converts to `Density = Mass ÷ Volume` (equations stay plain text in drafts; LaTeX is added during restructuring).

- [ ] **Step 2: Run to verify failure**

Run: `venv\Scripts\python.exe -m pytest tests/test_page.py -v`
Expected: FAIL.

- [ ] **Step 3: Implement `convert_page` in `page.py`**

Panel-title dispatch (case-insensitive, strip emoji): `prior learning` to info admonition; `key words` to table (item pattern `strong - meaning`; non-matching items become a row with an empty term and a warning); `common mix-ups` to misconception blocks; `check yourself` to dropped; anything else to `### Title` with recursive conversion at `heading_offset=0`. Tab-level content uses `heading_offset=-1`. Track the current heading in `ctx.heading`.

- [ ] **Step 4: Run to verify pass**

Run: `venv\Scripts\python.exe -m pytest tests -v`
Expected: all PASS, including the smoke test over all real exports. Fix converter gaps the smoke test finds; do not loosen the assertions.

- [ ] **Step 5: Commit**

```bash
git add tools tests
git commit -m "Converter: Canvas page structure to draft Markdown"
```

---

### Task 5: Converter CLI, manifest and image resolver

**Files:**
- Create: `tools/canvas2md/cli.py`, `tools/canvas2md/__main__.py`, `tools/canvas2md/resolve.py`, `tests/test_cli.py`, `tests/test_resolve.py`

**Interfaces:**
- Consumes: `convert_page`.
- Produces: `python -m tools.canvas2md [--src "Canvas Imports"] [--out drafts] [--docs docs] [--manifest audit/image-manifest.md] [PAGE ...]` (PAGE is `branch/slug`, default all). `python -m tools.canvas2md resolve [--docs docs] [--staging-images "Canvas Imports/images"] [--staging-resources "Canvas Imports/resources"] [--strict]`. `resolve_assets(markdown: str, docs_dir: Path, staging_images: Path | None = None, staging_resources: Path | None = None) -> tuple[str, list[str]]` returns the new Markdown and the stems still unresolved. For an `IMAGE TODO` stem: use `docs_dir/<stem>.<ext>` if it exists, else copy a matching file from `staging_images` (name starts with the Canvas file ID, see Global Constraints) to `docs_dir/<stem>.<ext>`, then emit `![alt](../<stem>.<ext>)`. For a `FILE TODO` stem (`files/<id>`): match in `docs_dir/files/` or copy from `staging_resources` (name starts with the ID, or its slug equals the slug of the link text) to `docs_dir/files/<slugified name>`, then emit `[text](../files/<name>)`, swallowing an identical visible `text` immediately before the comment so the text isn't doubled. A missing staging folder is ignored. Existing docs files are never overwritten.

Branch map: `Bio` to `biology`, `Chem` to `chemistry`, `Earth` to `earth-and-space`, `Physics` to `physics`, `Skills` to `skills`; slug is the filename minus `-page.html`; `Physics/space` is overridden to `earth-and-space/space`; `*-images.html` files are skipped.

- [ ] **Step 1: Write failing tests**

`test_cli.py` (runs the CLI on a temp source tree built from the fixture):
- `test_writes_drafts_not_docs`: the `.md` appears at `drafts/<branch>/<slug>.md` and no `.md` is created or modified under `docs/` (**create a pre-existing `docs/biology/cells.md` with sentinel text and assert it is unchanged**).
- `test_skips_images_variant_and_maps_space`.
- `test_svgs_written_to_docs_images_without_overwrite`: an existing SVG with the same path is left untouched and a warning printed.
- `test_manifest_rows`: `audit/image-manifest.md` has one row per asset: page, path, kind, alt, heading, source, status (`missing`/`present`); alt containing `|` doesn't break the table.
- `test_summary_and_exit_code`: prints counts of pages, images, files, warnings; exit 0.

`test_resolve.py`:
- `test_replaces_todo_when_file_exists` for `.png`, `.jpg`, `.svg`, `.webp` already in `docs/`; result `![alt](../images/b/p/1.jpg)`.
- `test_copies_from_staging_by_id_prefix`: staged `1.png`, `1-cell.jpg` and `1 cell.png` (separately) each get copied to `docs/images/b/p/1.<ext>` and referenced.
- `test_existing_docs_file_not_overwritten`.
- `test_leaves_todo_when_missing_and_reports_stem`; `test_missing_staging_dir_ignored`.
- `test_file_todo_by_id_and_by_slug`: a staged `8256504 Mr Men.xlsx` and a staged `Interactive Mr Men Key.xlsx` both resolve the same FILE TODO into `docs/files/` with link `[Interactive Mr Men Key](../files/<name>)`; preceding identical visible text is swallowed (no doubled text).
- `test_resolve_is_idempotent`: a second run changes nothing.
- `test_strict_exit_code_1_when_remaining`.

- [ ] **Step 2: Run to verify failure**

Run: `venv\Scripts\python.exe -m pytest tests/test_cli.py tests/test_resolve.py -v`
Expected: FAIL.

- [ ] **Step 3: Implement `cli.py`, `__main__.py`, `resolve.py`**

`resolve` rewrites `docs/**/*.md` in place using the JSON payload in each TODO comment and prints the remaining stems grouped by page.

- [ ] **Step 4: Run to verify pass, then run on the real exports**

Run: `venv\Scripts\python.exe -m pytest tests -v` (all PASS), then `venv\Scripts\python.exe -m tools.canvas2md`
Expected: 19 drafts in `drafts/`, the circuits SVGs under `docs/images/physics/electrical-circuits/`, `audit/image-manifest.md` populated. Read the summary's warnings with Nathan's eye: list any Canvas file links, non-Canvas images and unparsed Mix-ups in your report.

- [ ] **Step 5: Commit**

```bash
git add tools tests drafts audit docs/images
git commit -m "Converter CLI, image manifest and resolver; first drafts"
```

---

### Task 6: Pilot page (Density) and page shape

**Files:**
- Create: `docs/chemistry/density.md`, `docs/_template/page-template.md`
- Modify: `mkdocs.yml` (nav), `docs/chemistry/index.md`
- Source: `drafts/chemistry/density.md`

**Interfaces:**
- Produces: the approved page shape that Tasks 7-11 follow (the "Check yourself" and tier blocks are deliberately absent): title and one-paragraph lead with the key idea; "Before you start" admonition; explanation in headed sections ordered for understanding; Key words table; Common mix-ups as misconception admonitions; "Explore more" with source-tagged external links (`🎥 YouTube`, `🖥️ PhET`, `🎮 Game`, `🔓 Escape room`).

- [ ] **Step 1: Restructure the Density draft with Nathan**

Read the draft. Propose a section order that builds understanding (mention that Canvas tab order was What / Calculating / Measuring / Floating, and the "Rearranging the Formula (Challenge)" panel needs a home). Edit `docs/chemistry/density.md`, tightening language for Years 7-8. Show Nathan the text before moving on.

- [ ] **Step 1b: Equations in LaTeX**

Rewrite the plain-text equations (`D = M ÷ V`, worked examples, unit lines) as MathJax: the density formula as a display block at the top level (`\[ \rho = \dfrac{m}{V} \]`), others inline (`\(\rho = \dfrac{m}{V}\)`; units like `\(\text{g/cm}^3\)`); inside admonitions use inline only. Remove the throwaway equation from `docs/index.md`. After the build, in the preview confirm MathJax rendered: `document.querySelectorAll('mjx-container').length > 0` via `javascript_tool`, ρ is visible in a screenshot, and no raw `\(` remains in the page text (also at 375px width and in dark mode). Add the equation convention to the template (Step 2).

- [ ] **Step 2: Write `docs/_template/page-template.md`**

A copy of the approved shape with comments, not in nav (excluded by `exclude_docs`).

- [ ] **Step 3: Add to nav and build**

Add `Density` under Chemistry in `mkdocs.yml`; list it on `docs/chemistry/index.md`. Run: `venv\Scripts\python.exe -m mkdocs build --strict`. Expected: exit 0.

- [ ] **Step 4: Preview**

`preview_start` with `mkdocs-serve`; open `/chemistry/density/` at desktop and 375px width. Check: headings render, tables fit on mobile, misconception boxes styled, dark mode readable. Screenshot for Nathan.

- [ ] **Step 5: Stop for Nathan's review**

Do not start Task 7 until Nathan approves the look and shape. Apply his changes and update the template.

- [ ] **Step 6: Commit**

```bash
git add docs mkdocs.yml
git commit -m "Pilot page: Density, and page template"
```

---

### Tasks 7-11: Branch batches

**Shared procedure (applies to each of Tasks 7-11).** For each page in the branch, in the order Nathan approves:

- [ ] Propose a page order for the branch and get Nathan's OK (one short message).
- [ ] Read `drafts/<branch>/<slug>.md`; restructure into the approved page shape (Task 6). Keep every external link; keep `<!-- IMAGE TODO ... -->` comments where the image belongs, repositioned if the structure moves.
- [ ] Write to `docs/<branch>/<slug>.md`; add to `mkdocs.yml` nav; rewrite `docs/<branch>/index.md` as a short overview listing the pages.
- [ ] Run `venv\Scripts\python.exe -m mkdocs build --strict`. Expected: exit 0.
- [ ] Preview each page; show Nathan; apply changes.
- [ ] Commit: `git commit -m "<Branch>: <page names>"`.

### Task 7: Chemistry (remaining four pages)

States of matter, atoms and elements, mixtures, chemical reactions. Density is done (Task 6). External links to keep: PhET Build an Atom, ptable.com, PhET States of Matter. Apply the shared procedure.

### Task 8: Biology (six pages)

Living things, cells, classification, body systems, plant systems, microbes and disease. Classification keeps the YouTube embed, the dichotomous-key links, both Google Form escape rooms; cells keeps the Sheppard Software and Ask A Biologist links. Canvas file links (Mr Men key) become `docs/files/` links, with a placeholder note until Task 13. Many images stay as TODO comments for Task 13. Apply the shared procedure.

### Task 9: Physics (two pages)

Forces, electrical circuits. Circuits: compare the extracted inline SVGs with `Canvas Imports/circuit-diagrams/` and `lab-diagrams/`; prefer the existing clean sources where they match; give symbol-legend images `{ .circuit-symbol }`. Apply the shared procedure.

### Task 10: Earth and Space (five pages)

Space (moved from Physics), rock cycle, water cycle, climate, biomes. All have external links worth keeping. Apply the shared procedure.

### Task 11: Skills

**Files:** `drafts/skills/science-skills.md` to `docs/skills/*.md`

- [ ] Read the 146KB draft; propose to Nathan a split into several pages (for example scientific method, measuring and equipment, graphs and data, safety) with a page order.
- [ ] Then follow the shared procedure for each resulting page.

---

### Task 12: Prompt builder (Stage 4)

**Files:**
- Create: `docs/javascripts/prompt-builder.js`, `docs/resources/ai-study-prompt-builder/index.md`, `tests/prompt-builder.test.mjs`
- Modify: `mkdocs.yml` (add `extra_javascript` and the nav entry), `docs/resources/index.md`
- Reference: `C:\Code Projects\Senior_Science_Site\docs\javascripts\prompt-builder.js`

**Interfaces:**
- Produces: `COURSES` (one entry, `id: "stage4"`), `CONFIDENCE`, and `buildPrompt(state)` (same state shape as the senior file: `courseId, mode, wholeYear, topics, confidenceId, notes`). Each focus area is `{code: "<branch>/<slug>", name, points: string[]}`, one per topic page from Tasks 6-11, with 2-4 plain-language points drawn from the finished pages (not from the syllabus). Add at file end: `if (typeof module !== "undefined") module.exports = { COURSES, CONFIDENCE, buildPrompt };`
- Modes: `tutor` (Socratic) and `practice` (short quiz with scores out of 1-5 and feedback; no HSC marks, bands or command verbs).

- [ ] **Step 1: Write failing tests in `tests/prompt-builder.test.mjs` (`node:test`)**

- `buildPrompt` for one selected topic includes that topic's points and none from another topic.
- `wholeYear: true` includes every topic.
- Output contains "Stage 4" and "Years 7-8" wording, and does not match `/HSC|Band|data sheet|NESA/i`.
- No topic selected returns `""`.
- Practice mode text asks for questions without showing answers first; tutor mode text asks a diagnostic question first.
- Every focus area has `name` and at least two non-empty `points`.

- [ ] **Step 2: Run to verify failure**

Run: `node --test tests/prompt-builder.test.mjs`
Expected: FAIL.

- [ ] **Step 3: Port and adapt `prompt-builder.js`**

Keep the IIFE, DOM builder and copy-to-clipboard behaviour. Replace the course data, the teacher/context wording (student about 12-14 years old, Australian spelling, plain language, short steps) and both task prompts. Skip the course picker when `COURSES.length === 1`. Remove the "paste in the Stage 6 page" line in favour of "paste in the relevant page from this site".

- [ ] **Step 4: Write the page and wire the nav**

`index.md` mirrors the senior page's shape (what it is, two ways to use it, `<div id="psb-app" class="psb">`, how to use the prompt, honest limitations) in Stage 4 language. Honest limitations include checking your teacher's and school's AI rules.

- [ ] **Step 5: Run tests, build, preview**

Run: `node --test tests/prompt-builder.test.mjs` (PASS) and `venv\Scripts\python.exe -m mkdocs build --strict` (exit 0). Preview `/resources/ai-study-prompt-builder/`: pick a topic, mode and confidence; confirm the prompt updates and Copy works; check the console for errors; check 375px width.

- [ ] **Step 6: Commit**

```bash
git add docs mkdocs.yml tests
git commit -m "AI study prompt builder for Stage 4"
```

---

### Task 13: Images and hosted files

**Files:**
- Modify: `docs/**/*.md` (resolve TODOs), `audit/image-manifest.md`
- Created by the resolver: `docs/images/<branch>/<slug>/*`, `docs/files/*`

Nathan works in `Canvas Imports/images/` and `Canvas Imports/resources/`; this task is mostly run repeatedly as he adds files, not one big hand-over.

- [ ] **Step 1: Regenerate the manifest and share it**

Run: `venv\Scripts\python.exe -m tools.canvas2md resolve` (default staging paths) to list unresolved stems by page, then refresh `audit/image-manifest.md` from the final pages. Give Nathan the list grouped by page with each Canvas file ID and URL, and the naming rule (start the filename with the ID).

- [ ] **Step 2: Nathan supplies or skips**

For each image Nathan either drops a file into `Canvas Imports/images/` named with its ID prefix (original, converted or redrawn), says "skip" (remove the TODO comment, or replace it with a one-line description of the diagram to redraw), or approves fetching it. Fetching via Claude in Chrome uses his Canvas session and is done only batch-by-batch, after he confirms each batch, saving into `Canvas Imports/images/`. Textbook images he marks are never fetched. Repeat Step 3 each time he adds a batch.

- [ ] **Step 3: Resolve a batch**

Run `venv\Scripts\python.exe -m tools.canvas2md resolve`. It copies matched files into `docs/images/...` and `docs/files/` and rewrites the TODO comments. Preview the affected pages. The Mr Men key and his other downloads go in `Canvas Imports/resources/` and resolve the same way.

- [ ] **Step 4: Verify when Nathan says the images are done**

Run: `venv\Scripts\python.exe -m tools.canvas2md resolve --strict`
Expected: exit 0 (no TODOs left). Run `venv\Scripts\python.exe -m mkdocs build --strict` (exit 0). Run a search for `learn.sasc.nsw.edu.au` and `IMAGE TODO` under `docs/` (Grep tool). Expected: no matches.

- [ ] **Step 5: Commit**

```bash
git add docs audit
git commit -m "Images and hosted files"
```

---

### Task 14: Syllabus gap audit

**Files:**
- Create: `audit/syllabus-content.md`, `audit/syllabus-gaps.md`, `tests/test_audit_report.py`
- Modify: `docs/**/*.md` (additions)

**Interfaces:**
- Produces: `audit/syllabus-gaps.md`, a Markdown table with columns `Code | Content point (paraphrased) | Status | Covered at | Note`. `Status` is `covered`, `thin` or `missing`. `Covered at` is `<branch>/<slug>#<heading-anchor>` (empty only when `missing`).

- [ ] **Step 1: Write the failing report test**

`tests/test_audit_report.py`: for every row with `covered` or `thin`, the cited page file exists under `docs/` and contains a heading whose slug matches the anchor; every row has a valid Status; the row count equals the number of content points in `audit/syllabus-content.md`.

- [ ] **Step 2: Confirm and fetch the syllabus**

DECIDED (Nathan, 2026-12-06): audit against the **NESA Science 7-10 (2023) syllabus** (Stage 4 content), at https://curriculum.nsw.edu.au/learning-areas/science/science-7-10-2023/content . Cover everything inside it; covering beyond it is fine. Record its Stage 4 content points in `audit/syllabus-content.md` as code plus a short paraphrase, never verbatim passages. Note the site's pages were written against older Canvas pages (possibly the 2018 syllabus), so expect re-ordering gaps as well as missing points. Extension-level additions go in collapsible `??? extension` boxes (see Task 16).

- [ ] **Step 3: Map every point**

For each content point, search the finished pages and fill one row of `audit/syllabus-gaps.md`.

- [ ] **Step 4: Run the test**

Run: `venv\Scripts\python.exe -m pytest tests/test_audit_report.py -v`
Expected: PASS.

- [ ] **Step 5: Nathan decides**

Present the `thin` and `missing` rows grouped by branch, with a recommended action for each. Nathan chooses what to add.

- [ ] **Step 6: Draft additions**

Write approved additions into the right branch pages in the site's voice; update the rows to `covered`; rerun the audit test and `mkdocs build --strict`.

- [ ] **Step 7: Commit**

```bash
git add audit docs tests
git commit -m "Syllabus gap audit and additions"
```

---

### Task 15: Go live

**Files:**
- Modify: `mkdocs.yml` (`site_url`), `README.md` (Deployment section)

- [ ] **Step 1: Final checks**

Run: `venv\Scripts\python.exe -m pytest tests -v`, `node --test tests/prompt-builder.test.mjs`, `venv\Scripts\python.exe -m mkdocs build --strict`. Expected: all pass, exit 0.

- [ ] **Step 1b: Retire `Canvas Imports/` (only when Nathan says he is done with it)**

Confirm first that `docs/images/` and `docs/files/` hold every file the pages use (strict build plus `resolve --strict` already prove this). Then `git rm -r "Canvas Imports"` and commit. Rerun pytest: the Canvas-reading tests must skip, not fail. Note in the README that the original Canvas exports were removed (still in git history).

- [ ] **Step 2: Set `site_url`**

CHANGED: the Cloudflare project already exists as a Workers project, `stage-4-science-help`. Set `site_url: https://stage-4-science-help.xtattik.workers.dev/` (or the custom domain if Nathan adds one). Add a README Deployment section: build command `pip install -r requirements.txt && mkdocs build`; deploy command `npx wrangler deploy`; `PYTHON_VERSION` = `3.13`; `wrangler.jsonc` in the repo root names the Worker and serves `./site`.

- [ ] **Step 3: Ask Nathan before pushing**

Wait for a clear yes, then `git push -u origin main`.

- [ ] **Step 4: Give Nathan the Cloudflare steps (he does them)**

In the Cloudflare dashboard: Workers & Pages, Create, Pages, Connect to Git, choose `stage-4-science-site`. Production branch `main`. Build command `pip install -r requirements.txt && mkdocs build`. Output directory `site`. Environment variable `PYTHON_VERSION` = `3.13` (the repo's `.python-version` says the same). If the first build fails on Python version, report the log and adjust.

- [ ] **Step 5: Verify the live site**

Open the `pages.dev` URL in the browser pane: home, one page per branch, a page with images, search, the prompt builder at desktop and 375px width, and the console for errors. Report what was checked.

- [ ] **Step 6: Commit and update memory**

```bash
git add mkdocs.yml README.md
git commit -m "Set site_url and document deployment"
```

Update the `project-stage4-science-site` memory with the live URL and status.

---

## Status and revised remaining work (end of session 1, 2026-12-06)

**Done and reviewed (Tasks 1-12):** scaffold; converter and resolver; all pages restructured (Chemistry 5, Biology 6, Physics 2, Earth and Space 7 because Space was split in three, Skills home + 7 process pages + lab safety + using equipment); AI study prompt builder (29 focus areas). Plus, from Task 13: resolver scans staging subfolders and reads `Canvas Imports/images/image-map.json`; `tools/optimise_images.py` (Pillow, dev-only); 22 staged images resolved and 14 Obsidian body-systems diagrams inserted; original mitosis SVG drawn for the site. Live at https://stage-4-science-help.xtattik.workers.dev (Cloudflare Workers build, redeploys on push to `main`).

**What is pushed:** `main` up to the prompt builder, the resolver/optimiser tools and this plan. **NOT pushed, held on branch `images-pending`:** the two image commits (resolved staged images, optimised images, Obsidian diagrams). Reason: Nathan wants every image whose provenance is not obviously clear held back until he has reviewed it. Pushed pages still contain hidden `IMAGE TODO` comments where images belong, so nothing breaks.

**Provenance flags awaiting Nathan (see `audit/image-mapping.md` and the Task 13 report):**
- Cells: `plant-cell-1` (Britannica copyright line), `bacteria-1/2`, `plant-cell-2`, `animal-cell-example-1` (label typos "Smoot", "Flber") and `-3` (faint watermark), mitosis photos (a Flemming plate scan), red blood cell image `8256451` (repeating stock watermark).
- Skills: volumetric flask photo (BRAND/BLAUBRAND logos). Classification photos probably stock (supermarket shows price tags and packaging).
- Body systems: `circulatory-system-labelled` ("sciencenotes.org" watermark), `lymphatic-system` (MedicalNewsToday logo), `neuron` (textbook look); `types-of-muscle`, `peripheral-nervous-system`, `central-nervous-system`, `peristalsis`, `villi-small-intestine` are stock/textbook-style with no visible mark. Circulatory Blank not used (copyright line).
- Open question: `pipette.svg` says "e.g. 25 mL" but the page text says 5 mL.

**Revised plan from here:**
1. **Image review (Nathan).** Clear, replace (redraw as SVG or free stock) or drop each flagged image. Then merge `images-pending` after removing the dropped ones. Because the held commits are not yet pushed, flagged images can be removed from history before publishing (rebase or rebuild the branch) so they never reach GitHub.
2. **Convert diagrams to SVG** where practical (Nathan's request): redraw simple ones by hand-authored SVG (as done for mitosis), or run a tracing tool for line art; keep raster only for photos. `Digestive Flow Chart` needs "Physcially" and "Esophagus" fixed in its `.drawio` and re-export (page spelling is "Oesophagus").
3. **Remaining image placeholders:** cells 2, classification 24 plus the Mr Men file (FILE TODO), living-things 1, forces 25, body-systems DIAGRAM TODOs (skeleton overview, levels of organisation, digestive organs), and the other DIAGRAM TODOs across branches. Nathan supplies, skips or asks for SVG redraws in batches, using the staging flow (`Canvas Imports/images/<subfolder>/...` plus `image-map.json`).
4. **Task 16 (new): extension collapsibles.** Add an `extension` admonition style to `docs/stylesheets/extra.css` (copy the idea from the senior site, `C:\Code Projects\Senior_Science_Site`, where `??? extension "Extension"` is used), convert the existing `### Stretch: ...` sub-sections to `??? extension "..."` boxes, update `docs/_template/page-template.md` and the prompt-builder text if it mentions stretch. Nathan decides what else becomes extension content (for example the circuits extras, Ohm's law, the Processing statistics extras).
5. **Task 14: syllabus gap audit against Science 7-10 (2023).** Gaps get filled; extension-level material goes in collapsible boxes.
6. **Task 15: go live finish.** `site_url`, README Deployment section, final checks; retire `Canvas Imports/` only when Nathan says.
7. **Final whole-branch review** with the deferred minors list in the git-ignored ledger `.superpowers/sdd/2026-12-06-stage-4-science-site/progress.md` (all Minor findings from Tasks 1-13 are recorded there). Highlights: the Cells ciliated-cell "intestines" error (airways), Skills "Stage 4 and 5 (Years 7-10)" wording, Ohm's law core-or-extension call, the accuracy/reliability/validity six-column table (trim), the prompt-builder footer line inside pasted text, and optimiser JPEG idempotence.

**Small fixes queued (not yet done):** `check_image_map` should not fail on a missing staged file once its placeholder is already resolved (matters once `Canvas Imports/` is cleaned up); warn on dead map keys; README should say to `pip install -r requirements-dev.txt`.

---

## Status update (2026-12-08, session 2)

Nathan filled every image/diagram placeholder himself (Wikimedia/CC/public-domain photos with credit lines, original SVGs and GIFs), added report downloads, the NESA periodic table and curated Biology and Chemistry videos. `images-pending` is obsolete and deleted. **Task 16 done** (commit d579d43): `extension` admonition style, 19 `### Stretch:` sections converted to `??? extension "Extension: ..."` boxes, template updated. **Next:** videos for Physics, Earth and Space and (maybe) Skills; Task 14 syllabus audit; Task 15 launch tidy-up; final review.

## Status update (2026-12-08, end of session 2)

**Videos done** for Physics, Earth and Space and Skills (picked by search, not watched; skim them). **Task 14 done: syllabus audit and gap-filling.** `audit/syllabus-gaps.md` now reads 149 covered / 2 thin / 5 missing / 21 practical (Canvas) against the 156 Stage 4 content points in Science 7-10 (2023). Pages added to close gaps: Physics Energy and Simple machines; Biology Ecosystems; Skills How science works and Data science and models (new "Thinking like a scientist" nav group). Many existing pages were extended (forces F = mg and electromagnets, classification, cells, body systems, rock cycle, solar system, states of matter, density, mixtures, atoms and elements, and four Skills pages). About 60 original SVGs were added; generator scripts live only in the session scratchpad. The prompt builder has an area per page (34 pages).

**Still open:**
1. **Aboriginal and Torres Strait Islander content points** (OTU-16/17/18, CC-07, SM-17, CH-15, FOR-17 thin): need Nathan or community sourcing. Do not invent content.
2. **Task 15:** set `site_url: https://stage-4-science-help.xtattik.workers.dev/`, README Deployment section, final checks; retire `Canvas Imports/` only when Nathan says.
3. **Final whole-branch review** (Opus only if Nathan asks; deferred minors are in the git-ignored ledger).
4. Chemistry pracs and virtual labs are Senior-site topics, not part of this site.
5. ~~Unverified-from-memory facts~~: checked 2026-12-09 (see below).

## Status update (2026-12-09)

**Task 15 done, except retiring `Canvas Imports/`.** Final checks pass: 205 pytest, 16 prompt-builder node tests, `mkdocs build --strict`, and `resolve --strict` (all image and file TODOs resolved). `site_url` is set to https://stage-4-science-help.xtattik.workers.dev/ (sitemap and canonical links now use it), and the README has a Deployment section. Retire `Canvas Imports/` (1.7 MB, tracked) only when Nathan says.

**Language and fact-check (2026-12-09).** "First Nations" replaced with NESA's wording, "Aboriginal and Torres Strait Islander Peoples" (capital P), on all pages, the prompt builder and the audit/plan/spec files. The NESA syllabus never uses "First Nations". The four from-memory facts were checked: thylacine and koala correct (koala listing dated 2022). The rabbit drop is now "killed about 500 million" (NMA), because "to about 100 million" was unsourced. Bramble Cay melomys: reported extinct 2016, officially listed 2019. A chytrid fungus example was added for disease.

**`Canvas Imports/` retired (2026-12-09).** Nathan deleted it, and the deletion is committed (it stays in git history). The build and `resolve --strict` still pass. The real-export smoke tests now collapse to one skip: 186 passed, 1 skipped, 16 node tests. The README image section is rewritten for the post-Canvas workflow: images, credits, figure rows, dark-mode folders, downloads and videos. Task 15 is complete. Remaining: Aboriginal and Torres Strait Islander content points (Nathan or community sourcing), and the final whole-branch review.
