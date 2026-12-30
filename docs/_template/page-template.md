<!--
PAGE TEMPLATE for the Stage 4 Science site.
This file is excluded from the build (exclude_docs: _template/) and is not in the nav.
Copy it to docs/<branch>/<slug>.md, replace the example text, and delete these comments.
Shape settled by the pilot page, docs/chemistry/density.md.

Writing for Years 7-8 (ages about 12-14): short sentences, plain friendly words, define a
word the first time it is used, keep the good teaching analogies ("Think of it like this...").
Hard ideas get a `!!! tip "Picture it: ..."` analogy that a NSW student would know, and each skill
gets worked examples in threes (see below). Just before Key words, `## Test yourself` has five
questions, one for each level of the topic rubric. More practice belongs in the workbook
(workbooks/README.md). No tiers. The closed "Syllabus mapping" box under the title is made by
tools/syllabus_boxes.py: add the page to specs/syllabus-map.yaml, don't write the box by hand.
-->

# Page title

<!-- 1. LEAD: one short paragraph. Put the key idea of the whole page in bold. -->
**The key idea of the whole page, in one sentence.** Then one more sentence of context, if it helps.

<!-- 2. BEFORE YOU START: prior learning only (what students should already know). One
admonition, directly under the lead. Keep each bullet short. -->
!!! info "Before you start"
    - A word or idea students should already know, with a one-line reminder.
    - Another prerequisite skill, such as "you can read a ruler in centimetres".

<!-- 3. EXPLANATION: headed ## sections, ordered so each one builds on the one before.
Use ### for sub-sections. Do not go deeper than ###: for a labelled step or example,
use a bold lead-in line instead (for example **Worked example 1**).
Extension ideas live inside the section they extend, as a collapsible box (see the
example below) whose title starts with "Extension:". Everything inside is indented four
spaces. They are not a separate tier or a separate page. -->

## First big idea

Explain the idea in plain language.

*Think of it like this:* an everyday analogy that makes the idea stick.

### A sub-section

<!-- COMMON MIX-UPS: put each misconception right after the explanation it corrects, at the
end of its section or sub-section. Each box names the wrong idea, then corrects it.
(Pages with only one or two mix-ups can instead gather them in a final "## Common mix-ups"
section just before Key words.) -->
!!! misconception "Common mix-up"
    **Wrong idea:** What students often think.

    **Actually:** What is true, and a short reason why.

## Second big idea

<!-- EQUATIONS are LaTeX, rendered by MathJax.
  - A key equation goes on its own as a display block at the TOP LEVEL of the page:

\[ \rho = \dfrac{m}{V} \]

  - Everywhere else use inline maths: \(\rho = \dfrac{m}{V}\), \(D = M \div V\).
  - NEVER put display maths \[ ... \] inside an admonition, tab or list. It renders
    unreliably there. Use inline \( ... \) instead.
  - Units are LaTeX too, with a thin gap after the number: \(3\ \text{g/cm}^3\),
    \(1\ \text{mL} = 1\ \text{cm}^3\). Plain-text units with no powers (g, mL, cm) are fine in prose.
  - Chemical formulas and equations use mhchem: \(\ce{H2O}\), \(\ce{2H2 + O2 -> 2H2O}\).
  - Temperatures use plain-text degrees Celsius, for example 100°C (not LaTeX).
  - Do not write equations as plain text such as "D = M ÷ V". -->

<!-- WORKED EXAMPLES come in threes, in tabs: fully explained, less help, then the student's turn
with a check for each step. Tab labels must be unique on the page (add the skill's name), because
tabs with the same label switch together. -->
???+ example "Worked examples: finding density"
    === "1. Follow: density"
        The full example, with a reason for every step.

    === "2. Less help: density"
        A similar question with shorter working.

    === "3. Your turn: density"
        A similar question. Try each step before you open the check.

        **Step 1.** What do you know?

        ??? success "Check step 1"
            The answer to step 1.

**A single worked example**

A question with numbers in it.

- Write down what you know: \(M = 60\ \text{g}\) and \(V = 20\ \text{cm}^3\)
- Show each step of the working.
- Give the answer with its unit: **\(3\ \text{g/cm}^3\)**

??? extension "Extension: a harder idea"

    Collapsed by default, so students know it is optional. Explain it inside the section
    it extends. Indent everything in the box, including images, tables and equations.

<!-- DIAGRAM TODO: when a diagram or photo is needed and no image exists yet, leave an
HTML comment like this where the image belongs, describing exactly what it should show.
Never leave "[Teacher: ...]" text on the page. The converter's own "IMAGE TODO" comments
(for images that exist in Canvas) are kept in the same way until the image is resolved. -->

<!-- Real images: ![Alt text describing the image](../images/<branch>/<slug>/<name>.png) -->

## Key words

<!-- 4. KEY WORDS: one two-column table for the whole page, near the end, in the order the
words appear on the page. Start each meaning with a capital letter and end with a full stop. -->

| Term | Meaning |
| --- | --- |
| Term one | What it means, in plain words. |
| Term two | What it means, in plain words. |

## Explore more

<!-- 5. EXPLORE MORE: include this section ONLY if the page has external links (copy every
external link from the draft). Tag each link by source with one of these labels:
  🎥 YouTube    🖥️ PhET    🎮 Game    🔓 Escape room    🖥️ Interactive (other online interactives, such as a periodic table)
Delete the whole section if there are no links. Never link to learn.sasc.nsw.edu.au. -->

- 🎥 YouTube: [Video title](https://www.youtube.com/watch?v=EXAMPLE)
- 🖥️ PhET: [Simulation title](https://phet.colorado.edu/)
- 🎮 Game: [Game title](https://example.com/)
- 🔓 Escape room: [Escape room title](https://example.com/)
- 🖥️ Interactive: [Interactive title](https://example.com/)
