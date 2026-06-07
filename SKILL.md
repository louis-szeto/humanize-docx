---
name: humanize-docx
description: >
  Humanize AI-generated writing in .docx files to bypass AI detectors (Turnitin,
  GPTZero, ZeroGPT, Originality.ai) while fully preserving all DOCX styles,
  formatting, tracked changes, comments, images, tables, and metadata. Use when
  asked to humanize, de-AI, make undetectable, rewrite AI content in a Word doc,
  or bypass Turnitin on a .docx file. Combines the stop-slop prose rules with
  structural humanization techniques: perplexity boosting, burstiness injection,
  vocabulary diversification, and rhythm variation — all applied surgically at
  the XML run level so no formatting is lost.
metadata:
  trigger: >
    humanize docx, bypass turnitin, make ai writing undetectable, de-ai word
    document, rewrite ai content docx, human writing word doc, remove ai tells
    from docx
  author: Generated skill — based on stop-slop, lynote-ai/humanize-text, docx skill
---

# Humanize DOCX — AI Detection Bypass with Full Format Preservation

Rewrite AI-generated text in a `.docx` file so it reads as natural human prose
and evades detectors (Turnitin, GPTZero, ZeroGPT, Originality.ai), while
**preserving every formatting detail**: styles, bold/italic/underline, font sizes,
tables, images, tracked changes, comments, headers/footers, and core document
metadata.

---

## Quick Reference

| Task | Approach |
|------|----------|
| Humanize content only, keep format | Unpack XML → rewrite `<w:t>` text only → repack |
| Boost perplexity + burstiness | Multi-pass LLM rewrite with humanize system prompt |
| Vocabulary diversification | Replace AI-signal words per `references/ai-vocab.md` |
| Validate format survived | `python scripts/office/validate.py output.docx` |

---

## Step-by-Step Workflow

### Step 1 — Read the document

```bash
# Extract full text for analysis
extract-text input.docx

# Unpack XML for surgical editing
python scripts/office/unpack.py input.docx unpacked/
```

Inspect `unpacked/word/document.xml`. Text lives in `<w:t>` elements inside
`<w:r>` runs. **Never touch anything except `<w:t>` content.** All surrounding
`<w:rPr>`, `<w:pPr>`, style refs, RSIDs — leave untouched.

---

### Step 2 — Extract paragraphs for rewriting

Parse every `<w:t>` per paragraph (a `<w:p>` block). Concatenate the text
content of all runs in a paragraph to get the full sentence before rewriting.
Keep a map of `paragraph_index → [run_index, original_text]` so you can write
back surgically.

**Do not merge paragraphs.** Rewrite each paragraph independently to preserve
section breaks, list items, and heading boundaries.

---

### Step 3 — Call the Humanizer (Claude API, multi-pass)

Use the system prompt in `references/humanizer-prompt.md`. Call with
`temperature: 1.05` and `top_p: 0.95` for natural variation.

```python
import anthropic, json

client = anthropic.Anthropic()

def humanize_paragraph(text: str, style: str = "normal") -> str:
    """
    style: 'heading' | 'normal' | 'list_item' | 'caption'
    """
    system = open("references/humanizer-prompt.md").read()
    user = f"[STYLE: {style}]\n\n{text}"
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system=system,
        messages=[{"role": "user", "content": user}]
    )
    return response.content[0].text.strip()
```

**Do NOT rewrite:**
- Headings styled as `<w:pStyle w:val="Heading1">` etc. — headings rarely trigger
  detection and rewriting them breaks TOC anchors.
- Caption paragraphs (`Caption` style) — preserve figure/table numbering.
- Code blocks or pre-formatted text.
- Single-word runs or runs inside tracked changes (`<w:ins>` / `<w:del>`).

**DO rewrite:**
- Body text paragraphs (Normal, Body Text, First Paragraph styles).
- List item text (but not the list numbering structure).
- Abstract / summary blocks.
- Footnote / endnote text in `word/footnotes.xml` and `word/endnotes.xml`.

