# Theory notes

Theory notes explain the logic of each component from first principles to the code, and the reasons for each current choice. They live wherever the project keeps them (`docs/theory/` when tracked, `notes/` when private). If they are gitignored, tracked files never cite them.

**Reader.** A strong programmer who may be new to the domain. A sentence is a defect if that reader cannot follow it with only what came before it.

## What a chapter contains

| Part | Default | Why |
|---|---|---|
| The problem | the concrete situation in plain words, and why the easy approach fails | The gap is what the rest of the chapter fills |
| Each idea | plain idea, precise definition, small numeric example, why it is needed later | The order that teaches a concept best |
| Formulas | LaTeX, then the code that implements it, then a link to the file | The reader sees that the math and the code agree |
| A worked example | numbers small enough to check by hand | It turns the formula into something the reader can verify |
| Why not X? | each rejected alternative, with the reason it loses | The obvious alternative is the first question a reader asks |
| Guards | when a formula breaks, and the guard that refuses it | Assumptions are part of the method |

A "What is checked" section (which tests pin the behaviour) is optional. It helps for a component with subtle invariants and is noise for a simple one.

Number sections in build-up order (`## 3.1`, `## 3.2`), so each depends only on earlier ones. A backward reference names the section.

## Math in LaTeX

Inline math in `$...$`, display math in `$$...$$` (or GitHub's code-span forms, `guides/project-md.md`, when the notes are rendered on GitHub), one formula per display.

- **Define every symbol where it first appears**, including the "obvious" ones. Use the symbols in `references/notation.md`, and add a new one there.
- **A derivation goes line by line**, each step with a short justification. Say before it what is being shown, and check it on a number after it. An `aligned` block keeps the steps readable:

  ```markdown
  $$
  \begin{aligned}
  Y(z) &= \alpha X(z) + (1-\alpha) z^{-1} Y(z) \\
  H(z) &= \frac{\alpha}{1 - (1-\alpha) z^{-1}} && \text{solve for } Y/X
  \end{aligned}
  $$
  ```
- **Maths only where it earns its place.** A table or a numeric example often makes the argument better than algebra.
- **Numerical caveats in numbers:** "about ±0.1 here", "against a 10,000-sample reference".

## Formula, then code, then link

After a formula, quote the few lines that implement it, map the code names to the symbols, and link the file with its name as the label:

~~~markdown
In the code, with `alpha` $= \alpha$ ([ema.py](../../src/pkg/filters/ema.py#L20-L22)):

```python
alpha = 2 / (span + 1)
```
~~~

- **The link label is the file name**, not the full path.
- **A line range** points to the quoted lines. Line numbers go stale, so the checker verifies the range exists. Recheck it when the code moves.
- **Short excerpts.** Quote the lines that carry the idea, not whole functions.

## Current state, not history

Notes explain the code as it is now. They are not a log.

| Avoid | Instead |
|---|---|
| "Notes from 2026-10-22, after commit `abc1234`" | Start with what the section explains |
| "After the review ...", "Where things stood" | State the current behaviour and its reason |
| "(A first reading of the table was wrong ...)" | Write the correct statement. A likely trap becomes a caution |
| "First we tried X, then Y" | `**Why not X?**` with the reason |

## Checklist

- [ ] Every idea follows idea, definition, example, why needed. Nothing is used before it is taught.
- [ ] Every formula is in LaTeX, defined symbol by symbol, followed by its code and a link.
- [ ] The chapter has a worked numeric example and its "Why not X?" alternatives.
- [ ] No dates or self-corrections.
- [ ] The checker reports no broken link.
