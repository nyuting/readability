# Writing: guide pages, specs and plans

A *guide page* is a page of the repo's user guide: the text that teaches one module or method to a
newcomer. What a repo adds to these rules, or replaces, is in its `readability/project.md`,
which `/readability:setup` writes from `templates/project.md`: its reader, its glossary, its
guide's sections and its own rules.

When a guide page, its spec and its code each explain a method in their own way, a newcomer guesses,
a reviewer digs for context, and a rewrite breaks an assumption nobody wrote down. The fix:
write each fact once, for one reader, in the fewest lines that carry it, and make the code
follow it. [Check.md](check.md#1-the-order-of-work-and-the-checks) tests what you write; the
owner reads last.

Read [the reader](#1-the-reader) first. A guide page follows every section below; a spec,
[the first read](#3-the-first-read) and [the rules](#4-what-a-reader-stumbles-on); a plan,
[a plan](#5-a-plan) and the rules; code follows code.md's
[reading the code](code.md#6-reading-the-code). A brief says "follow the readability rules'
`write.md` and `check.md`, and `readability/project.md`" and adds only the task's facts.

## 1. The reader

Writers, checkers and cold readers all work for the same reader:

- They know what the project file's reader knows: the language, its main libraries, the
  glossary and what the earlier guide pages teach. They have not met this subject.
- They have the text and nothing else: not the code, a later guide page, or the talk that
  produced it.
- They read the first screen, then decide whether to go on. Every line costs them time.

A spec has a second reader: whoever builds it later. They need every number, contract, decision
and acceptance criterion. Making a spec readable changes how these are told and drops none.

A cold reader tests a text on this reader and tags each answer (check.md's
[tags](check.md#3-the-cold-read-prompt)).

## 2. Where each explanation lives

| Kind | It answers | Where it lives |
| :-- | :-- | :-- |
| Concept | What is it, and why is each step needed? | A guide page's opening and its steps |
| Tutorial | Show me, with output I can rerun | A guide page's examples, run by the test the project file names |
| How-to | How do I do this in my case? | A guide page's "Choosing …" and worked cases |
| Reference | What does this function take and return? | Docstrings (in Python, python.md's [docstrings](python.md#2-docstrings)) |
| Spec | What will be built, in what order, and how will we know it works? | The specs folder, until the change that builds it deletes it |

A docstring does not teach the concept, and a guide page does not list every parameter. A
module's docstring is as code.md's [the guide page finds the
code](code.md#61-the-guide-page-finds-the-code) says. What happened on the way goes where
commit.md's [pull requests](commit.md#pull-requests) says; a past case stays only as a rule's
example.

## 3. The first read

**Start from the core ideas.** Before you write, list the text's core ideas in order, in at
most 12 lines, each true of the code: what a reader of any section needs, the first is always
what the text is about (item 1 below); the trim never cuts it, nor item 6, where to go next.
The opening carries these ideas and no others, and the list is what the checker, the readers
and the trim share ([check.md's order of work](check.md#1-the-order-of-work-and-the-checks)).

A guide page and a spec open the same way, a guide page's opening in at most 40 lines:

1. **What it is about**, in one sentence, in the reader's terms: what they want, or what goes
   wrong. The module path comes after. Example: "Your job failed halfway and you want to
   resume it, not start again", not "`jobs.checkpoint` serialises task state".
2. **The problem**, in two sentences: what goes wrong without the method.
3. **The idea**, in two sentences.
4. **One small example with real numbers**, drawn where its terms depend on each other, each
   part named on the drawing. Example: tree, branch, leaf and node, each defined in a line,
   still lost the reader; one drawn tree with its parts named did not.
5. **The whole method in a few plain lines**: each step in order, in a clause, or a block
   diagram where one part hands work to the next. Leave this item out when the headings of the
   steps below already read as that list.
6. **Where to go next.**

Symbols, tables of quantities and code names come after it. One equation, said in words first,
may close the method's lines; a second waits. A reader who stops after any section has a whole
picture at that depth. The headings alone tell the story, in the order of the work or the
method. Test the order with a reverse outline: each paragraph's point in one line; the lines
read as one argument, and none belongs in another section.

**A guide page** then has its reference layer, for a reader with the code open, in the sections
the project file lists ("Limits" and the quantities table below are the default names); each
fact has one home on the guide page ([say a thing once](#4-what-a-reader-stumbles-on)), and the
project file names a guide page that shows the voice:

- the quantities and equations, each symbol defined or linked to its glossary row;
- each step, its first line naming the function, field and symbol that do it;
- why this method: in a clause, the standard text or library that establishes it, one source a
  step; a library is named where the code differs from it, with what differs; a claim about a
  library not opened is marked *unverified*; "exact" names the constant that bounds it
  ([a claim in words says which kind](#4-what-a-reader-stumbles-on));
- why each data structure has its shape: in a clause, the simpler choice it was picked over;
- the knobs: "raise it and …; lower it and …";
- approximations, edges and caveats in "Limits" or "Things that look like bugs"; a step points
  there in a clause.

**A spec** opens with "Read this first", above status and dependencies: about 18 lines (25 for
a spec built in two changes or with five runs), moved up from the sections below, not written
twice. The drawing
and the block diagram stay in their sections, and the spec's table of sections serves as
"where next". After items 1 to 3, the opening states, not points to:

- the acceptance runs, each introduced by what it shows, then its label and number;
- what each run compares, on one data set: the *baseline*, a simpler method expected to miss
  by an amount the spec gives, and what this spec builds;
- two or three headline acceptance numbers, each with its meaning and what it is measured against;
- what gets built, in build order;
- its edges (an empty input, a broken file) in one line headed "Edges:", each with the section
  that decides it, or marked open for the owner. Readers tag an edge the opening omits MISSING.

The opening's reader has not read the spec's first section, so each core term gets its line here
([define a term where it is first used](#4-what-a-reader-stumbles-on)). A spec built in two
changes says so before naming them, and a criterion's label comes with what it bounds.

Below the opening:

- **Decisions.** A decision states the choice, what it beat and why. Its number is a label,
  never the reason. A bound is a decision: readers tagged a bound without its reason MISSING.
  A reason the writer has not worked out or run is marked *unverified*.
- **Labels.** Section numbers and decision and criterion labels stay, as other specs point at them.

## 4. What a reader stumbles on

Check every guide page, spec, plan and docstring against these rules before anyone else reads
it. Each rule comes from a place where a reader stopped.

**Words**

1. **One word per concept: the code's word and the field's, never a coined one.** Example: a
   text that says "job" never calls the same thing a "task" or a "run": a reader takes a new
   word for a new thing. A column label or a configuration key also names one thing, across
   specs too. A glossary word is not lent to another thing: where a range "folds", an amplifier
   does not "fold back". The words are in the glossary the project file names.
2. **Define a term where it is first used**, in a line that uses only words already defined, or
   link its row in the glossary. Acronyms, symbols, an array's axes and, in
   a spec, the repo's own words count. After a cut, search again for each term's first use and
   for renamed words left in headings or labels.
3. **One idea per paragraph, one point per sentence.** A sentence holds at most one aside in
   parentheses; one over 40 words is split. A cut leaves each sentence its verb, each "it" one
   noun to mean, and no word for the reader to supply: where short and plain conflict, plain
   wins. Example: "each option a decision beat" saved a word and stopped the reader; "what
   each decision was chosen over" did not. Example, from a radar library: "guide page 5 finds it" left
   the map, the cell and the aircraft for "it". A list of exceptions or refusals is bullets,
   each with its reason; a rule with several parts, bullets with bold lead-ins and then a
   sentence starting "Example:".

**Numbers**

4. **Every number has a source and a meaning.**
   - *Source:* a tested block, a run or a script, in the setting quoted: a count from today's
     code, a planned name from its spec as it reads now.
   - *Meaning:* a sentence says what it means; after the number changes, reread each word
     that interprets it (near, past, closest). Example: a timeout of 30 s is three tries of 10 s.
   - *Counting:* a count says once whether it starts at 0. Example: a reader took a 0-indexed
     "scan 9" for the ninth of ten scans; it was the tenth.
5. **Before an equation, say in words which way the quantity moves, and why**, so the reader
   knows what the symbols are about to say. Example: "Each failed try doubles the wait,
   so the delay climbs fast, then stops at the cap", before delay = min(cap, base · 2ⁿ). Give a
   general form's plain case once, with its condition in words (a weighted mean Σwx / Σw is
   the plain mean when every weight is equal).
6. **Say when a step matters, with this case's numbers.** Example, from a radar library: a
   conversion moves a track's first position 7 cm in the shipped scenario, and 100 m when the
   azimuth noise is 0.1 rad; say both.
7. **No dead values in an example.** Remove a value the code overwrites or never reads, or say so.

**Claims**

8. **Say what a choice does to the result**, not only what it is. Example: retrying after a
   fixed delay makes the total wait depend on how many tries fail.
9. **A conclusion states its set-up.** Not "the estimate is unbiased", but "the data were drawn
   from the model the estimator assumes, so …".
10. **A claim in words says which kind, and has a test.** "Unbiased", "exact", "consistent":
    for a fixed truth, or given the data? Example, from a radar library: a track's first state
    is the best guess given the measurement (consistent, with a test that shows it); it is not
    unbiased for a fixed target.

**Length**

11. **Say a thing once, where the reader needs it; elsewhere a pointer or nothing.** Example:
    one guide page gave a single distance on eight lines; another explained one factor of 2 in five.
    - **Shorter, not longer.** A revision ends shorter than it began, but for new coverage and facts
      a cut lost, both counted apart; the owner decides whether new coverage stays. A gap is closed
      with the fewest words that close it: a pointer first, then a clause, then a sentence. A cut
      keeps each qualifier that makes a claim true, so it never widens one: cut "on Linux" from
      "on Linux the cache lives in `~/.cache`" and the sentence claims it of every system. A cut
      also keeps what each decision was chosen over.
    - **One home a fact**: a worked number in the opening's example if the opening uses it,
      else in the quantities table; an equation in the quantities table; an edge in "Limits"
      (a spec's in its "Edges:" line). A tested block's output is its source, not a repeat.
      The quantities table gives each value at full precision; the example may round it.
    - **Cut the opening against the core ideas**: each line none of them needs goes; two
      cold readers, one per version, list the ideas back, and an idea only the original's reader
      found brings back its lines. Example: an opening cut the one line saying one input differs,
      and then said every input behaves alike. The reference layer loses only what it says
      twice: a fact the reader with the code open needs stays, such as an argument a call
      fails, or goes wrong in silence, without, or a behaviour that looks like a bug.
    - **Measure it**: `readability-text --repeats <file>` lists each worked number said twice,
      each sentence over 40 words and each with two asides; run it before and after. It lists,
      it does not score: a number twice in one sum, or two quantities with one value, is no repeat.

**Voice and layout**

12. **Write in a direct, vivid voice**: active voice, "you" for the reader, the present tense; "can"
    for what is possible, "could" only for what might have happened and did not. Example: "the
    filter keeps 99 % of the true matches", not "99 % of the true matches would be kept by the
    filter".
    - **Say what is, not what is not.** Example, from a radar library: "To simulate an echo you
      need to work out three numbers from the scenario", not "three numbers no scenario gives
      you".
    - **Verbs that move, nouns that stay.** Choose the verb that shows what happens; the noun is
      the glossary's word ([one word per concept](#4-what-a-reader-stumbles-on)). Example: "the
      queue drains one job per tick".
    - **Like ideas in like form.** The items of a list or a comparison share one grammatical
      form. Example: "it checks links, anchors and control characters", not "it checks links,
      that anchors resolve, and for control characters".
    - **Related words stay together**: a subject by its verb, a modifier by the word it
      changes. Example: "when the disk fills, the cache drops its oldest entry", not "the
      cache, when the disk fills, drops its oldest entry"; "checks only tracked files", not
      "only checks tracked files".
    - **One everyday picture for a hard idea, and the sentence where it breaks**, so the
      picture never teaches something false.
    - **No hedges or filler** ("basically", "quite", "it should be noted that", "in order to"). A
      hedge stays once, where the writer is unsure. "That" defines and takes no comma; ", which"
      adds. "Compared with" weighs like against like.
13. **Make the text scannable.** A section's first sentence is its point; its last says what it
    bought the reader, or asks the question the next section answers, with no bridge sentence
    besides. Steps in order are a numbered list. An index (guide page, module, output) is a
    table; any other table holds only rows that compare the same columns. A pointer names what
    it points at. Example: "the parser (guide page 2) reads the header", not "guide page 2
    reads the header"; "[the first read](#3-the-first-read)", not "§3". A range or a table cell keeps its
    numbers. Maths in Markdown is read on GitHub, which refuses some macros and shows an error
    in place of the equation: write `\mathrm{atan2}`, not `\operatorname{atan2}`.
14. **A code block shows what it prints, and prints only what the text uses.** On a guide page,
    a block that prints is followed by a block with its output, which the test the project file
    names compares; a block with no output block is only run. A block over about 20 lines is
    split by idea. A printed line and the sentence that gives its meaning are cut together, and
    only when the text says the fact elsewhere. Example: a block printing a threshold is
    followed by `8.81`, so a change to the threshold fails the test instead of leaving the guide
    page wrong.

Names have their own rules, in code.md's [naming](code.md#2-naming).

## 5. A plan

A plan is read once, fast, by an owner deciding whether to say go. Its headings alone give
the decision.

- **The change and why come first**, in two or three sentences, before any step.
- **Decisions for the owner come next, each standing alone**: the question, the options, one
  recommendation and why. The owner answers without reading on.
- **Steps are numbered, in the order of the work**: one action a step, with the file it touches.
- **Text the owner must approve goes in word for word**, in a block: a rule's new wording, a
  commit message.
- **It stays live**: each update cuts what is done or dropped, and one status line says what
  is done, what is next and who does it.
- **Short**: under about 120 lines, not counting text quoted for approval; fixes apart from
  additions. A thing is named, not labelled
  ([make the text scannable](#4-what-a-reader-stumbles-on)).
- **It ends with how it is checked**: each gate, and what is not run.
