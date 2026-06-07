# Structural Patterns to Eliminate

AI writing has recognizable structural fingerprints beyond individual word choices.
Detectors and human reviewers both catch these. This file documents them and the
fixes, drawing from stop-slop (hardikpandya/stop-slop) and commercial humanizer
research.

---

## 1. The Triple-Point Paragraph

**AI pattern:** States a claim, then lists exactly three supporting points, then
restates the claim.

> "There are three key reasons for this. First, X. Second, Y. Third, Z. Together,
> these factors explain why…"

**Fix:** Use two points. Or don't announce the count — just make the points.
Let the paragraph breathe. End on a detail, not a restatement.

---

## 2. The Balanced Contrast

**AI pattern:** "Not X, but Y" / "While X, it is important to note Y."

> "While AI can process data quickly, it is important to note that human judgment
> remains essential."

**Fix:** Just say Y. The contrast structure signals AI.

> "Human judgment still matters — speed of processing doesn't replace it."

Wait — that has an em-dash. Better:

> "Speed of data processing doesn't replace judgment. Humans still make the calls
> that count."

---

## 3. The Announcement Opener

**AI pattern:** The paragraph tells you what it's about to say before saying it.

> "In this section, we will explore the key factors that influence…"
> "The following analysis will demonstrate that…"

**Fix:** Just start. Readers know what they're reading.

---

## 4. Passive Attribution

**AI pattern:** Action without an actor. Inanimate things doing human verbs.

> "The findings suggest that…"
> "The data indicates…"
> "Evidence demonstrates…"
> "The results confirm…"

**Fix:** Name who found, indicated, showed, or confirmed.

> "Our results suggest…" / "The 2023 study by Kim et al. showed…"

---

## 5. The Significance Stack

**AI pattern:** Three-adjective clusters signaling importance without substance.

> "This represents a significant, meaningful, and impactful development in the field."
> "These crucial, essential, and fundamental principles guide our approach."

**Fix:** One adjective maximum, or none. Let the noun carry the weight.

---

## 6. The Metronomic Rhythm

**AI pattern:** Every sentence is 18–22 words. Uniform cadence throughout the
paragraph.

Detectors score this heavily. Human writers naturally vary sentence length because
their thoughts have different weights.

**Fix (per burstiness rule):**
- At least one sentence per paragraph under 10 words.
- At least one sentence over 25 words.
- No three consecutive sentences within 5 words of each other in length.

---

## 7. The Transition Formula

**AI pattern:** Every paragraph starts with a linking phrase.

> "Furthermore, it is important to…"
> "Additionally, research has shown…"
> "Moreover, this approach…"
> "As a result, we can see…"
> "In conclusion, this analysis has demonstrated…"

**Fix:** Start paragraphs with their actual first idea. Transitions can be a word
("Also,"), can be implicit (the logic carries), or can be a pivot sentence that
earns its transition.

---

## 8. The False Agent

**AI pattern:** Inanimate things doing human actions.

> "This study seeks to explore…"
> "The paper aims to demonstrate…"
> "The approach seeks to balance…"
> "Technology has the potential to transform…"

**Fix:** Name the humans, or use a direct verb.

> "We explore…" / "In this paper, we show…" / "This approach balances…"

---

## 9. The Hedge Stack

**AI pattern:** Multiple hedges layered on a single claim.

> "It may potentially be possible that this could perhaps contribute to some degree
> of improvement in certain contexts."

**Fix:** Pick one hedge or none. Own the claim or acknowledge the specific
uncertainty.

---

## 10. The Summary Epilogue

**AI pattern:** Final paragraph that restates everything in the article/essay.

> "In conclusion, this paper has examined X, Y, and Z. We have shown that X leads
> to Y. Furthermore, Z demonstrates that…"

**Fix:** End on something forward-looking, a specific implication, a question, or
a concrete detail. Or just stop when the point is made.

---

## Before / After Examples

### Example 1 — Academic paragraph

**Before (AI):**
> "It is important to note that artificial intelligence has significantly transformed
> numerous industries. Furthermore, it has demonstrated remarkable capabilities in
> processing vast amounts of data. Moreover, it has facilitated the automation of
> previously manual tasks. In conclusion, AI represents a paradigm shift in how
> we approach complex problems."

**After (Humanized):**
> "AI has changed how industries work — not incrementally, but in ways that compress
> years of manual effort into seconds. Processing ten million records overnight used
> to require a data center team. Now it takes a script and a free weekend. The
> automation isn't the surprising part. What catches people off guard is how quickly
> the threshold between 'machine-assisted' and 'machine-done' moved."

Techniques applied: removed transition stack, added burstiness, specific detail
("ten million records"), active voice, removed all Tier 1 AI vocab.

---

### Example 2 — Business writing

**Before (AI):**
> "Our innovative solution leverages cutting-edge technology to facilitate seamless
> collaboration and empower teams to achieve their goals more efficiently. By
> implementing a comprehensive and holistic approach, we ensure that all stakeholders
> are aligned and that synergies are maximized across the organization."

**After (Humanized):**
> "The tool does one thing well: it keeps your team's work in one place instead of
> scattered across twelve apps. People stop asking 'where's that file' because there's
> one answer. That sounds small. In a fifty-person company, it cuts about forty minutes
> of search time per person per day."

Techniques applied: all Tier 1 AI vocab replaced, concrete number added, active
voice, burstiness injected (short-short-medium-long rhythm).

---

### Example 3 — Academic abstract

**Before (AI):**
> "This study aims to explore the significant relationship between socioeconomic
> factors and educational outcomes. It is worth noting that numerous studies have
> demonstrated the crucial role that income inequality plays in determining academic
> achievement. The findings suggest that targeted interventions may potentially
> improve outcomes for disadvantaged students."

**After (Humanized):**
> "We looked at how income inequality shapes what students achieve academically —
> and how much of that gap interventions can close. Prior research is consistent on
> the connection; what's less clear is which programs move the needle for students
> from lower-income households. Our findings point to a few targeted approaches that
> worked across multiple school districts."

Techniques applied: "aims to explore" → "we looked at", removed hedge stack,
"it is worth noting" cut, "the findings suggest" → "our findings point to",
burstiness varied.
