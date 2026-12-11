---
name: setup
description: Adopt the readability rules in this repository, or update how it uses them - write its project file (reader, owner, glossary, gates, own rules), its checker configuration, and the CLAUDE.md lines and gates that point at them. Use when asked to set up, adopt, install or configure readability in a repo, or when another readability skill finds no readability/project.md.
---

Read `${CLAUDE_PLUGIN_ROOT}/rules/README.md` first: its "The project file" section says what
the file holds.

1. **Read the repo**: its README, CLAUDE.md, build file, CI, hooks, docs and tests. Note its
   language, where explanations live (guide pages, specs, docstrings), any glossary, the
   commands that check a change, any rules it already writes down, and its commit scopes from
   `git log`.
2. **Ask the owner** only what the repo does not say: who the reader is and what they know;
   who reads last; the related libraries a method is compared with. One question each, with
   the answer you would give.
3. **Write `readability/project.md`** from `${CLAUDE_PLUGIN_ROOT}/templates/project.md`.
   Replace each placeholder and each radar-forge "Example:" with this repo's value, leave no
   example behind, and delete the template's comment. Move a rule the repo already holds
   elsewhere into it only if the owner agrees; otherwise point at it. Keep it short: a section
   the repo has nothing for says "none yet". Show the owner the file before writing it.
4. **Configure the checkers.** For a Python repo, add `[tool.readability.code]` to
   `pyproject.toml`; otherwise write `readability.toml` at the root. Start from
   `${CLAUDE_PLUGIN_ROOT}/templates/readability.toml`, turn on only the checks the repo already
   meets or asks for, and run both checkers (the commands are in the template). Report what
   each finds; fix nothing without the owner.
5. **Point at it from CLAUDE.md**, adding nothing that repeats a rule: one line saying that
   writing, checking and reviewing follow the readability rules and the project file, and a
   row for `readability/project.md` in its "Where things are" table. If CLAUDE.md has no such
   table, propose one.
6. **Propose the gates**: the two checkers in the pre-commit hook or CI, beside what runs
   there now. In a Python repo that uses uv, add them as a dev dependency
   (`readability-checks @ git+https://github.com/nyuting/readability`; the lock file pins the
   commit) and call `uv run readability-text` and `uv run readability-code`; elsewhere, the two
   `uvx` commands in the template. Show the lines; add them only when the owner says so.

Hand back the files written, each checker's findings, and the owner's open choices.
