# Checking: the checker, the cold read, the trim and the judge

A *text* here is a guide page, a spec or a module. The reader,
the gates and the one-line description the prompts need come from the repo's
`readability/project.md`, which `/readability:setup` writes from `templates/project.md`.

Three checks test a text before the owner reads it: a checker finds what is false, a cold
reader with the text alone finds the gaps, and the trim finds the opening's lines no core idea
needs and the repeats below. All three work for [write.md's reader](write.md#1-the-reader). A
judge then compares the text before the cycle with the text after it.

## 1. The order of work, and the checks

Prose is cheaper to change than code, so every check runs before the owner reads. The rounds
stop when a round finds nothing false, lost or MISSING, and the trim finds nothing more to cut.
One cycle:

```text
established best method? (no: see below)
       │
       ▼
cold read as it is ──clear──▶ leave it
       │ gaps
       ▼
    writer ──▶ checker + cold readers + trim ──false, lost, MISSING or a cut──▶ writer again
                        │ nothing false, lost or MISSING, nothing to cut
                        ▼
                      judge ──false or lost──▶ writer, then the judge resumed
                        │ nothing false or lost
                        ▼
                   owner reads, length table and verdict first
```

The lead, who runs the cycle, starts an existing guide page, module or spec with a cold read; new
text starts at the writer. Its result is *clear*, and the text is left alone, when nothing is
MISSING, at most two answers are PIECED, and no line of code is explained wrongly. Where the
guide page and the code fall:

| Work | Order | The owner reads |
| :-- | :-- | :-- |
| New code | guide page from the spec, cycle → code, cycle → review | the guide page, before the code is written |
| Existing code | guide page from the code, cycle, commit → code, cycle → review | the guide page and code together, at the end |
| Spec | rewrite, cycle | the spec |

Review follows review.md's [what to check](review.md#2-what-to-check). An example that
cannot run yet is a `text` block that starts `Planned:` and carries the spec's numbers. When the
code later moves, the guide page is edited in the same commit.

**The established best method** comes first, before the first cold read of new and existing work
alike. The lead asks of each step whether its method is the one a standard text (the module's or
spec's references) and a leading library (the project file's related work) establish. A recent
variant counts only once they have taken it up; where the two differ, the text wins. A fresh
agent confirms the answer. Evidence is the section or function opened, cited in the guide page's
"why this method" clause; a source not opened is *unverified*. On a no, a spec is fixed first in
its own commit; existing code keeps its method, the owner gets a proposal, and "Limits" names
the established one and why the code differs.

**A fresh agent** gets the files and the question, never another agent's answer to it. To
*confirm with a fresh agent*, compare its answer with yours; the better reason wins, or the
owner decides.

**Pick the cheapest agent that does the job.** A cold reader only reads and answers: a small,
fast model is enough, and the three copies run at once. The checker and the judge find what is
false, so they get the strongest model.

**The writer**, in order:

1. saves a copy of each file and what code.md's
   [a rewrite proves that nothing moved](code.md#61-the-guide-page-finds-the-code) lists, and runs
   `readability-text --repeats <file>` (on Python, `readability-code --measure`) on the saved
   copy;
2. lists the core ideas (write.md's [first read](write.md#3-the-first-read)), in at most 12 lines;
3. goes through the text section by section with the
   [questions for the writer's own pass](#2-example-questions), and re-derives every number it
   touches, with scripts kept outside the repo;
4. reports a bug or a wrong equation with a minimal reproduction, and does not fix it in the
   rewrite. A bug the checker confirms is fixed afterwards in its own `fix(...)` commit, with a
   test that fails before it; the checker reads that commit too;
5. hands back, first, the **length table**: lines by section before and after, new coverage
   counted apart, and the step 1 counts before and after. Then what changed, each number
   fixed (old, new, how checked), what it could not re-derive, and its open questions.

**The checker** is someone other than the writer, with the code open. It finds what is false,
in order:

1. reads the word diff, with the old version and the writer's scripts beside it;
2. finds where each statement of every removed passage now lives;
3. checks each core idea and each name the text says exists against the code, and each "why
   this method" clause against its source, opened: the source establishes the method, and the
   code implements that method, not a variant;
4. verifies each fix the writer reports, and re-derives what the scripts do not cover;
5. on code, does four things:
   - **repeats the comparison** in code.md's
     [a rewrite proves that nothing moved](code.md#61-the-guide-page-finds-the-code);
   - **checks the words against the code**: each new comment, docstring and guide page
     sentence, and each formula against its cited equation, symbol by symbol;
   - **lists what breaks a code.md rule**: each formula, algorithm or guard written twice,
     each citation on a function that only calls another, each new helper called once that
     none of code.md's reasons keeps, and each guard that states the rejected range
     (`x <= 0.0`, which NaN passes). A second copy may sit in another module. To find it, the
     checker searches the repo for the formula's name and its form;
   - **looks for bugs against the method itself**, because comparing old with new cannot see
     a bug both share. Example: one overflow sat in both versions of a module, so no
     comparison showed it;
6. settles the writer's open questions from the code where it can;
7. reports "location: problem -> fix (how checked)", and what it did not check.

**The cold reader** is [write.md's reader](write.md#1-the-reader): a fresh reader given
one copy of the text in an empty folder and questions whose answers the person running the
check already knows. It tags each answer ([the tags](#3-the-cold-read-prompt)), and so finds
the gaps. It cannot tell a true sentence from a false one, so it does not replace the checker.
Run it on three copies:

- **whole:** the whole text. A question on a detail or an edge is asked here only; an answer
  found in "Limits" is STATED;
- **opening:** a copy cut where its first read ends (a spec's "Read this first"; a guide page,
  before its reference layer), asked only about the core ideas. This copy finds most gaps: a
  text can answer every question somewhere and still lose its reader on the first screen;
- **segment:** the writer's core-ideas list (the shared context) plus one section a reader jumps to:
  the section a revision changed, or one the opening sends a job to. It checks that the section
  stands on the shared context alone, so no section restates the opening.

Only a MISSING answer is a *gap*: close it where the reader needed it, with the fewest words.
Mend a PIECED answer by a move or a pointer, never a second statement. ELSEWHERE to the glossary
or an earlier guide page is no fault: the reader has read them. Then ask the same questions again.
The tags are the reader's own, so one tag moving means little.

**The trim** runs on every text, guide page, spec and code, in every round: a fresh agent gets the
core ideas, what the readers needed most, and [the trim prompt](#3-the-cold-read-prompt). A
cut stays when nothing moved (code) and the next round's readers tag no answer worse. Example:
merging two helpers was undone, because each sits with its own step; a module trim cut the two
lines its code readers wanted most, and the checker put them back.

The checker's findings, the readers' gaps and the trim's cuts go back to the writer together.
Another round follows while any finds a false statement, a lost fact (a removed statement with
no new home), a MISSING answer or a cut that stays. A later round goes to the same writer,
resumed; checkers and readers are fresh every round. A last round of clause-sized fixes gets no
new checker: the lead reads its diff against the checker's fix lines and redoes each number it
touches. After three rounds the lead stops and reports what remains.

**The judge** runs once on every text, after the stop rule holds and before the owner reads: a
fresh agent, never the writer or the checker, compares the version before the cycle with the
version after it, with the code open. It gets the files and [the judge
prompt](#3-the-cold-read-prompt), never anyone's reasoning. It reads what the last round
changed, which no checker may have: on one guide page it found one false statement and five lost
facts, all made by the last round's cuts. A FALSE or LOST finding goes back to the writer, and
the same judge, resumed, confirms the fix. Its view of what caused each harm goes to the owner
as a proposed readability rule edit.

## 2. Example questions

Write about a dozen for a whole text, ten for an opening and five for a segment, each with the
answer you expect and its source (tested output, the code, the acceptance numbers). A question
that asks for hand work gives every input the sum needs. Mix recall (can the reader find it?),
reasoning (can they apply a rule to a case?) and intuition (can they say it in their own words,
or predict what a change does?).

Each question below has caught a real gap. Ask the ones marked *Always*; choose the rest by
the text, filling in the `<placeholders>`.

**For a guide page or a spec**

| Question | What it catches |
| :-- | :-- |
| Always, opening only: "List, in order, what the method does." | An opening that never shows the method in order. |
| Always, opening only: "In at most 12 lines, what does a reader of any section need to know?" | An opening that leaves no whole picture. Compare with the writer's core ideas: one the reader misses is a gap; one it adds belongs in the list or is a cut. |
| Opening only (a spec): "List, in order, what gets built." | A pointer to a later section in place of the answer. |
| "Why is `<step>` needed: what goes wrong without it?" | A step with no reason given. |
| "What does `<number>` mean, and what is it measured against?" | A label standing in for the meaning; "lower" than nothing named; unlike compared with unlike. |
| Always, whole only: "`<edge>` happens (an empty input, a truncated file): what does the code do?" | An edge described and never decided: the most common MISSING, and every MISSING on ten whole specs. |
| "Work `<rule>` by hand on `<case>`." | A rule that cannot be worked by hand. |
| "Raise `<knob>`: what changes, and why?" | A knob with a default and no effect. |
| Always: "What does the text say twice?" | Repeats; cutting them took one guide page from 649 lines to 246. |
| "At which sentence would you have stopped reading, and why?" | An opening or a section that gives no reason to read on (write.md's [direct voice and scannable text](write.md#4-what-a-reader-stumbles-on)). |
| Segment only: "Using this section alone, do `<the job it serves>`. What did you need that it did not give?" | A section that leans on another without saying so. |

**For code** (the reader gets the guide page's steps, the module, and any helper module the steps
cross into)

| Question | What it catches |
| :-- | :-- |
| Always first: "For each step of the guide page, which function does it, found by name?" | Steps with no function of their own: the rewrite's target list. |
| "In `<step>`'s function: its sub-steps in order, with the line that does each." | More moves in the code than sub-steps on the guide page (seven moves for five sub-steps). |
| "Which formula or guard is written twice, and which function cites a source it only calls into?" | One formula in two forms (a distance as a norm and as a root of a sum); the checker asks it of the other modules too. |
| "`<function>` raises part-way: what state is left changed?" | State changed before a step that can raise (it was a real leak). |
| "`<edge>` (a tie, an empty input): what happens, and where is that decided?" | A rule in neither the docstring nor the guide page (two entries tied for the maximum). |
| Always last: "List the lines you read more than twice, and what made each hard." | Index tricks a comment did not rescue. |
| Always last: "List each name that did not say what the thing is, with what you first took it to mean." | Names read as something else: `decided` as booleans, `linking` as a mode. |

Ask questions. A reader asked only "where did you stumble?" returned a hundred places, few of
them the owner's. A reader's overall score out of five does not move between rewrites; compare
the MISSING answers and the two closing lists.

**For the writer's own pass**, section by section, in order, before the checker sees the text:

| Question | Rule |
| :-- | :-- |
| "Which lines of the opening does no core idea need? What does it say twice, and what does `--repeats` list?" | write.md's [say a thing once](write.md#4-what-a-reader-stumbles-on) |
| "Is each term and symbol defined before its first use, or linked, and used in one sense?" | write.md's [one word per concept, define a term](write.md#4-what-a-reader-stumbles-on) |
| "Is the order the reader's: the order of the work, or of the method? Do the headings alone tell it?" | [write.md's first read](write.md#3-the-first-read) |
| "Which sentence did I read twice? Say it plainly." | write.md's [one point per sentence](write.md#4-what-a-reader-stumbles-on) |
| "Compared with the saved copy, what got clearer, what was lost, and is it shorter?" | [the order of work](#1-the-order-of-work-and-the-checks), checker step 2 |

## 3. The cold-read prompt

Give each of [the three copies](#1-the-order-of-work-and-the-checks), in an empty folder, to a
fresh reader with this prompt, the tags below and your questions. `<project>` is one line on
what the repo is, from the project file.

```text
You are a first-time reader of one <guide page | spec | module> of <project>. You know <the project
file's reader>. You have never seen the code. Read exactly one file, once, all of it:
<path><, in reads of 300 lines: 1-300, then 301-600>. <Opening only | Shared context and one
section only: the rest is withheld on purpose.> Open nothing else. Answer each question from
the text alone, in one to three sentences, and cite the lines you used. Where the text does
not let you answer, write "the text does not say" and name what is missing; do not fill a gap
from what you know. Tag each answer as the table below says. End with the counts, and the one
thing you most wanted to be told and were not.
```

| Tag | The answer was | For code |
| :-- | :-- | :-- |
| STATED | said at one place, or one link away in this text | said by a name or a docstring at the place the question points to |
| PIECED | combined from lines far apart, or inferred | followed across lines or functions |
| ELSEWHERE | not in this text, but the text says where | only on the guide page, not in the code |
| MISSING | not in what the reader was given | not in the guide page or the code |

- **Long files.** A reader stops reading one file at about 400 lines. It never sees the rest and
  tags those answers MISSING. For a longer file, give the line ranges in the prompt.
- **Wrong answers.** Check each one against the text before changing anything: the reader may
  be wrong.

The trim prompt, for any text:

```text
Trim one <guide page | spec | module> of <project>, <path><, which follows <guide page>>. Its
core ideas: <the list>. Keep what its readers needed most: <list>. Ask of each section or
function, longest first: what does it say twice? In the opening, which lines does no idea need?
Cut those. Keep every heading, public name, behaviour, argument a call fails or goes wrong
without, qualifier that makes a claim true, and printed line a sentence uses<, one function per
guide page step, and related functions together; inline a helper of a few lines called once>. Write
the copy to <out>, run <the gates>, and list each cut with its line count and the idea you
checked it against. Then list each backticked name the original holds and your copy does not,
and find again the first use of each bold term.
```

The judge prompt, for any text:

```text
Judge whether a revision of one <guide page | spec | module> of <project> improved it, and find its
side effects. Before: <path>. After: <path>. The code: <files>. The aims: the readability
rules' README. The reader: <the project file's reader><; for a spec, also its builder>.
You are not told what the writer intended. Answer in order:
1. Verdict: better, worse or mixed, for a newcomer reading the first screen, and for a
   practitioner with the code open.
2. Each readability aim: met, partly or not, with one line of evidence.
3. Section by section: the changes that help and those that hurt, with before and after lines.
4. Side effects, each tagged FALSE (with the code line), LOST (say if a pointer still reaches
   it), ORDER, LINK or VOICE.
5. Causes: the rule or step behind each harm, and the edit you would make to it.
Write the report to <out>; return the verdict, the aims, each FALSE and LOST, and each rule
edit, in 40 lines at most.
```