---

### Step 4 — Write back to XML (surgical replacement only)

For each paragraph that was rewritten:

1. Get the humanized text for that paragraph.
2. Find the **first** `<w:t>` run in that paragraph that carries real content.
3. Put the entire rewritten paragraph text into that one `<w:t>`.
4. Clear the `<w:t>` content (but not the tag itself) in all subsequent runs of
   the same paragraph, and set `xml:space="preserve"` on the populated one.

```xml
<!-- BEFORE (AI-generated, three runs) -->
<w:r><w:rPr><w:b/></w:rPr><w:t>Artificial intelligence</w:t></w:r>
<w:r><w:t xml:space="preserve"> has transformed</w:t></w:r>
<w:r><w:t> many industries.</w:t></w:r>

<!-- AFTER (humanized, bold preserved on first run, same run count) -->
<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">Machine learning tools have</w:t></w:r>
<w:r><w:t xml:space="preserve"> reshaped how companies operate.</w:t></w:r>
<w:r><w:t></w:t></w:r>
```

> **CRITICAL:** Never reduce the number of `<w:r>` runs in a paragraph. Word
> uses run count for internal diffing. Clearing later runs is safe; removing
> them can corrupt revision history.

**If a rewritten paragraph is longer than the original:** split the new text
across the existing runs proportionally. Never add new `<w:r>` elements.

**If shorter:** put all text in the first run, blank out remaining runs.

---

### Step 5 — Post-process for maximum detector evasion

After XML write-back, run the post-processing script:

```bash
python scripts/postprocess.py unpacked/word/document.xml
```

The script applies these rule-based fixes (see `references/ai-vocab.md` and
`references/structures.md`):

- Replaces the 35 highest-frequency AI-signal words with natural equivalents.
- Breaks up sequences of 3+ sentences of similar length (uniform length = high
  perplexity score by detectors).
- Removes any surviving em-dashes, replacing with commas or period+new-sentence.
- Removes transition clichés that leaked through ("Furthermore", "Moreover",
  "In conclusion", "It is worth noting that").

---

### Step 6 — Repack and validate

```bash
python scripts/office/pack.py unpacked/ output_humanized.docx --original input.docx
python scripts/office/validate.py output_humanized.docx
```

Compare word count: output should be within ±10 % of input. Larger deviations
mean the rewriter was too aggressive — rerun with a more conservative prompt
mode (`[STYLE: conservative]`).

---

## Humanization Techniques Implemented

These draw from stop-slop, lynote-ai/humanize-text, and commercial humanizer
research (Grammarly AI Humanizer, QuillBot Humanizer, HumanizeAI.pro):

### 1. Perplexity Boosting
AI text is predictable — every next word is the most likely choice. Human
writers take unexpected turns. The rewrite prompt deliberately instructs the
model to avoid the obvious continuation, creating higher perplexity that reads
naturally but confuses detectors.

### 2. Burstiness Injection
Human writing alternates between short punchy sentences and long flowing ones.
AI writing has uniform sentence length (low burstiness). The rewriter enforces:
- At least one sentence per paragraph under 10 words.
- At least one sentence over 25 words.
- No three consecutive sentences within 5 words of the same length.

### 3. Vocabulary Diversification
Replaces 35 AI-signal words (see `references/ai-vocab.md`) with lower-frequency
synonyms that humans actually use. Key swaps: "utilize" → "use",
"demonstrate" → "show", "significant" → "real", "facilitate" → "help",
"leverage" → "use", "delve" → "dig into".

### 4. Structural De-formulaization (from stop-slop)
- No throat-clearing openers ("It is important to note that…").
- No em-dashes (replaced with commas or restructured sentences).
- No binary contrast structures ("Not X, but Y").
- No passive voice where actor is known.
- Active voice: every sentence has a human subject doing something.
- No Wh- sentence starters.

