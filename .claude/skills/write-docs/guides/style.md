# Style

These defaults come from the author's own preferences. Each one has its reason and its usual exceptions. Follow the reason when a case is not covered.

## Voice and tone

| Default | Why | Exception |
|---|---|---|
| **"I"** for the author's purpose and choices: "I chose an EMA here because ..." | The project is a showcase, so the reader should see who decided what | A results table or a reference section, where nobody is deciding anything |
| **Impersonal** for facts: "The filter delays the trend by half its window." | Facts don't need an actor | |
| **"We"** inside a derivation the reader walks through: "We want the gain at frequency ω." | It invites the reader to follow along | |
| **Plain, conversational tone:** "a filter can't react to a turn it hasn't seen yet" | The reader may be strong in one field and new to another. A friendly sentence teaches faster than a formal one | Precise definitions stay precise, even in a friendly paragraph |
| **Present tense, full sentences** with a subject and a verb, opening line included | Fragments read as notes | Table cells and list items, where fragments are natural |

Avoid filler that replaces a step: "it is worth noting", "clearly", "it follows that". Write the step instead.

## Sentences

Long, chained sentences are hard to read. These defaults keep prose light.

- **One idea per sentence.** A sentence is short because it says one thing, not because words were cut. Dropping a repeated verb ("the plan is in X, finished work in Y") leaves the reader to rebuild the sentence.
- **No semicolons in prose.** Two sentences read better.
- **At most one colon per sentence**, to introduce a list or an explanation. Two ideas joined by a colon usually read better as two sentences.
- **Side details out of the sentence.** Dates, run folders, seeds and settings go in a caption or a protocol line, not mid-sentence.
- **A term by its standard name**, defined at first use unless the reader can be expected to know it: "out of sample, that is on data the rule was not fitted on".
- **No jargon abbreviations** (AR(1), GARCH, named tests). Common ones such as iid, FFT or a ticker like BTC are fine. Say what the thing is in words. An abbreviation the text uses often, such as PSD, is spelled out and defined at first use.
- **A label for an object the text comes back to:** "the test period".

## Reasons: a bold lead-in

A design choice states its reason in the same place, with a bold lead-in:

```markdown
**Why log returns.** They add over time, so a multi-day return is a sum, and a filter on them stays linear.
```

The lead-in lets a skimming reader find every reason. Variants such as `**Known cost.**` follow the same pattern. A rejected alternative works well as `**Why not X?**`. When a reason is half a sentence, plain prose ("returns are taken in log because ...") is lighter than a label.

## Layout: tables first

| Content | Default form |
|---|---|
| Items that share attributes (methods, files, choices and reasons, results) | A table |
| Reasoning, an argument, a derivation | Prose |
| Three or more parallel items with nothing to tabulate, or ordered steps | A list |

**Why tables.** They are scannable, and they make missing cells visible. A list of bullets that each repeat "X does Y because Z" is a table in disguise. A two-row table is usually lighter as a sentence.

## Numbers

- **Scale small numbers in the column header**, not in every cell: a header "error in units of 10⁻⁴" with values like 7.9 reads better than 0.00079 or 7.9e-4.
- **Units every time:** "per day", "in samples", "in basis points", "% per year". A header or label says "X in <unit>" ("σ in % per year", "price in USD"), never "X, <unit>".
- **Dates in European format**, DD.MM.YYYY: "16.03.2020", in text, tables, captions and figure titles. A range of years stays "2015-2024".
- **Label both sides of every comparison.** "a Sharpe of 0.8 for the EMA rule, 0.5 for buy-and-hold", never a bare "0.8 against 0.5". With several pairs, a small table with labelled rows is clearer.
- **Say what a number was measured on:** "on the 2015-2024 test period" is more accurate than "the strategy's Sharpe".
- **Ranges** as `a-b` or `a to b`.
- **Sources stay light.** A headline result points to what produced it. Illustrative and textbook numbers stand on their own (`SKILL.md`, workflow step 4).

## Explaining a concept

1. **Order:** a plain-language idea or concrete situation, the precise definition, a small numeric example, why it is needed later.
2. **No concept used before it is taught.** "Made precise later" is not an explanation. A forward reference stays only when the current passage needs it, with a one-line explanation in place.
3. **Length is fine, density is not.** One new idea per paragraph. A longer section that explains beats a short one that skips steps.
4. **Bridges from a field the reader knows**, said to be bridges: "an EMA is the one-pole IIR filter from audio". Say where the analogy fails.

## Honesty

- Say what is measured and what is a hypothesis: "This is a hypothesis, not yet tested."
- State the known cost of a choice: "a known, accepted cost of that choice".
- Flag unfinished work next to the claim it qualifies, since a reader of a highlight may never reach a status table.

## Headings and names

- Sentence case. `#` for a part, `##` for sections, `###` for subsections.
- A result's heading states the finding ("Longer windows trade lag for fewer false signals"), rather than "Results".
- Code names in backticks: `` `ema` ``, `` `KalmanFilter` ``.
- Cross-doc references are links to the section, not quoted titles.
- A link's path is relative to the citing file. GitHub's anchor is the heading in lowercase, with spaces turned into hyphens and other punctuation dropped.

## Style checklist

- [ ] Each sentence says one thing. No semicolons, at most one colon.
- [ ] Every design choice carries its reason, most often in a bold lead-in.
- [ ] Items sharing attributes are in a table.
- [ ] Small numbers are scaled in headers, units are stated, comparisons are labelled on both sides.
- [ ] No concept is used before it is taught, and no filler hides a step.
- [ ] Where a default was broken, the passage reads better for it.
