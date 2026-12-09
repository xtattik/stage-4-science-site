# Stage 4 Science Site: design

Date: 2026-12-06. Status: awaiting approval.

## Intent and why

A clear, simple "textbook site" for NSW Stage 4 (Years 7-8) Science, built the same way as the senior site (`Senior_Science_Site`): MkDocs Material, flat Markdown, deployed to Cloudflare Pages.

The content already exists as 20 Canvas pages (HTML exports in `Canvas Imports/`). The job is to move it out of Canvas, strip the Canvas-specific markup, and reorder it so it is easy for students to understand.

The site is deliberately organised by **science branch**, not by NSW syllabus topic. Reasons: it lets cross-branch projects reuse the same pages, and it survives a syllabus change without a rewrite. Canvas does the syllabus alignment, the activities and the questions, and links out to this site for knowledge content.

## Goals

- One clean page per topic, written for students: plain language, consistent layout, easy to scan.
- Branch-based navigation: Skills, Biology, Chemistry, Physics, Earth and Space, plus Resources.
- Keep the AI Study Prompt Builder, retargeted at Stage 4.
- Keep external links (escape rooms, videos, PhET, games). Drop links to other Canvas pages.
- Host a few small files of Nathan's own (e.g. the Mr Men dichotomous key) in the repo, linked as downloads.
- Deploy to Cloudflare Pages by git push, as the senior site does.
- A final audit that finds NESA syllabus content the pages might have missed.

## Non-goals

- Slide decks, practicals, practice questions, "Check Yourself" blocks (Canvas owns these).
- Syllabus-topic structure or syllabus-mapping boxes.
- The senior site's Core/Advanced/Extension tiers, password-gated pages, labs, workbooks.
- Any back end. The prompt builder stays client-side.

## Anti-goals (failure even if it builds)

- A site that is just Canvas in a new skin.
- Broken images or dead Canvas links on the public site.
- Copyrighted textbook images shipped publicly.

## Constraints

- Canvas image URLs (`learn.sasc.nsw.edu.au/.../files/<id>/preview`) are login-gated. They cannot be hotlinked. About 80 images appear across Cells, Classification, Living Things, Forces and Skills.
- Nathan will skip images taken from copyright-limited textbooks. Images that are his own, public tools or public resources can be exported, converted or redrawn.
- Nathan works across more than one PC. Everything needed must be committed except `venv/`.
- Nothing is pushed to GitHub without Nathan saying so. The remote is already set to `xtattik/stage-4-science-site`, and there are no commits yet.

## Approaches considered

- **A. Script everything.** Fast and uniform, but reproduces the Canvas tab layout and does nothing about reordering for understanding.
- **B. Rewrite every page by hand.** Best quality, but slow, and each file carries about 100KB of markup noise.
- **C. Script, then restructure by hand.** Chosen by Nathan. A converter does the mechanical strip and writes a clean first-draft `.md` per page. Then each branch is restructured page by page, starting with one pilot.

## Design

### Repo layout

```
mkdocs.yml, requirements.txt, README.md, .gitignore
docs/                        published site
  index.md
  skills/                    working scientifically
  biology/                   living things, cells, classification, body systems, plant systems, microbes and disease
  chemistry/                 states of matter, atoms and elements, mixtures, density, chemical reactions
  physics/                   forces, electrical circuits
  earth-and-space/           space, rock cycle, water cycle, climate, biomes
  resources/                 index, ai-study-prompt-builder
  images/<branch>/<page>/    exported or redrawn images
  files/                     hosted downloads
  stylesheets/extra.css      reused from senior site, trimmed
  javascripts/prompt-builder.js
tools/                       converter and manifest generator
Canvas Imports/              raw HTML and SVG sources (committed, outside docs/)
specs/                       this doc and later specs (outside docs/)
audit/                       syllabus gap report (outside docs/)
```

Space moves from the Physics folder to Earth and Space. Page order within each branch is decided during restructuring, with Nathan.

### Page shape

Every topic page follows one pattern, reused from the senior site's admonition styling:

1. Title and a one-paragraph "what this page covers" and key idea.
2. A "Before you start" admonition (from Canvas Prior Learning).
3. The explanation in headed sections, reordered for understanding (Canvas tabs become sections, not tabs, unless a tab layout genuinely helps).
4. Key Words as a table.
5. Common Mix-ups as `!!! misconception` admonitions.
6. "Explore more": external links, each tagged by source (YouTube, PhET, game, escape room).

### Converter (`tools/`)

- Reads each Canvas HTML file. Drops the banner, inline styles, wrapper divs and links to Canvas pages.
- Turns panel headings into headings, tables into Markdown tables, lists and emphasis straight across.
- Turns each Canvas image into a placeholder path under `docs/images/` and records it in a manifest (page, Canvas file ID, nearest heading, alt text). Inline SVG on the circuits page is written out as real `.svg` files, using the existing `circuit-diagrams/` and `lab-diagrams/` sources where they match.
- Canvas file links (e.g. the Mr Men key) become links to `docs/files/`, once Nathan supplies the file.
- Treats `electrical-circuits-page.html` (inline SVG) as the source and the `-images` copy as a reference.
- Keeps YouTube iframes as embeds and external links as links.
- Output is a draft. It is not committed as final content.

### Images

