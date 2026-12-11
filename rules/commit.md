# Commits, branches and pull requests

A commit message and a pull request are text with a reader: someone who has the history and
the diff, and none of the talk that produced them.

## Commit subject

`<type>(<scope>)?!?: <summary>`, the Conventional Commits format, so a changelog can group by
type: at most 72 characters, imperative ("add", not "added"), lowercase after the colon unless
a proper noun, no trailing period. Say the change, not the file.

Types: `feat` (new capability), `fix` (a bug, or a corrected number), `docs`, `style`,
`refactor` (no behaviour change), `perf` (state the speed-up), `test`, `build` (packaging,
dependencies), `ci`, `chore` (tooling, hooks), `revert`. The scope is optional: the part of
the repo the change touches, in the repo's own word for it. A repo that fixes its scopes
lists them in its project file.

Examples, from a radar library:

```text
fix(propagation): correct the 1/R^4 term in the range equation
perf(raytracing): batch ray casts, 8x faster on the highway scene
```

## Commit body

- **Say why**, when the subject does not.
- **A changed number** gets what it was, what it is now and the source that says so; a
  corrected citation, its evidence; a changed tolerance, its reason.
- **A breaking change** takes `!` after the type or scope and a `BREAKING CHANGE:` paragraph
  saying what callers must do.
- **One kind of change a commit**: a bug fix apart from a rewrite, with a test that fails
  before it; a fix to a spec apart from the code that follows it.
- Trailers (`Closes #42`, `Co-Authored-By:`) go last.

## Branches

`<type>/<short-kebab-summary>` (`fix/empty-input-crash`): the name says the change, and the
branch is short-lived. Rebase on the main branch before review; once review starts, push
follow-up commits instead of rewriting, so a reviewer sees what changed.

## Pull requests

- **The title is a valid commit subject.** Where a repo squash-merges, the title becomes the
  subject on the main branch and the description its body.
- **The description says what changed, why and what to check**, with the source for any new
  method.
- **What happened on the way** (counts, rounds, "so far") goes here, never in a guide page or a
  docstring.
