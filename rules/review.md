# Reviewing a pull request

How to review a PR and write it up, for people and AI agents alike. The `/readability:review`
skill points here. The same lists serve an [audit of existing code](#5-auditing-existing-code)
and a [refactor](#6-refactors).

A review teaches as well as gates, as many readers are learning. It holds a PR to both halves
of the bar: the established best method with correct, cited maths, in code a newcomer can
follow. **Every claim is run, not argued**: a root cause, a bug, a passing test, a number.
Anything unrun goes under "discuss", marked unverified.

## 1. Procedure

1. **Fix the base.** `git fetch origin main pull/N/head:pr-N`, then diff against the merge base:
   `git diff --stat origin/main...pr-N` (three dots). Write down both commits. Read every
   modified file, the package's exports included. Check that CI ran; if it did not, say so in
   the verdict and rely on step 2.
2. **Run the gates** the project file names, in a worktree of the PR, plus the slow tests the
   PR touches. Record each gate and the test count. A green lint is the start, not the review.
3. **List the PR's own claims** (description, docstrings, commit bodies). Each is a check.
4. **Read the spec it touches before the code.**
5. **Domain pass**: is the maths right and the method the established best one (check.md's
   [order of work](check.md#1-the-order-of-work-and-the-checks))? Check each equation against
   its cited source; name any specific gap from it. Rerun any results the PR states.
6. **Engineering pass**, reported apart: can a newcomer follow it? Count files per call,
   protocol hops, registries; grep for duplication against `main`.
7. **Tests**: a test for each behaviour the domain pass cares about; flag tests that cannot fail
   or that lock in what the review asks to change.
8. **Measure what you will assert.** Reproduce before calling anything a bug, and time anything
   before calling it slow. Count with `git grep`, quoting the regex.
9. **Write it up** ([layout](#3-layout), [findings and voice](#4-findings-checks-and-voice)), then
   re-check every number, line number and quoted name at the pinned head.
10. **Hand it to the owner.** An agent drafts. Nothing reaches GitHub until the owner has read
    it; the owner posts it.

## 2. What to check

Blocking first:

- **Licence and provenance.** Unlicensed code, and code under a licence the repo's does not
  allow, is read for structure and never copied in.
- **Extend, don't fork.** A second pipeline or a second copy of a stage beside `main`'s is the
  costliest pattern.
- **No new lint exemptions.** A per-file ignore, an excluded path or a suppression in the package
  is a departure; the per-line escapes are `readability-code`'s (`# broadcast-exempt:`,
  `# errstate-exempt:`) and any the project file adds.

Then:

- **Numerics**: float `==`; empty, length-1 and NaN inputs; off-by-one indexing; in numerical
  code also dB against linear and `10·log10` against `20·log10`, FFT bin centres and shifts,
  the sign of an axis, angle wrapping, a covariance symmetric and positive-definite (`solve`,
  not `inv`).
- **Lifecycle**: can an object that can no longer leave a temporary state live forever?
- **Reproducibility**: randomness from a caller's generator; same seed, same output.
- **Error paths**: bad shapes and units raise and name the argument; no silent `except`.
- **Unsafe loading**: no `pickle`, `eval` or the like on user files.
- **Scale**: think at the real size; quadratic loops, copies in loops, an inverse per step.
- **Design and API**: units in names, no swappable adjacent arguments of one type and unit,
  keyword-only after the leading arrays, a return contract that holds for every input, reuse of
  the package's modules, one reader and one writer per file format, writers that only write.
- **Docs**: a docstring that says something the code does not do costs a newcomer the most; read
  ten lines either side before calling it wrong. Every unavoidable loop has a "why" comment.
- **The guide page**: a module a newcomer cannot follow from its name has one, written by
  [write.md](write.md) and checked by [check.md](check.md#1-the-order-of-work-and-the-checks);
  the module follows code.md's [the guide page finds the
  code](code.md#61-the-guide-page-finds-the-code).
- **Tests**: a known answer, and none of the ways a test passes for the wrong reason (test.md's
  [judging a test](test.md#5-judging-a-test)).

## 3. Layout

A first review: a greeting and a bold **Verdict** line; a summary table with one linked row per
section, labelled **blocking** (the merge waits for it), **should-fix** (fix it in this PR; the
owner may let it follow), **discuss** (a question, or a claim not yet run) or **nit** (a
preference no rule decides); `## N. Title` sections in the order the author will work; a *habit
→ what it costs later* table; what is good, specifically; a re-review checklist; then private
notes below a bare `---` line, which is never posted (`sed '/^---$/q' review.md | sed '$d'` is
the posted part). Check a draft's anchors by hand: the `anchor` check reads only tracked files.
A re-review opens with the verdict on the checklist and uses `### Topic (#N)` headings that
point back.

## 4. Findings, checks and voice

A finding answers, in order: **what is wrong** (what the code *does*, bold, with `path:line`),
**how you know** (the quoted line, the count, the run), **why it matters** (something someone
will see), and **what to do** (a pasteable suggestion). It must make sense with the fix hidden
and read alone. State the conclusion before the trace.

Every checklist ask has a *Do* and a *Check*, ideally a command with today's count, tested both
ways: `git grep -c '<regex>'` finds the problem on `pr-N` and nothing on `origin/main`.

Write for a newcomer who has not seen the PR, by write.md's
[rules](write.md#4-what-a-reader-stumbles-on): one point per sentence, a multi-part point as
bullets with bold lead-ins, every term defined where first used. Add the review's own: the
code's own names, the project's spelling, polite and asking ("Suggest: …"), hedged once and
only when unsure. Pin the commit, and say what was not checked. Name the drafter when an agent
did the work, and never push to the contributor's branch.

## 5. Auditing existing code

An audit checks code against the specified behaviour first (the equation, the bounds, the
documented contract). It then compares the code with the reference implementations the spec or
the project file names, and last with house style. A reference implementation is evidence, not
the standard: where one disagrees with the code, find out which is right before changing
anything. Each public name gets a conformance verdict and a quality verdict on ten dimensions,
in the audit's order: what it computes, what a caller sees, what a reader sees, then speed and
house style.

- **Q1** Accuracy and fidelity to the method: the right thing, to the claimed accuracy.
- **Q2** Agreement with the field: the method is the established best one, or the guide page's
  "Limits" says why not (check.md's [order of work](check.md#1-the-order-of-work-and-the-checks));
  and a numeric cross-check against an independent implementation where a permissively licensed
  one exists. Record each one's licence.
- **Q3** Naming: what it does, with its unit, in the field's word from the glossary (code.md's
  [naming](code.md#2-naming)): the name and signature a practitioner would search for. Where the
  field's signature breaks a house rule (a unit suffix, keyword-only), the house wins and the
  docstring gives the field's name.
- **Q4** Inputs: order, keyword-only where a swap is silent, sensible defaults.
- **Q5** Outputs: type, shape, units and a contract a caller can rely on.
- **Q6** Clarity: a cold code read finds it clear
  (code.md's [reading line by line](code.md#62-reading-line-by-line)).
- **Q7** Documentation: docstring, shapes, units, references (in Python, python.md's
  [docstrings](python.md#2-docstrings)).
- **Q8** Conciseness: nothing that earns nothing.
- **Q9** Speed and vectorisation, measured before claimed (in Python, python.md's
  [NumPy practice](python.md#6-numpy-practice)).
- **Q10** House style: the rest of [code.md](code.md) and, in a Python repo,
  [python.md](python.md), in the shape of the project's exemplar
  module.

A behaviour change comes with a test that fails on the old code; no tolerance is weakened; where
the spec is wrong, the spec is fixed in its own commit.

## 6. Refactors

A refactor changes how code is put together, not what it computes. In the order of the work:

- **Prove nothing moved**: a pinning test, a count, unchanged outputs; or say what moved.
  Code.md's [a rewrite proves that nothing moved](code.md#61-the-guide-page-finds-the-code) says
  how.
- **Delete** code a library or local helper already does, code nothing calls, and each option
  nothing uses (code.md's [write only what the task needs](code.md#5-modules)).
- **Follow code.md's [reading the code](code.md#6-reading-the-code).**
- **Split modules** along the spec's decisions, not only because a file grew.
- **Break deliberately**: no compatibility shims; `!` and a `BREAKING CHANGE:` footer.