- The manifest tells Nathan which Canvas files each page needs. He exports, converts or redraws the ones he wants into the named paths. Skipped textbook images stay as marked placeholders to redraw or remove during review.
- Optional: if Nathan is signed into Canvas in Chrome, the images he approves can be fetched through that session. Each batch is confirmed first.
- A check in the build or a script flags any placeholder still unresolved, so none ship by accident.

### Prompt builder

Port `prompt-builder.js` and its page. Replace the Year 11/12 course data with a single Stage 4 Science course whose focus areas are the site's branches and topic pages. Wording targets "a NSW Stage 4 (Years 7-8) Science student". Behaviour is unchanged: client-side, produces a copy-paste prompt.

### Syllabus gap audit (last phase)

Done after the pages are cleaned, so it maps against final content.

1. Fetch the current NESA Stage 4 Science content from the public syllabus (or use a PDF Nathan supplies). Confirm which version is current before starting.
2. Map every content point to the page and section that covers it.
3. Write `audit/syllabus-gaps.md`: each point marked covered, thin or missing, with the page it lives on.
4. Nathan chooses what to add. Additions are drafted in the site's voice and placed on the right branch page. Syllabus text is paraphrased, not quoted at length.

### Deployment

- `mkdocs.yml` carries `site_url` once Nathan picks the Cloudflare project name.
- Cloudflare Pages git integration, as the senior site uses: Workers & Pages, Create, Connect to Git, choose the repo. Build command `pip install -r requirements.txt && mkdocs build`, output `site`, and a pinned `PYTHON_VERSION`. Exact values are confirmed once the local build passes.
- Nathan does the dashboard step (it needs his account). Nothing here is pushed until he says so.

## Amendments (2026-12-06, after approval)

- **MathJax is kept**, with `mhchem`, for the few equations (density, etc.). Canvas could not present these cleanly (e.g. the Greek letter rho). Equations are plain text in the Canvas exports, so they are rewritten as LaTeX during restructuring.
- **Staging folders:** Nathan adds `Canvas Imports/images/` and `Canvas Imports/resources/` and drops extracted, converted or redrawn files there. The resolver copies them into `docs/images/` and `docs/files/`, so the site never depends on `Canvas Imports/`. Nathan will delete `Canvas Imports/` at the end; tools and tests that read it skip cleanly when it is absent.

- **Syllabus to audit against (decided by Nathan, 2026-12-06):** the NESA Science 7-10 (2023) syllabus, the one the school is teaching and mapping to in Canvas. Cover everything inside it. Covering beyond the syllabus is fine.
- **Extension material is allowed after all.** Pages gain collapsible extension sections, as on the senior (HSC) site: `??? extension "Extension"` (pymdownx.details; the `extension` admonition type needs CSS in `docs/stylesheets/extra.css`). This replaces the `### Stretch: ...` sub-section convention; convert existing Stretch sections when this is built. Non-goal "Core/Advanced/Extension tiers" now means: no separate tier pages and no password gating, collapsible extension boxes only.
- **Image provenance rule (Nathan, 2026-12-06):** hold back any image that is not obviously clear to publish. Nathan's own images from old PowerPoints may have been lifted from sources without a licence check. He will review them. Flagged images stay out of anything pushed until he clears them.
- **Vector preference:** Nathan wants diagrams converted to SVG where practical (scales better on phones). Raster images stay PNG/JPG until converted or redrawn; the optimiser (`tools/optimise_images.py`) caps raster width at 1000 px meanwhile.
- **Hosting:** Nathan chose a Cloudflare Workers (static assets) project, not Pages. Live at https://stage-4-science-help.xtattik.workers.dev (Worker name `stage-4-science-help`, `wrangler.jsonc` in the repo root, deploy command `npx wrangler deploy`).
- **Skills are split by the "P's"** (Perceiving, Proposing, Planning, Performing, Processing, Problem solving, Presenting, plus Precautions), one page each, and a separate "Good lab practices" group (lab safety, using equipment).

## Phases

1. **Scaffold.** mkdocs config, theme, CSS, empty branch nav, prompt builder port, README. Local `mkdocs build --strict` passes. First local commit.
2. **Converter and pilot.** Build the converter and manifest. Convert one pilot page (Density: no images, no external links, short) and restructure it with Nathan to settle the page shape.
3. **Branch batches.** Convert and restructure the remaining pages one branch at a time, with Nathan reviewing each.
4. **Images and files.** Nathan supplies images and downloadable files. Placeholders are resolved or removed.
5. **Syllabus audit.** Gap report, Nathan's decisions, additions.
6. **Go live.** Cloudflare setup, `site_url`, push.

Phases 3 and 4 overlap, because images arrive as pages are done.

## Left to the builder

- Converter internals: HTML parsing library, how complex tables and nested panels are flattened.
- Final page order inside each branch (agreed with Nathan during restructuring).
- Whether MathJax is kept (only if a page needs formulas) and exact CSS trimming.
- Whether the Skills page (the largest, 146KB) splits into several pages.
- Pinned Python version for Cloudflare.

- **Scope update (2026-12-08):** the syllabus audit led to new pages beyond the original page list: Physics Energy and Simple machines, Biology Ecosystems, and two Skills pages (How science works; Data science and models) in a "Thinking like a scientist" group. Pracs, questions, slide decks and syllabus-mapping boxes remain excluded (Canvas handles them). Aboriginal and Torres Strait Islander content needs Nathan or community sourcing rather than drafting.
