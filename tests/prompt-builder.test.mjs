// Tests for the AI study prompt builder (docs/javascripts/prompt-builder.js).
// Run with: node --test tests/prompt-builder.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const require = createRequire(import.meta.url);
const { COURSES, CONFIDENCE, buildPrompt } = require(
  path.join(root, "docs", "javascripts", "prompt-builder.js")
);

const course = COURSES[0];
const areas = course.focusAreas;
const BANNED = /HSC|Band|data sheet|NESA/i;

function state(overrides) {
  return Object.assign(
    {
      courseId: course.id,
      mode: "tutor",
      wholeYear: false,
      topics: [areas[0].code],
      confidenceId: CONFIDENCE[0].id,
      notes: ""
    },
    overrides
  );
}

test("there is exactly one course, with id stage4", () => {
  assert.equal(COURSES.length, 1);
  assert.equal(course.id, "stage4");
});

test("every focus area has a code, name, branch and at least two non-empty points", () => {
  assert.ok(areas.length > 0);
  for (const a of areas) {
    assert.ok(a.code && typeof a.code === "string", "code");
    assert.ok(a.name && typeof a.name === "string", "name of " + a.code);
    assert.ok(a.branch && typeof a.branch === "string", "branch of " + a.code);
    assert.ok(Array.isArray(a.points), "points of " + a.code);
    assert.ok(a.points.length >= 2 && a.points.length <= 4, "2-4 points for " + a.code);
    for (const p of a.points) {
      assert.equal(typeof p, "string");
      assert.ok(p.trim().length > 0, "empty point in " + a.code);
    }
  }
});

test("focus-area codes are unique and each matches an existing page", () => {
  const seen = new Set();
  for (const a of areas) {
    assert.ok(!seen.has(a.code), "duplicate code " + a.code);
    seen.add(a.code);
    const file = path.join(root, "docs", a.code + ".md");
    assert.ok(fs.existsSync(file), "no page for " + a.code);
  }
});

test("every topic page on the site has a focus area", () => {
  const branches = ["biology", "chemistry", "physics", "earth-and-space", "skills"];
  const pages = [];
  for (const b of branches) {
    for (const f of fs.readdirSync(path.join(root, "docs", b))) {
      if (f.endsWith(".md") && f !== "index.md") pages.push(b + "/" + f.replace(/\.md$/, ""));
    }
  }
  const codes = new Set(areas.map((a) => a.code));
  for (const p of pages) assert.ok(codes.has(p), "missing focus area for " + p);
  assert.equal(areas.length, pages.length);
});

test("confidence ids are unique and each has the text the prompt needs", () => {
  const ids = CONFIDENCE.map((c) => c.id);
  assert.equal(new Set(ids).size, ids.length);
  assert.ok(CONFIDENCE.length >= 3 && CONFIDENCE.length <= 4);
  for (const c of CONFIDENCE) {
    assert.ok(c.label && c.tutor && c.practice);
  }
});

test("one selected topic includes its points and none from another topic", () => {
  const a = areas[0];
  const b = areas[areas.length - 1];
  const out = buildPrompt(state({ topics: [a.code] }));
  assert.ok(out.length > 0);
  for (const p of a.points) assert.ok(out.includes(p), "missing point of " + a.code);
  for (const p of b.points) assert.ok(!out.includes(p), "leaked point of " + b.code);
  assert.ok(out.includes(a.name));
  assert.ok(!out.includes(b.name));
});

test("wholeYear includes every topic", () => {
  const out = buildPrompt(state({ wholeYear: true, topics: [] }));
  for (const a of areas) {
    assert.ok(out.includes(a.name), "missing " + a.name);
    for (const p of a.points) assert.ok(out.includes(p), "missing point in " + a.code);
  }
});

test("output mentions Stage 4 and Years 7-8 and avoids senior-secondary wording", () => {
  for (const mode of ["tutor", "practice"]) {
    for (const wholeYear of [false, true]) {
      for (const conf of CONFIDENCE) {
        const out = buildPrompt(state({ mode, wholeYear, confidenceId: conf.id, notes: "I like diagrams" }));
        assert.match(out, /Stage 4/);
        assert.match(out, /Years 7-8/);
        assert.doesNotMatch(out, BANNED);
      }
    }
  }
});

test("course and focus-area data avoid senior-secondary wording", () => {
  assert.doesNotMatch(JSON.stringify({ COURSES, CONFIDENCE }), BANNED);
});

test("no topic selected returns an empty string", () => {
  assert.equal(buildPrompt(state({ topics: [], wholeYear: false })), "");
});

test("unknown topic code, course id, mode or confidence returns an empty string", () => {
  assert.equal(buildPrompt(state({ topics: ["nope/not-a-page"] })), "");
  assert.equal(buildPrompt(state({ courseId: "nope" })), "");
  assert.equal(buildPrompt(state({ mode: "nope" })), "");
  assert.equal(buildPrompt(state({ confidenceId: "nope" })), "");
  assert.equal(buildPrompt({}), "");
});

test("practice mode asks for questions without showing answers first", () => {
  const out = buildPrompt(state({ mode: "practice" }));
  assert.match(out, /do not show (any )?answers/i);
  assert.match(out, /out of 5/i);
  assert.doesNotMatch(out, /diagnostic/i);
});

test("tutor mode asks a diagnostic question first and waits for the student", () => {
  const out = buildPrompt(state({ mode: "tutor" }));
  assert.match(out, /diagnostic question/i);
  assert.match(out, /wait for (my|the student's) (reply|answer)/i);
  assert.doesNotMatch(out, /out of 5/i);
});

test("prompt tells the AI to use pages from this site, not Stage 6 pages", () => {
  const out = buildPrompt(state());
  assert.match(out, /paste/i);
  assert.doesNotMatch(out, /Stage 6/);
});

test("notes are included when given and a blank notes field adds nothing", () => {
  const withNotes = buildPrompt(state({ notes: "  I get mixed up with density units  " }));
  assert.ok(withNotes.includes("I get mixed up with density units"));
  assert.ok(!withNotes.includes("  I get mixed up"));
  const blank = buildPrompt(state({ notes: "   " }));
  assert.ok(!/THE STUDENT ADDS/.test(blank));
  assert.equal(blank, buildPrompt(state({ notes: "" })));
});

test("requiring the file does not need a document (no DOM errors)", () => {
  assert.equal(typeof globalThis.document, "undefined");
  assert.equal(typeof buildPrompt, "function");
});
