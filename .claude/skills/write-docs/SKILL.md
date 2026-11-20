---
name: write-docs
description: Write, update or audit documentation in this repo, in the author's style and true to the code as it is now. Use it whenever the task touches the README, docs/ (results, architecture), docstrings or code comments, theory notes, plan or bug logs, or a commit message body. Also use it when the user asks to "document", "explain how X works", "write up", "add docstrings to", "update the docs/README for" or "describe the results of" anything in this repo. It routes to one guide per kind of doc and ends with an accuracy checklist.
---

# Writing docs

Docs usually have three readers:
- someone skimming the README to decide whether the project is good (a professor, a recruiter, a reviewer);
- a reader who wants to rerun a command and get the claimed result;
- the author, months from now, who needs the reasons behind a design.

A doc that is wrong about the code is worse than no doc, because people trust it. The workflow below keeps docs true. The guides keep them readable and consistent.

## Defaults, not absolutes

The guides give defaults, each with its reason. A default exists because it usually reads better, not because it is a law. When a passage reads clearly better another way, write it that way, and keep the reason in mind so the choice is deliberate. The guides name the usual exceptions ("prefer X, because Y. Z is better when ...").

A few rules are hard, because breaking them makes a doc wrong rather than less pleasant:
- every claim matches the current code (names, defaults, shapes, behaviour);
- no invented fact or number;
- tracked files never cite gitignored files (private notes, generated data), since other readers don't have them.

## Which guide

Read `guides/style.md` for any doc. Then read the guide for the kind you are writing.

| Kind of doc | Typical files | Guide |
|---|---|---|
| Project md | `README.md`, `docs/results/`, `docs/architecture.md` | `guides/project-md.md` |
| Code docs | module, function and class docstrings, constants, inline comments | `guides/code-docs.md` |
| Theory notes | explanations from first principles, wherever the project keeps them (`docs/theory/`, `notes/`) | `guides/theory-notes.md` |
| Logs | plan and bug logs, changelogs, commit messages | `guides/logs.md` |

A request that mixes kinds (a theory note that also lists every parameter) is usually better split, with one doc per kind and links between them.

References, read when needed:
- `references/notation.md`: the project's symbols, their LaTeX and code names, and the terms to use consistently. Read it before writing a formula, and add new symbols to it.
- `references/anti-patterns.md`: common accuracy failures. Skim it before the checklist.

## Workflow

1. **Pin the scope.** Name the code the doc covers (files, functions, commands), its reader and its kind.
2. **Read the code before writing.** Open the source, the `--help` of any command, and the tests that pin the behaviour. Tests often state an invariant more precisely than the code. Treat `CLAUDE.md` as a pointer to where to look, never as proof.
3. **Check claims while drafting.** Names, signatures, defaults, shapes, formulas and commands are claims:

   | Claim | How to check it |
   |---|---|
   | name, default | read the definition |
   | CLI flag | `--help` |
   | formula | find the line that implements it |
   | command | run the cheap ones (`--help`, an import, a unit test) |
   | result number | know where it comes from (below) |

   Anything you cannot confirm goes to the user as an open question.
4. **Numbers: traceable, not bureaucratic.** A result that backs a claim or a decision (a Sharpe ratio, an error, a speed-up) should be traceable: the script or command that produces it, or the results doc that holds the run, is enough. Its settings go in a protocol line when they change the number. Illustrative values, worked examples, well-known constants and round orders of magnitude need no source. Don't invent a number, and don't present a guess as a measurement. If a figure comes from an older run you didn't redo, a short "from the run in <doc>" is enough.
5. **Write the current state.** Explanation and reference docs say what the code does now and why. How the work got there belongs in git and in the logs.
6. **Check identifiers and links mechanically.** From the project root, run `python .claude/skills/write-docs/scripts/check_doc_claims.py <doc.md>`. It checks that backticked paths exist, that code names appear in the source, and that relative links (`[ema.py](src/pkg/filters/ema.py#L10-L20)`) point to an existing file and line range. Math is skipped. Fix what it reports, unless the doc quotes an old name on purpose (a log entry), and say so. The script cannot judge meaning, so the checklist still applies.
7. **Run the checklist** and report what you verified, what you could not, and any open questions.

## Final checklist

- [ ] **Accurate.** Every name, path, signature, default, flag and shape matches the current source or `--help`.
- [ ] **Checker clean.** `scripts/check_doc_claims.py` reports nothing missing, or each report is explained.
- [ ] **Commands run** from the project root. Expensive ones carry their cost.
- [ ] **Key numbers traceable.** Results that back a claim point to what produced them. Comparisons are labelled on both sides.
- [ ] **Math defined.** Each symbol is defined at first use and matches `references/notation.md`. Units are stated.
- [ ] **Consistent** with the README and the other docs. If another doc is wrong, report it rather than diverge silently.
- [ ] **In the author's style.** Re-read `guides/style.md`'s checklist against the draft.
- [ ] **Open questions listed** for the user, not guessed.
