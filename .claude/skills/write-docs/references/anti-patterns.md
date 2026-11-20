# Anti-patterns

Common accuracy failures, the ones that make a doc wrong rather than less pleasant. Add a row when a new one shows up in this project.

| Anti-pattern | Example | Instead |
|---|---|---|
| A hard-coded count that goes stale | "120 tests pass" when the suite now has 300 | A description, or the count with its command in one place |
| A default stated from memory | a README giving a flag's default from an older version | Read it from the signature or `--help`. Say whose default it is (function or CLI) |
| A wrong identifier | a class name with a typo or an old name | Grep every identifier, or run the checker |
| A status that went stale | "no results yet" after the results exist | Status sits next to the claim it qualifies and goes away in the change that finishes the work |
| A path that no longer exists | a doc naming a moved file | Fine in a dated log. Current-state docs use current paths |
| A metric that changed meaning | a "return" that is sometimes simple, sometimes log | Define the metric where it is used, and keep it in `references/notation.md` |
| A tracked file citing a gitignored one | a code comment pointing to private notes | State the fact, or cite a tracked doc |
| Facts copied from `CLAUDE.md` | a default that was wrong there | Use CLAUDE.md as a pointer, never as proof |
| A bare comparison | "0.8 against 0.5" | Label both sides, or tabulate |
| A headline result with no way back to it | a Sharpe ratio with no script, run or settings anywhere | Point to the command or the results doc that holds it |
| Agent-context density in a human doc | CLAUDE.md-style paragraphs packing API, history and rationale together | API in docstrings, rationale in theory notes, history in logs |
