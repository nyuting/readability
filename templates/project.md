# Readability: this repo's part

`/readability:setup` wrote this file from the readability plugin's `templates/project.md`; edit
it by hand or run setup again. The plugin's rules hold in any repo; this file says what they
leave to this one, and wins where the two differ.

<!-- Template only: each "Example:" is the value in radar-forge, the radar library these rules
came from. Setup replaces each with this repo's value and deletes this comment. -->

## The project

<One line on what the repo is.>
Example: "radar-forge, a radar workbench for research and education: the field's established
best methods with correct, cited maths, in plain code."

## The reader

<Who reads the guide pages and the code, what they know, and what they have not met.>
Example: practitioners, interns and students. They know Python, NumPy, the glossary and what
the earlier guide pages teach; they have not met the guide page's subfield.

## The owner

<Who reads last and decides.>
Example: the maintainer, who reads a new module's guide page before its code is written.

## Where each explanation lives

| Kind | Here |
| :-- | :-- |
| Concept and tutorial | <the guide pages, their sections in order, and one guide page that shows the voice> |
| Guide page examples | <the test that runs them and compares their output> |
| Reference | <docstrings, in which style> |
| Spec | <the specs folder> |

Example: guide pages are `docs/user-guide/NN-topic.md`, with the sections "What this stage
does", "Quantities and equations", "How it works, step by step", "Try it", "Try it in a
scenario", "Things that look like bugs and aren't", "Limits" and "References";
`tests/test_conventions.py` runs each guide page's examples; docstrings are lean NumPy style; specs
are in `spec/`. `docs/user-guide/06-tracking.md` shows the voice.

## The glossary

<Where each word the repo owns is defined, with the word other libraries use.>
Example: the "Notation" section of `docs/user-guide/README.md`.

## Related work

<The standard texts and leading libraries a method is compared with.>
Example: each guide page's "References", and the "Related work & references" section of
`README.md` (Stone Soup and FilterPy for tracking).

## The gates

| Gate | Command |
| :-- | :-- |
| Fast | <lint, types, the two readability checkers, the fast tests> |
| Full | <the whole suite> |

Example: the pre-push hook runs lint, types, the two checkers and `make test-fast`; `make check`
is everything CI runs.

## Its own rules

<What holds in this repo only. "None yet" if none; a long set may sit in a file beside this one,
linked from here.>
Example: units (SI, with the unit in the name; decibels only at the API boundary); data layout
(a data cube is `(n_pulses, n_samples)`); spelling (British); the exemplar module (`dsp.py`).

## Commit scopes

<The scopes `commit.md` leaves to the repo, or "any part of the repo, in its own word".>
Example: the package's modules (`dsp`, `tracking`, `pipeline`, `figures`), and `deps`, `hooks`.

## Lessons

<Each a clause or an example, under the rule it belongs to. Empty at first.>
