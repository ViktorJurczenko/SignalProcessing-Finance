# Project md: README, results and architecture

These docs present the project. The README is its showcase, often read by professors, recruiters and reviewers. `docs/results/` holds the analysis behind each result. `docs/architecture.md` is the map of the code. A small project may only need the README. Add the others when the README would grow past a few hundred lines.

| Doc | Reader | Job |
|---|---|---|
| `README.md` | someone deciding in two minutes whether the project is good | pitch, key findings, how to run it |
| `docs/results/<topic>.md` | a reader checking how a result was reached | paper-style analysis of one topic |
| `docs/architecture.md` | a developer finding their way in the code | the layer map and one table of files per package |

## README.md

### Order

| Section | What it holds |
|---|---|
| Title and pitch | 2-3 sentences on what the project builds and from what, and the principle behind it (built from scratch, learning project) |
| Highlights | 3-6 bullets, each one finding and one number |
| Methods and references | a table: method, what it is used for, the source (paper, textbook, course) |
| Project status | a table: area, status |
| Results | one `###` per finding (format below) |
| Setup, Usage, Testing | commands, from the project root |
| Architecture | the package list, linking `docs/architecture.md` if it exists |
| License | |

Put a new section in its slot rather than at the end.

### Highlights: a finding and one number

```markdown
- **The Kalman trend reacts faster than an EMA of the same smoothness.** It cut the lag at turning points by about a third on the test period.
```

The bold title states the finding. One sentence gives the headline number. The rest sits behind the Results section. **Why one number.** A skimming reader remembers one number, and several dilute it. A second number earns its place when the finding is a comparison.

### A result section

~~~markdown
### <Finding as the title>

```
python -m <package>.<module> <flags>     # what it prints, ~cost
```

| <rows> | <metric, scaled unit> | ... |
|---|---|---|
| ... | **best** | ... |

<Protocol line, when the settings matter: data and period, costs, seeds, what a range means.>

<One or two short paragraphs on what the table shows and its limits.>
~~~

- **The command comes right above the table**, so a reader can rerun it.
- **The protocol line goes under the table**, kept short. Settings stay out of the prose.
- **The interpretation says what the table means**, not every number again.
- **The best value is in bold.**

### Status and counts

Unfinished work is flagged next to the claim it qualifies, and the flag goes away in the change that finishes the work. A test count or a line count is wrong after the next commit, so prefer a description ("unit and integration tests").

## docs/results/<topic>.md: paper-style analysis

| Section | Holds |
|---|---|
| Introduction | a few paragraphs of prose: the question, the approach, what the page holds |
| Setup | the data and period, the baseline it is compared against, the metrics and why each one |
| Results | the tables, each with its command above and its protocol line under it |
| Discussion | what the results mean, and the decision taken and why |
| Limits | what the results do not show, open questions, known costs |
| Reproducing | the commands with their cost |

- **Keep the decisions, not every run.** A variant earns a table when it supports a decision. A sentence is enough for a rejected one.
- **Reasons read as prose.** A bold lead-in marks a reason a skimming reader looks for. Don't turn every section into a form with the same three labels.

## docs/architecture.md: the map

```markdown
# Architecture

<One paragraph: what the package contains and how to read this page.>

<The layer map in a code block, then one sentence on the dependency direction.>

## <package>/

<One or two sentences: the package's role.>

| File | Role | Explained in |
|---|---|---|
| [ema.py](../src/pkg/filters/ema.py) | `ema`, the causal exponential moving average | [filters.md](theory/filters.md) |
```

- **One line per file.** A row says what the file is for, not its API. Signatures and defaults live in docstrings, where they are checked against the code.
- **"Explained in"** points to the tracked doc that gives the reasons. Leave it empty rather than cite an untracked file.

## Commands in any project doc

- Fenced block, run from the project root, an end-of-line `#` comment for what it produces or costs.
- Modules run as modules when the project is a package: `python -m pkg.module`.
- Flags and defaults come from the code or `--help` at write time.

## Math in project docs

Formulas are LaTeX, between plain dollar signs, never in backticks:

```markdown
The smoothing factor is $\alpha = 2/(N+1)$.

$$
\large y_t = \alpha x_t + (1 - \alpha) y_{t-1}
$$
```

- **Why plain dollars.** The author's preference: math reads as math in the source, with no backticks around it.
- **Known cost.** GitHub can apply Markdown's backslash escapes inside inline `$...$`, so a spacing command like `\,` or a brace `\{` may lose its backslash. Keep inline math free of them, and put a formula that needs them in a `$$` block.
- **`\large` in display blocks** makes the main formulas read at a glance. Inline math stays at text size.
- **Values stay outside the math:** $N$ = 20 days. The formula holds only symbols.
- **Code is not math.** A name from the code stays in plain backticks, so the reader can search for it.
