---
name: check
description: Check a guide page, a spec or code for false statements, run a cold read of one, trim one, or judge whether a revision improved one. Use when asked to check, verify, cold-read, trim or judge any of these, or to triage whether a guide page or module needs a rewrite.
---

Read `${CLAUDE_PLUGIN_ROOT}/rules/README.md`, then this repo's `readability/project.md`, then
`${CLAUDE_PLUGIN_ROOT}/rules/check.md`, and follow it. Fill each prompt's `<project>` and
reader from the project file.

Edit only the files you were given. Keep scratch scripts outside the repo. Do not commit.

Hand back, in 40 lines at most, what check.md's order of work, judge prompt or cold-read prompt
asks of your role.
