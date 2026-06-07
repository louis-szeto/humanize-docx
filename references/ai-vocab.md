# AI-Signal Vocabulary — Replacement List

These words and phrases appear at significantly higher rates in AI-generated
text than in human writing. Detectors (especially Turnitin's AI indicator) use
vocabulary frequency as a signal. Replace these wherever they appear in body text.

## Tier 1 — Near-certain AI markers (always replace)

| AI word/phrase | Natural replacement |
|----------------|---------------------|
| utilize / utilizes / utilized | use / uses / used |
| leverage (as verb) | use, apply, draw on, tap |
| delve into | dig into, look at, get into |
| delve deeper | go further, look more closely |
| it is important to note | worth knowing: / note that / (cut entirely) |
| it is worth noting | worth knowing: / note that / (cut entirely) |
| in essence | basically / at its core / in short |
| furthermore | also / on top of that / and |
| moreover | and / beyond that / also |
| additionally | also / and / on top of that |
| in conclusion | to wrap up / so / (just end — no signal) |
| to summarize | in short / the short version |
| it can be seen that | (cut — restate as active sentence) |
| it is clear that | clearly, / obviously, / (cut) |
| in today's world | today / now / currently |
| in today's fast-paced world | today / (cut the throat-clearing entirely) |
| as a result | so / because of this / which means |
| consequently | so / which means / as a result |
| significantly | (cut or replace with concrete number/qualifier) |
| substantial / substantially | large / real / measurable |
| facilitate | help / enable / allow / make possible |
| demonstrate | show / prove / reveal |
| implement | put in place / roll out / build / run |
| robust | strong / reliable / solid |
| comprehensive | complete / full / thorough |
| holistic | broad / full-picture / all-around |
| innovative | new / fresh / different |
| cutting-edge | new / current / recent |
| state-of-the-art | best current / today's best |
| game-changer | big shift / major change |
| paradigm | model / framework / way of thinking |
| ecosystem | environment / network / world |
| synergy / synergies | combination / working together |
| empower | give / let / allow / help |
| pivotal | key / central / critical |
| crucial | key / critical / essential |
| vital | key / necessary / needed |

## Tier 2 — Frequent AI phrases (replace in flagged paragraphs)

| AI phrase | Natural replacement |
|-----------|---------------------|
| plays a crucial role in | matters for / shapes / drives |
| it is essential to | you need to / (restructure as imperative) |
| there is a need for | we need / the field needs |
| this paper/study aims to | this paper/study looks at / we examined |
| in order to | to |
| due to the fact that | because |
| at this point in time | now / currently / at this point |
| in the event that | if |
| with regard to | about / on / for |
| in terms of | for / about / when it comes to |
| a wide range of | many / various / a variety of |
| a number of | several / many / some |
| on the other hand | but / yet / in contrast |
| it should be noted that | note that / importantly / (cut) |
| as mentioned above | as noted / (rephrase with specific reference) |
| as discussed below | (just proceed — no signpost needed) |
| in light of | given / considering / because of |
| with this in mind | so / keeping that in mind / (cut) |
| it goes without saying | (cut — if it goes without saying, don't say it) |
| needless to say | (cut entirely) |
| last but not least | finally / and also |
| first and foremost | first / most importantly |
| in the realm of | in / within / across |
| when it comes to | for / on / with |
| by and large | generally / mostly / overall |
| for all intents and purposes | effectively / in practice / essentially |

## Tier 3 — Em-dash and structural patterns (fix in XML postprocess)

| Pattern | Fix |
|---------|-----|
| X — Y (em-dash mid-sentence) | Replace with comma, colon, or restructure into two sentences |
| Not X, but Y | Just say Y |
| X, Y, and Z (three-item list ending sentences) | Vary to two items, or break into separate sentences |
| Sentences starting with "What", "When", "Where", "Which", "Who" | Restructure: flip subject and predicate |
| Paragraph ending with a punchy one-liner / quote-bait | Vary — end with a detail or a question |

---

## Detection Notes

**Turnitin's AI indicator** primarily scores on:
1. Perplexity (how predictable each word is)
2. Burstiness (sentence length variation)
3. Vocabulary frequency (how often words appear in AI training corpora)
4. Structural patterns (passive constructions, transition formula density)

Replacing Tier 1 words and applying the humanizer prompt handles all four.

**GPTZero** is more sensitive to perplexity. The `[STYLE: aggressive]` mode
is most effective against it.

**ZeroGPT** uses a character-level model. The multi-language translation chain
technique (rewriting → translating to a distant language → translating back)
is effective but may introduce subtle errors — use only on non-technical content.