### 5. Register Naturalness
Adds contractions (it's, doesn't, we've) in informal/conversational contexts.
Introduces occasional sentence fragments where stylistically appropriate.
Varies paragraph-opening patterns (not every paragraph starts with a topic
sentence).

---

## Format Preservation Rules (CRITICAL)

These rules are non-negotiable. Violating them corrupts the document.

| Element | Rule |
|---------|------|
| `<w:rPr>` (run properties) | NEVER modify — contains bold, italic, font, size, color |
| `<w:pPr>` (paragraph properties) | NEVER modify — contains style, indent, spacing, list ref |
| `<w:ins>` / `<w:del>` | NEVER rewrite runs inside tracked changes |
| `<w:bookmarkStart>` / `<w:bookmarkEnd>` | NEVER remove — TOC and cross-reference anchors |
| `<w:hyperlink>` | Rewrite display text inside `<w:t>` only; preserve `r:id` attribute |
| Image `<w:drawing>` blocks | Do not touch |
| Table `<w:tbl>` structure | Preserve all; only rewrite `<w:t>` leaf content |
| `<w:fldChar>` / `<w:instrText>` | NEVER modify — page numbers, TOC fields |
| `word/styles.xml` | NEVER modify |
| `word/settings.xml` | NEVER modify |
| `[Content_Types].xml` | NEVER modify |
| `_rels/` directory | NEVER modify |
| `docProps/` (core.xml, app.xml) | Preserve — contains author metadata |

---

## Handling Special Cases

### Multi-column text
The column structure is in `<w:sectPr>`. Text still lives in `<w:t>` — safe to
rewrite as normal.

### Footnotes and endnotes
`word/footnotes.xml` and `word/endnotes.xml` have the same `<w:p>` / `<w:r>` /
`<w:t>` structure. Apply the same surgical replacement. Important: footnotes
often contain citations — skip paragraphs that consist mainly of URLs, DOIs,
author names, or years (they look like references).

### Tables
Rewrite `<w:t>` content in table cells. Keep cell structure intact. Do not
merge or split cells. Table headers (first row / `<w:tblHeader>`) can be
rewritten but with extra caution — users often reference exact table headers.

### Headers and footers
`word/header1.xml`, `word/footer1.xml` etc. Usually contain page numbers and
section titles. Rewrite only if the header/footer contains body text paragraphs
(rare). Most headers/footers should be left as-is.

---

## Detection Score Targets

After humanization, the output should score:

| Detector | Target |
|----------|--------|
| Turnitin AI Writing indicator | < 20 % |
| GPTZero | < 0.15 perplexity score (green) |
| ZeroGPT | < 10 % AI probability |
| Originality.ai | < 25 % AI score |

If scores remain high after one pass, run a second targeted pass on the
paragraphs that flagged, using the `[STYLE: aggressive]` prompt mode.

---

## Output Checklist

Before delivering the humanized `.docx`:

- [ ] All original styles present (`word/styles.xml` unchanged)
- [ ] Page count ± 1 page of original
- [ ] Word count within ±10 %
- [ ] No new `<w:r>` elements added (same run structure)
- [ ] Validation passes: `python scripts/office/validate.py output.docx`
- [ ] No surviving em-dashes in body text
- [ ] No surviving transition clichés ("Furthermore", "Moreover", "In conclusion")
- [ ] Heading text preserved or only minimally adjusted
- [ ] Images, tables, and tracked changes intact

---

## Dependencies

- `anthropic` Python SDK: `pip install anthropic --break-system-packages`
- `python-docx` (optional, for inspection): `pip install python-docx --break-system-packages`
- docx skill scripts: `scripts/office/unpack.py`, `scripts/office/pack.py`, `scripts/office/validate.py`
- `extract-text` CLI (pandoc-based)

See `references/humanizer-prompt.md` for the full system prompt.
See `references/ai-vocab.md` for the AI-signal word replacement list.
See `references/structures.md` for structural patterns to eliminate.
See `scripts/postprocess.py` for the rule-based post-processing script.
