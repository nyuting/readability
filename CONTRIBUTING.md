# Contributing

Two things help most: a place where a reader stopped, and a way to run a cycle with fewer
agent runs or tokens. Every rule here began as the first.

## Send a stumble

Open an issue with three things. You need not name the rule or write the fix.

- **The text**: the sentence or the lines of code, quoted.
- **What the reader took it to mean**, or where they gave up.
- **What it meant.**

Example: "`gain` is in dB", read as power gain, where the code held voltage gain.

## Does it belong here?

A lesson that holds in any repo belongs here. One that needs your field's knowledge, or
holds in your repo only, belongs in your own project file: it wins over these rules.

## Make a cycle faster or cheaper

A cycle spends several agent runs on one text. To show that a change spends less and
loses nothing, send both, measured on one text before and after:

- **The cost**: agent runs, tokens or minutes.
- **The findings**: what each run reported, so we can see the cheaper one misses none.

A tip that holds becomes a clause in check.md's
[order of work](rules/check.md#1-the-order-of-work-and-the-checks), beside "Pick the
cheapest agent that does the job": people who run a cycle read it there.

## Send a change

1. Clone the repo and run `uv sync`.
2. Make the change as [CLAUDE.md](CLAUDE.md) says, for people and agents alike: a lesson
   becomes one clause or one example in the rule it belongs to, and a checker change
   starts with its test.
3. Run the gates, the steps of [ci.yml](.github/workflows/ci.yml) in order, and write
   the commit and the pull request as [commit.md](rules/commit.md) says.
