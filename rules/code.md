# Code: the judgement calls

These rules were learnt in a radar library written in Python. Some matter most in numerical
code: a unit in a name, a citation for an equation, a reading that may be missing. Your repo's
`readability/project.md` adds the repo's own rules. Where a rule here does not fit, that file
names it by its bold words and gives the repo's rule instead. `/readability:setup` writes the
file from `templates/project.md`.

The tools enforce what they can: the project's linter and type checker and, in a Python repo,
`readability-code` (`comments` and `module-length` run with no configuration, the rest when the
repo's configuration names them). This file gives the judgement calls a tool cannot make, which
[review](review.md) checks, in any language; [python.md](python.md) adds Python's. Its examples
use Python's words: read "docstring" as your language's doc comment, and `snake_case` as its
naming style. When a judgement call turns out to be checkable, add it to a checker or a test
rather than writing more prose.

## 1. The audience rule

The code is read by people learning the field as well as by experts. When clarity and
cleverness conflict, clarity wins. Name the intermediate quantities of a derivation after the
symbols in the cited reference, so a reader holding the source can follow along.

## 2. Naming

- **Counts are `n_`-prefixed** (`n_samples`, `n_retries`), and, in array code, shape annotations
  use the same names.
- **`_index` is a position** in an ordered sequence (several are `_indices`); `_id` is a key
  that survives reordering. Never index an array with an id. Never write `_idx` or `i_`: a name
  is spelt out, and one spelling can be searched.
- **A quantity's name carries its unit** where it has one (`timeout_s`, `length_m`, `gain_db`),
  so a mix-up shows in the name. In Python, the optional `unit-suffix` check holds it for
  parameters whose first word is in its table of quantities; review holds locals and the rest.
- **Single letters only where they are the cited reference's symbol**, inside a function whose
  docstring maps them, never as a public parameter. Where a quantity has a word and a symbol,
  the name is the word (`threshold_factor`, not `alpha`) and the docstring gives the symbol once.
- **Verb-first names for actions** (`estimate_`, `export_`), noun names for returned quantities
  (`mean_latency_s`). A verb keeps one meaning across the package.
- **Name a thing for what it does or holds**, not who it is for (`visualisation`, not `teaching`).
- **Names that go together match across modules**: if one module has `parse_date_from_header`,
  the other has `parse_date_from_filename`, not `filename_to_date`.
- **Where two names look alike, say how they differ before using either.** Example: a repo has
  a `Scheduler` and a `JobScheduler`. `JobScheduler`'s docstring opens with what it does: "Builds
  a `Scheduler` and hands it each batch."
- **Prefer the field's current name**: the one recent papers and the leading libraries use. The
  glossary records it with its source. A coined or older name loses, unless renaming it would
  break a released API.
- **Never reuse a term the field or the repo already owns.** Example: the repo's `batch` is
  the rows one call reads, so the rows one worker holds get another name, `chunk`.
- **One word per concept**, in names, docstrings, comments and guide pages, the glossary's word
  (write.md's [one word per concept](write.md#4-what-a-reader-stumbles-on)).
- **Never shadow** a parameter, builtin or module with a local or loop variable.

## 3. Comments and citations

Comment the **why**, never the what. Mark a deliberate deviation from the reference, or an
approximation, so the next reader can tell it from a bug. A lint suppression is a last resort
and names its rule and reason on the same line. A comment describes the code as it is now, not
the commit that changed it.

Where code implements a published method, **cite the source, once**:

- **The module** lists each work once.
- **The function that implements the method** cites the section or equation, and names the
  section's subject if the sentence does not. Example: "Cormen et al. [1], §22.3, depth-first
  search".
- **A function that only calls another** cites nothing.

One symbol per quantity: the glossary's.

### 3.1 Checking a citation

A citation passes only if the record matches the publisher's (authors, title, venue, pages,
year), the cited section or equation number can be seen in the source or its table of contents,
and that section's subject supports the sentence. Evidence is the source, its scanned contents,
or the publisher or Crossref record; memory and search summaries are not. If the number cannot
be seen, cite the level you can see or remove the citation, and list each coarsened or removed
citation for the owner, who may hold the source. Every listed reference is cited in the text.
The commit message records each correction with its evidence.

## 4. Errors

- **Guards first.** Validation is one block at the top; the computation follows uninterrupted, so
  code that mixes the two is harder to read.
- **Who guards an argument.** A function that takes a setting (a size, a period, a count) raises
  on a bad one, and the error names the parameter as the caller wrote it, such as `n_samples`.
  Guards that several functions share live in one module. A function that is only a formula
  guards nothing: its module docstring says so, and its callers guard.
- **A reading may be missing; a setting may not.** A missing measured value (NaN or null) stays
  missing through the computation: nothing fills it in. An infinite reading is refused.
- **A guard states the range it accepts.** Write `if not (abs(x) <= 90.0)`, not
  `if abs(x) > 90.0`: every `<`, `<=`, `>` or `>=` with NaN is false, so NaN fails the first
  and slips past the second. Guards run before any warning.
- **The message says what is wrong and what is expected.** Warn, not raise, for a recoverable
  condition the user should know about.
- **Never clamp a value or drop data silently**, and never guess at an unknown kind: choose by
  kind through a table. Example: with `READERS = {"csv": read_csv, "json": read_json}`,
  `READERS[file_format]` raises on `"xml"`; `else: read_json(path)` hands the XML file to the
  JSON reader.
- **Raise your own error at a module boundary**, chained to the cause.
- **An error leaves the state as it was**: a function that changes several objects finishes or
  restores them all before re-raising.

## 5. Modules

- **One coherent concept per module.** In Python, `module-length` warns past 500 lines and
  fails past 800, unless the repo sets other limits.
- **A module that computes returns its values**; a script prints, logs, times and writes them
  (in Python, the optional `no-io` check).
- **Modules split out of one** may become a package named for what they share.
- **No module imports another's private name.** A name two modules need becomes public or
  moves to a module both import.

**Write only what the task needs.** Before you write a function, look for one that does the job:
in the repo first, called the way its other callers call it, then in the standard library and
the libraries the repo already uses. An option, a wrapper or a configuration key waits for its
first user. Example: a loader asked to read one file format takes a path, not a `file_format`
option with one value. A guard is not extra: a shorter version never drops one
([errors](#4-errors)).

## 6. Reading the code

The method is hard enough; the code around it should not add to it. A reader with the
guide page open finds each step's function by name, and each line reads on its own.

### 6.1 The guide page finds the code

The guide page names each function; the code never names the guide page's parts. The guide page
can then be reordered or retitled and no docstring goes stale.

1. **One function per step, named in the guide page's words**; its body shows the sub-steps as
   named lines, in the guide page's order. Example: a step titled "Parse and validate" gets
   `parse_and_validate`, not `_validate`. Where the guide page's word and the code's differ,
   rename whichever is worse until they match. The field's word wins (write.md's [one word per
   concept](write.md#4-what-a-reader-stumbles-on)). A public name is not renamed: list it as a
   proposal for the owner ([rulings](#63-rulings-from-code-rewrites)).
2. **Related functions sit together**: a formula beside its inverse (`encode` beside
   `decode`), and the functions for one kind of thing. Within a group, follow the guide page's
   order, unless the code reads better in another: a function comes before one defined from
   it, such as `variance` before `standard_deviation`. The writer
   of a rewrite does not settle the order alone: an agent that has not seen the writer's choice
   says which order reads better, and the better reason wins (check.md's [confirm with a fresh
   agent](check.md#1-the-order-of-work-and-the-checks)).
   A reader finds a step by its function's name, not by its place in the file.
3. **A module points at its guide page once**: its docstring holds a summary line, the guide
   page's path and the references, and at most three lines on what its functions share that no
   one docstring can hold. No other mention of the guide page (a step title, a section name, a
   page number) in a docstring or comment, and no section comments: the names group the code. A
   module with no guide page says what it models in place of the path. In Python, it sits in the
   optional `page-named` check's `planned` list, beside the guide page planned for it.
4. **A name means one thing within a module.** Example: `key` was a dictionary key in one
   function, a sort key in the next and a column name in a third; a reader took them for one
   thing.
5. **A rewrite proves that nothing moved** (review.md's [refactors](review.md#6-refactors)):
   - **Before the first edit, save** the public names and signatures; each step's outputs, for
     one case per kind of input the module serves; and the outputs on seeded inputs that reach
     every branch.
   - **After the last edit, compare** new with saved, byte for byte, with the random
     generator's state and the text of every warning and error.
   - **A private function you removed** is proved through its caller.
   - **Report** zero differences, or each one explained.

### 6.2 Reading line by line

- **Name what the reference names.** A line that needs a comment to say what it computes needs a
  name instead. An intermediate the reference names gets that name
  ([the audience rule](#1-the-audience-rule)); a formula it writes on one line stays one
  expression: a name for each term adds lines, not meaning. In array code, nested indexing goes
  one level deep: `names[group_of[kept_rows]]` becomes `kept_groups = group_of[kept_rows]`, then
  `kept_names = names[kept_groups]`.
- **A private helper needs a reason**: a few lines called once read best in the caller. A
  function for one of the guide page's steps is not a helper. Keep a helper when one of these
  holds:
  - **Two callers.**
  - **It hides a hard step behind a name.** Example: `count_per_group` holds a sort and a
    cumulative sum; its caller reads the name and moves on.
  - **It holds the guards** of a function that already does two other jobs.
- **Write each formula, algorithm and guard once**, in the public function that owns it.
  Every other function calls it, private helpers too, with other arguments if need be. Example: one
  function computed a distance as a norm, another as the root of a sum of squares, and the
  results differed in the last digits. A second form kept so that no output changes says so in
  a comment.
- **A list that must match a record's fields is built from the fields**, or a test pins it.
  Example: a list written by hand missed a field, so an input that set only that field had
  no effect.
- **In array code, a comment does not rescue an index trick** (a sort with a cumulative sum, a
  split that relies on memory order): name the intermediate, or call a helper whose name says
  the result. A vectorised line that a cold reader explains wrongly ("what does this line
  compute, and what shape?") gets a worked example of three to five elements, run as a tested
  example (in Python, a doctest) or a guide page block.
- **Spell names out.** `old`, `mine`, `holds` and `o` say nothing; a single letter is a cited
  symbol ([naming](#2-naming)).
- **A function fits on a screen**: at most about 40 statements, counting those inside each loop
  and branch, and 6 required parameters. A parameter with a default, or one an interface
  requires, does not count.
  Parameters that travel together become one immutable record.
- **Split by job, not by a line limit**: a limit in one brief left a function with six jobs.
  Always split deciding from acting: one function returns the stale files, another deletes
  them.
- **A file reads top-down**: the public function, then its helpers in the order it calls them.
  A type comes before the first function whose signature names it. A private constant with one
  user sits above that user.
- **Don't pack values into keys or orders.** Two indices packed into one integer
  (`row * width + column`) hide both; use a tuple or a small record. A later step that needs an
  order sorts by a named key; it never relies on the size of a label or the order of a map.

### 6.3 Rulings from code rewrites

- **A guide page's steps spread over several modules**: the guide page names the module beside
  each step.
- **Two functions that want the guide page's word**: the one that does the guide page's step
  keeps it; the other is named for what it does ([a name means one
  thing](#61-the-guide-page-finds-the-code)).
- **Two variants of one formula, chosen by an `if`**, need no name each: a comment on each
  branch that names the variant and cites it is enough. Example:
  `if years < 1:  # simple interest, [1] eq. 2`, then `else:  # compound interest, [1] eq. 3`.
- **A module that grew**: in Python, `readability-code --measure` counts where the lines went
  (code, docstrings, comments, blank lines, helpers called once). New coverage and names spelt out
  stay; repeats, banners and helpers of a few lines called once go. Example: one module grew
  from 637 to 702 lines with banners and three new such helpers, then fell below 637.
- **A rewrite may change a private function's parameters**: its tests follow, and it is not a
  difference to report. Only a public signature is a contract.
- **A value returned only for the tests** stays, and its docstring says so: "Returned for the
  tests."
- **A rename** starts from a table: old name, new name, the field's name with its source, where
  it applies, and what to leave alone. It ends with a search of the code, the guide pages and the
  specs for each old name, and for a changed rule's old wording. A submodule that a spec or
  code outside the package names is public: a writer does [not rename
  it](#61-the-guide-page-finds-the-code).
- **A rewrite that finds the guide page wrong** fixes it in the same change.
