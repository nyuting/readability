# readability

Rules, checks and Claude Code skills that keep a repository's guide pages, specs and code
written so a newcomer can follow them and a practitioner can learn from them.

The aim is work that is both state of the art and simple: the established best method for
every step, correct and cited, in the fewest lines that carry it. You write each fact
once, for one named reader, and the code follows the guide page that explains it. Fresh AI
agents then test each text before you read it: a checker with the code open finds what is
false, and cold readers with the text alone find what is missing.

The rules and the Markdown checker work in a repo of any language; the code checker and one
rule file are for Python. Each repo adds one short file of its own, the project file.

## Install

In Claude Code 2.1.275 or later:

```text
/plugin install readability --marketplace nyuting/readability
```

On an older version, add the marketplace first:

```text
/plugin marketplace add nyuting/readability
/plugin install readability@readability
```

The checkers need only Python 3.11 and [uv](https://docs.astral.sh/uv/); run them from inside
the repo you check:

```text
uvx --from git+https://github.com/nyuting/readability readability-text
uvx --from git+https://github.com/nyuting/readability readability-code
```

## Adopt it in a repo

1. Run `/readability:setup`. It reads the repo and asks you what it cannot find: who your
   reader is, and who reads last. It writes the project file, `readability/project.md`; the
   checkers' configuration, in `pyproject.toml` or a new `readability.toml`; and one line in
   CLAUDE.md that points at them. It changes no other file.
2. Read the project file: your reader, the owner, where your glossary lives, the commands that
   check a change, and the rules and lessons that hold in your repo only.
3. Add the two checkers to your pre-commit hook or CI. In a Python repo that uses uv, add them
   as a dev dependency, `readability-checks @ git+https://github.com/nyuting/readability`:
   `uv lock` pins the commit, and `uv run readability-text` and `uv run readability-code` then
   run offline once synced. Setup shows you the lines and adds them only when you say so. The
   checkers are plain Python and finish in seconds: a hook or CI runs no agent and spends no
   tokens. The skills run only when you ask.

Where a rule does not fit your repo, write your own in the project file under the rule's bold
first words: the project file wins, so you never edit the plugin's rules.

Then ask for the work by name:

| Skill | Use it to |
| :-- | :-- |
| `/readability:write` | write or revise a guide page, a spec, a plan, or code that follows a guide page |
| `/readability:check` | check a guide page, a spec or code for false statements, cold-read it, trim it or judge a revision |
| `/readability:review` | draft a review of a pull request for you to post, or audit existing code |
| `/readability:setup` | adopt the rules in a repo, or change how it uses them |

Write and check edit only the files you name, and none of the skills commits or posts.

## What each file is for

| Path | Holds |
| :-- | :-- |
| [`rules/README.md`](rules/README.md) | The aims, and which rule file serves which job |
| [`rules/write.md`](rules/write.md) | The reader, the first read, the 14 rules a reader stumbles on, and a plan |
| [`rules/check.md`](rules/check.md) | The order of work: writer, checker, cold readers, trim and judge, with their prompts |
| [`rules/code.md`](rules/code.md) | Naming, errors, comments, and code that follows its guide page, in any language |
| [`rules/python.md`](rules/python.md) | Docstrings, typing, errors and NumPy practice for Python |
| [`rules/test.md`](rules/test.md) | What a test checks against, and the ways it passes for the wrong reason |
| [`rules/review.md`](rules/review.md) | Reviewing a pull request, auditing and refactoring |
| [`rules/commit.md`](rules/commit.md) | Commit messages, branch names and pull requests |
| `src/readability_checks/` | `readability-text`: every Markdown link and anchor resolves, and no Markdown or Python file hides a control character. `readability-code`: Python comments, module length, and optional checks you turn on |
| `templates/` | The project file and checker configuration a repo starts from |
| `skills/` | The four skills, each a pointer into `rules/` |

## Similar tools

These tools do neighbouring jobs. Keep the ones you use.

| Tool | What it does | How readability relates |
| :-- | :-- | :-- |
| [Ruff](https://docs.astral.sh/ruff/) | Lints and formats Python | Assumed: `readability-code` checks only what a linter cannot |
| [mdformat](https://github.com/hukkin/mdformat), [markdownlint](https://github.com/DavidAnson/markdownlint), [Vale](https://vale.sh/), [lychee](https://lychee.cli.rs/) | Format and lint Markdown and prose; check links | Optional. Of links, `readability-text` checks only relative ones and their anchors; lychee also checks URLs |
| [Diátaxis](https://diataxis.fr/) | Splits documentation into tutorials, how-to guides, reference and explanation | The same four kinds, and the spec, in [write.md's where each explanation lives](rules/write.md#2-where-each-explanation-lives) |
| [Literate programming](https://www-cs-faculty.stanford.edu/~knuth/lp.html) (Knuth) | One source holds the explanation and the code | The ancestor of [the code follows its guide page](rules/code.md#61-the-guide-page-finds-the-code); here they stay two files, joined by names |
| [doctest](https://docs.python.org/3/library/doctest.html), [Sphinx's doctest](https://www.sphinx-doc.org/en/master/usage/extensions/doctest.html) | Run the examples in a text | The standard way to run a guide page's examples |
| [ponytail](https://github.com/DietrichGebert/ponytail) | Asks an agent for the least code that solves the task | Readability asks for code that is both simple and state of the art: a newcomer can follow it from its guide page, and it uses the established best method. It borrows one rule: write only what the task needs |
| [obra's Elements of Style skill](https://github.com/obra/the-elements-of-style) | Gives an agent Strunk's rules for any prose | Similar rules, in [write.md's what a reader stumbles on](rules/write.md#4-what-a-reader-stumbles-on); here [cold readers](rules/check.md#1-the-order-of-work-and-the-checks) also test the result |

A readability cycle spends several agent runs on one text. Making it faster, with fewer
tokens, is future work: [CONTRIBUTING.md](CONTRIBUTING.md#make-a-cycle-faster-or-cheaper)
says what to send.

## Where the rules come from

Each rule comes from a place where a reader stopped, in
[radar-forge](https://github.com/nyuting/radar-forge), a radar signal-processing library
written for interns and students; many examples still come from it. A lesson you learn that
holds everywhere comes back here, as an issue or a pull request: see
[CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

MIT.
