# readability

These rules keep a repository readable for people: its aims, the rules for text and code, the
checks, and the skills that point here. The work runs in [check.md's
order](check.md#1-the-order-of-work-and-the-checks): the guide page (a page of the repo's user
guide) or spec first, then its code, each tested until a round finds nothing false, lost or
MISSING; the owner, who maintains the repo, reads; then review. Read this file, then the project
file, then the one file below for the job in front of you.

## The aims

Writing respects the reader's time and attention. Reading is crisp, effortless and pleasant.
Every statement is true, and honest about what it leaves out or does not know. The reader
leaves with a mental model to act on: to question, build and explore further. There is no
more to read than the reader needs, so more time goes to learning, research and review.

For text, each aim held by write.md's [rules](write.md#4-what-a-reader-stumbles-on):

- **Short**: the fewest lines that carry every core idea, and each revision shorter.
- **Each fact in one place**: one home, pointers elsewhere; each kind of explanation in its
  own place (write.md's [where each explanation lives](write.md#2-where-each-explanation-lives)).
- **One word per concept**, in **a direct voice**.
- **The takeaway first**, the detail after; the headings alone tell the story (write.md's
  [first read](write.md#3-the-first-read)).
- **Each step follows from the last**, with why beside how.
- **True**: each number has a source, and a test compares each example's output.

For code:

- **Short and simple**: the fewest lines that carry every core idea, a function on one screen
  (code.md's [reading line by line](code.md#62-reading-line-by-line), check.md's
  [trim](check.md#1-the-order-of-work-and-the-checks)).
- **The method reads off the code**: one function per step of the guide page, in its words; each
  formula and guard written once, each source cited where the code implements it
  (code.md's [reading the code](code.md#6-reading-the-code)).
- **Names say what a thing is**, with its unit where it has one (code.md's
  [naming](code.md#2-naming)).
- **The established best method, correct and cited**: the one the field's standard texts and
  leading libraries establish, each formula matching its source (check.md's
  [order of work](check.md#1-the-order-of-work-and-the-checks)), a speed claim measured
  (review.md's [audit](review.md#5-auditing-existing-code)).
- **Tests check against a known answer** (test.md's
  [what a test checks against](test.md#2-what-a-test-checks-against)).

A spec is text, and the text aims hold for it.

## Which file does what

| File | Read it when you are |
| :-- | :-- |
| `README.md` | new here |
| [`write.md`](write.md) | writing or revising a guide page, a spec or a plan (`/readability:write`) |
| [`code.md`](code.md) | writing code in any language; its [reading the code](code.md#6-reading-the-code) makes a module follow its guide page |
| [`python.md`](python.md) | writing Python: docstrings, typing, errors, NumPy, pytest |
| [`check.md`](check.md) | checking a guide page, a spec or code, or running a cold read (`/readability:check`) |
| [`test.md`](test.md) | writing or judging tests |
| [`review.md`](review.md) | reviewing a PR, auditing or refactoring code (`/readability:review`) |
| [`commit.md`](commit.md) | committing or opening a PR |

The checkers, `readability-text` and `readability-code`, print each failure with its fix and
where the check is documented; `--repeats` and `--measure` report what to cut.

## The project file

Each repo that adopts these rules holds a file of its own, `readability/project.md`
(`/readability:setup` writes it from `templates/project.md`). These rules say "the reader",
"the glossary" and "the gates"; the project file says who, where and which:

- **The project**: one line on what the repo is, for the prompts in check.md.
- **The reader**: what they know, and what they have not met.
- **The owner**: who reads last and decides.
- **Where each explanation lives**: its guide pages, specs, docstrings and examples, and the
  test that runs a guide page's examples.
- **The glossary**: where each word the repo owns is defined.
- **Related work**: the standard texts and leading libraries a method is compared with.
- **The gates**: the commands that check a change, fast and full.
- **Its own rules**: what holds in this repo only (units, data layout, a spelling), and its
  commit scopes.
- **Its lessons**: each a clause or an example, filed under the rule it belongs to.

Where the project file and a rule here differ, the project file wins: a repo fits a rule by
replacing it there, under its bold first words, and never edits these files. A long set of its
own rules may sit in a second file, linked from the project file and read with it.

## Where a lesson goes

A reader's stumble or the owner's correction becomes one clause, or one example, in the rule it
belongs to: in these files when it holds in any repo, in the project file when it holds in one.
Nothing outside these files
repeats a rule: CLAUDE.md, the skills and briefs point at a file or a named heading, never at a
rule or section number, which no check keeps current.
