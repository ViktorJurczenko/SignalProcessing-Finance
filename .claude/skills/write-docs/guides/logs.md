# Logs: plan, bugs, changelog and commit messages

Logs are dated records. They are the right place for history ("found on", "first fix, later reverted"), which explanation docs leave out. A project may keep none, some or all of them (`.claude/PLAN.md`, `.claude/BUGS.md`, `CHANGELOG.md`).

## Formats live in the files

Each log defines its own layout in its header. That header is the single source, so read it before writing an entry rather than inventing a format. A new log starts with a short header that states its format. Commit messages follow the user's and the project's `CLAUDE.md`.

## Bug entries

- **The title states the symptom** in a short sentence. Other docs cite entries by id, so an id is never changed or reused.
- **The symptom is concrete:** what was observed, ideally with a number, and the command or test that showed it.
- **The root cause explains the mechanism**, so a reader could have predicted the symptom from it.
- **Impact says which earlier results are invalid.** It is the part a later reader needs most.
- **Both sides of a comparison are labelled**, before and after a fix most of all.
- **The regression test is named.**

## Plan entries

- **The goal is a paragraph:** the problem, then the chosen approach and why. A reader who skips the steps still knows what the work is for.
- **Each open step is a title plus a line or two** on what it does and why. A finished step loses its description.
- **Measured results don't stay in a plan step.** They go to the results docs, and the step links them.
- A step that needs the user first says so: "Explain the theory to the user before writing any code."

## Commit messages

- **The subject says what changed**, in the imperative.
- **The body says why**, wrapped at 72 characters. What changed is in the diff. Why it changed is not.
- One commit per logical change.
- The message is shown to the user before `git commit`.

## Checklist

- [ ] The file's header format is followed.
- [ ] Symptoms and outcomes are concrete, with both sides of each comparison labelled.
- [ ] Results live in the results docs and are linked, not pasted into a plan.
