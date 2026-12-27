# Printable workbooks

One workbook for each topic rubric, plus four extension workbooks (circuits, climate, microbes, water cycle) and two skills workbooks with no rubric (lab safety, using equipment): note scaffolds, key words, a summary, an investigation, practice questions at every rubric level, a self-check and answers. Students print them or write on the PDF.

```powershell
venv\Scripts\python.exe workbooks/build.py                 # every workbook
venv\Scripts\python.exe workbooks/build.py cells   # just one
```

`build.py` reads `workbooks/content/<name>.md` and prints `docs/files/workbooks/<name>.pdf` with Chrome or Edge. It also updates the workbook box on each site page and the list in `docs/resources/workbooks.md`, so don't edit those by hand.

The builder adds these parts itself:

- key words tables, from the `## Key words` table on each site page
- a word bank above each notes section that has three or more short gaps
- the self-check, from `docs/resources/rubrics.md`
- the answers at the back.

Rebuild after you change a workbook, a page's key words or a rubric, and commit the PDFs.

## Writing a workbook

```markdown
---
title: Cells
outcome: SC4-CLS-01
rubric: Cells
pages:
  - biology/cells.md
words: Cell, Nucleus, Cell wall
---
# Notes: biology/cells.md

## A heading from the page

The [[nucleus]] holds the cell's DNA.

# Investigation: Title

Method, sample data and analysis questions.

A: Answers to the analysis questions.

# Practice

## Emerging

1. A question.
{2}
A: Its answer.
```

- `rubric` is the exact title in `docs/resources/rubrics.md`, without the outcome code.
- For an extension topic (no Stage 4 rubric), leave out `rubric` and add `extension:` with one or two sentences that say how the topic fits. It goes on the cover and in the list. Then add a `# Self-check` part at the end, with `- I can ...` statements under all five levels.
- For a core topic with no rubric, leave out both `rubric` and `extension`, and add the `# Self-check` part.
- `words` (optional) lists the key words to include. Pages here have long key words tables, so keep it to about 10 to 16.
- Write for Years 7 and 8: short sentences, plain words, one idea at a time.
- `# Practice` needs all five levels, Emerging to Mastery, in order. Number the questions straight through.
- Each practice answer goes on one line that starts with `A: `.

| Write this | To get this |
| --- | --- |
| `[[answer]]` | A numbered gap, with its answer at the back |
| `[[ ]]` | A gap with no answer |
| `{3}` | Three ruled lines (`{0}` for none) |
| `{box 60: caption}` | A drawing box, 60 mm high |
| `{grid 70: caption}` | Graph paper, 70 mm high |
| `{boxes 40: one \| two \| three}` | Drawing boxes side by side, 40 mm high |
| `{tall}` | On the line above a table: taller rows and even columns, for tables that students fill in |
| `{wide}` | On the line above a table: a wide first column, for sentences to sort or order |
| `{label heart 110}` | A picture from `diagrams.py`, 110 mm wide, with numbers to label and the answers at the back |
| `![Alt text](images/...)` | A picture from `docs/images/` |

End a notes section with one line that starts with `A: ` when it has a task with a longer answer.

Start a notes heading with `Try it: ` for practice that shouldn't have a word bank, such as reading a scale.

Start a notes heading with `Extension: ` to print its box in purple with an "only if you want to" tag.

A `{...}` line stands alone. A practice question with none gets ruled lines automatically.

## Room for handwriting

Student handwriting takes about twice the room of print. `build.py` sets the space, and it applies to every workbook the next time it is built:

- Empty table cells are 18 mm high (24 mm after `{tall}`, 23 mm in the key words tables). Ruled lines are 10.5 mm apart.
- A gap is sized from its answer. In a table, it gets one to four lines to suit the width of the column.
- A practice question gets enough lines to handwrite its sample answer. `{3}` means at least three lines.
- Avoid tables with seven or more narrow columns of words. Turn the table on its side instead. To draw small pictures, use `{boxes}`.
