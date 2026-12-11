# CLAUDE.md

This repo is the readability plugin: rules in `rules/`, two checkers in
`src/readability_checks/`, and four skills that point into `rules/`. Other repos install it and
add one project file of their own. Read [`rules/README.md`](rules/README.md) first.

## Non-negotiables

- **The checkers are standard library only, on Python 3.11.** A hook runs them with no
  environment, on macOS, Linux and Windows (Git Bash, no Node). No third-party import in
  `src/`; pytest, ruff and mypy are dev tools.
- **A rule lives in one file.** The skills, this file and the README point at a file or a named
  heading, never repeat a rule, and never cite a rule or section number.
- **The rules hold in any repo.** A rule or example that needs one field's knowledge goes in
  that repo's project file, not here. Each rule file ends a revision shorter, but for new
  coverage counted apart.
- **A check is named, never numbered**, and documented once, in its checker's docstring.
- **An optional check is off until a repo's configuration turns it on.** A test shows it off
  with no configuration.
- **The gates pass before you say you are done**: the steps of `.github/workflows/ci.yml`,
  run in order (`uv run ruff check`, …, `uv run pytest`).

## Changing a rule

Edit the rule file with `/readability:write`, then run `/readability:check` on it: the same
cycle these rules ask of any text. The existing examples come from radar-forge, a radar library.

## Changing a checker

Add the test first, named by the property it asserts. Then prove nothing moved for an existing
user: run old and new on a repo that uses the checker, and compare the findings.

## Where things are

| Path | What |
| :-- | :-- |
| `rules/` | The rules; `README.md` says which file serves which job |
| `src/readability_checks/check_text.py` | `readability-text`: link, anchor, control; `--repeats` |
| `src/readability_checks/check_code.py` | `readability-code`: the Python checks and their configuration; `--measure` |
| `tests/` | One test module per checker |
| `skills/<name>/SKILL.md` | The four skills, `/readability:<name>` |
| `templates/` | The project file and configuration `/readability:setup` starts from |
| `CONTRIBUTING.md` | What an outside contributor sends, and how |
| `.claude-plugin/` | The plugin and marketplace manifests |
| `.github/workflows/ci.yml` | Every gate, defined once, run on Linux, macOS and Windows |
