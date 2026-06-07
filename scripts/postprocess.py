#!/usr/bin/env python3
"""
postprocess.py — Rule-based post-processing of document.xml after LLM rewriting.

Applies deterministic fixes that the LLM sometimes misses:
  1. Replaces Tier 1 AI-signal words in <w:t> elements
  2. Replaces em-dashes with commas or colons
  3. Removes transition clichés that survived the rewrite
  4. Reports remaining sentence-length uniformity (burstiness warning)

Usage:
    python scripts/postprocess.py unpacked/word/document.xml [--dry-run]
    python scripts/postprocess.py unpacked/word/document.xml --report

Does NOT modify paragraph structure, run count, or any XML attributes.
Only modifies the text content inside <w:t> elements.
"""

import re
import sys
import argparse
from pathlib import Path
from collections import Counter


# ---------------------------------------------------------------------------
# Tier 1 vocabulary replacements — applied as whole-word substitutions
# Order matters: longer phrases before shorter overlapping ones
# ---------------------------------------------------------------------------
VOCAB_REPLACEMENTS = [
    # Phrases (longer first)
    (r"\bin today's fast-paced world\b", "today"),
    (r"\bin today's world\b", "today"),
    (r"\bit is important to note that\b", ""),
    (r"\bit is worth noting that\b", ""),
    (r"\bit is worth noting\b", ""),
    (r"\bit is essential to\b", "you need to"),
    (r"\bit can be seen that\b", ""),
    (r"\bit is clear that\b", ""),
    (r"\bin essence,?\s*", "basically, "),
    (r"\bfurthermore,?\s*", ""),
    (r"\bmoreover,?\s*", ""),
    (r"\badditionally,?\s*", ""),
    (r"\bin conclusion,?\s*", ""),
    (r"\bto summarize,?\s*", "in short, "),
    (r"\bas a result,?\s*", "so "),
    (r"\bconsequently,?\s*", "so "),
    (r"\bneedless to say,?\s*", ""),
    (r"\bit goes without saying\s*(that)?\b", ""),
    (r"\bfirst and foremost,?\s*", "first, "),
    (r"\blast but not least,?\s*", "and finally, "),
    (r"\bby and large\b", "generally"),
    (r"\bwhen it comes to\b", "for"),
    (r"\bin the realm of\b", "in"),
    (r"\bwith regard to\b", "about"),
    (r"\bdue to the fact that\b", "because"),
    (r"\bin order to\b", "to"),
    (r"\bat this point in time\b", "now"),
    (r"\bin the event that\b", "if"),
    (r"\bin light of\b", "given"),
    (r"\bwith this in mind,?\s*", ""),
    (r"\bdelve into\b", "dig into"),
    (r"\bdelve deeper\b", "look more closely"),
    (r"\bdelve\b", "look at"),
    # Single words
    (r"\butilize\b", "use"),
    (r"\butilizes\b", "uses"),
    (r"\butilized\b", "used"),
    (r"\butilizing\b", "using"),
    (r"\bleverage\b(?! in| on| over| with| for| a | the )", "use"),
    (r"\bleverages\b", "uses"),
    (r"\bleveraged\b", "used"),
    (r"\bleveraging\b", "using"),
    (r"\bfacilitate\b", "help"),
    (r"\bfacilitates\b", "helps"),
    (r"\bfacilitated\b", "helped"),
    (r"\bdemonstrate\b(?!s |d |ing )", "show"),
    (r"\bdemonstrates\b", "shows"),
    (r"\bdemonstrated\b", "showed"),
    (r"\bimplement\b(?!ation|s\b|ed\b|ing\b)", "put in place"),
    (r"\bimplements\b", "puts in place"),
    (r"\bimplemented\b", "put in place"),
    (r"\brobust\b", "solid"),
    (r"\bcomprehensive\b", "complete"),
    (r"\bholistic\b", "broad"),
    (r"\binnovative\b", "new"),
    (r"\bcutting-edge\b", "current"),
    (r"\bstate-of-the-art\b", "best current"),
    (r"\bgame-changer\b", "major shift"),
    (r"\bparadigm\b", "model"),
    (r"\bsynergy\b", "combination"),
    (r"\bsynergies\b", "combinations"),
    (r"\bempower\b", "let"),
    (r"\bempowers\b", "lets"),
    (r"\bempowered\b", "let"),
    (r"\bpivotal\b", "key"),
    (r"\bcrucial\b", "critical"),
    (r"\bvital\b", "key"),
    (r"\bsignificantly\b", ""),  # cut adverb entirely
    (r"\bsubstantially\b", ""),  # cut adverb entirely
]

# Transition clichés at the start of a sentence
SENTENCE_START_FIXES = [
    (r"(?<=[.!?]\s)(Furthermore|Moreover|Additionally|In conclusion|To summarize|"
     r"As a result|Consequently|Needless to say|First and foremost|Last but not least),\s*",
     ""),
    # Wh- sentence starters — flag only (too complex for rule-based fix)
]

# Em-dash patterns
EM_DASH_PATTERN = re.compile(r'\s*[—–]\s*')


def replace_vocab(text: str, case_sensitive: bool = False) -> tuple[str, list[str]]:
    """Apply vocabulary replacements. Returns (new_text, list_of_changes)."""
    changes = []
    for pattern, replacement in VOCAB_REPLACEMENTS:
        flags = 0 if case_sensitive else re.IGNORECASE
        new_text = re.sub(pattern, replacement, text, flags=flags)
        if new_text != text:
            changes.append(f"  vocab: '{pattern}' → '{replacement}'")
            text = new_text
    # Clean up double spaces left by deletions
    text = re.sub(r'  +', ' ', text).strip()
    return text, changes


def replace_em_dashes(text: str) -> tuple[str, int]:
    """Replace em-dashes. Returns (new_text, count_replaced)."""
    matches = EM_DASH_PATTERN.findall(text)
    if not matches:
        return text, 0
    # Replace mid-sentence em-dashes with comma+space
    new_text = EM_DASH_PATTERN.sub(', ', text)
    # Clean up ", ." artifacts
    new_text = re.sub(r',\s*([.!?])', r'\1', new_text)
    return new_text, len(matches)


def extract_wt_text(xml_content: str) -> list[tuple[int, int, str]]:
    """
    Extract all <w:t> text spans with their positions.
    Returns list of (start, end, text) tuples.
    """
    pattern = re.compile(r'<w:t(?:[^>]*)>(.*?)</w:t>', re.DOTALL)
    return [(m.start(1), m.end(1), m.group(1)) for m in pattern.finditer(xml_content)]


def process_document_xml(xml_path: Path, dry_run: bool = False, report: bool = False) -> dict:
    """Process a document.xml file. Returns stats dict."""
    content = xml_path.read_text(encoding='utf-8')
    original = content

    total_changes = []
    em_dash_count = 0

    # Work on the text content of each <w:t> element
    # We process the full XML string with targeted replacements
    wt_pattern = re.compile(r'(<w:t(?:[^>]*)>)(.*?)(</w:t>)', re.DOTALL)

    def process_wt(match: re.Match) -> str:
        nonlocal em_dash_count
        open_tag, text, close_tag = match.group(1), match.group(2), match.group(3)

        # Skip empty tags
        if not text.strip():
            return match.group(0)

        # Apply vocab replacements
        new_text, changes = replace_vocab(text)
        total_changes.extend(changes)

        # Apply em-dash replacement
        new_text, n_dashes = replace_em_dashes(new_text)
        em_dash_count += n_dashes
        if n_dashes:
            total_changes.append(f"  em-dash: {n_dashes} replaced in: {text[:60]}…")

        return open_tag + new_text + close_tag

    new_content = wt_pattern.sub(process_wt, content)

    stats = {
        "changes": len(total_changes),
        "em_dashes_fixed": em_dash_count,
        "change_log": total_changes,
        "modified": new_content != original,
    }

    if report:
        print(f"\n=== Postprocess Report: {xml_path} ===")
        print(f"Total replacements: {len(total_changes)}")
        print(f"Em-dashes fixed: {em_dash_count}")
        if total_changes:
            print("\nChange log (first 30):")
            for c in total_changes[:30]:
                print(c)
        if not stats["modified"]:
            print("No changes made.")
        return stats

    if not dry_run and stats["modified"]:
        xml_path.write_text(new_content, encoding='utf-8')
        print(f"✓ Processed {xml_path}: {len(total_changes)} replacements, "
              f"{em_dash_count} em-dashes fixed.")
    elif dry_run:
        print(f"[DRY RUN] Would make {len(total_changes)} replacements, "
              f"fix {em_dash_count} em-dashes in {xml_path}")
    else:
        print(f"No changes needed in {xml_path}")

    return stats


def check_burstiness(xml_path: Path) -> None:
    """
    Report sentence-length distribution as a burstiness check.
    Flags paragraphs where all sentences are similar in length (low burstiness).
    """
    content = xml_path.read_text(encoding='utf-8')
    # Extract all text
    all_text = ' '.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', content, re.DOTALL))
    # Split into sentences (rough)
    sentences = re.split(r'(?<=[.!?])\s+', all_text)
    sentences = [s.strip() for s in sentences if len(s.split()) > 3]

    if not sentences:
        print("No sentences found for burstiness check.")
        return

    lengths = [len(s.split()) for s in sentences]
    avg = sum(lengths) / len(lengths)
    std = (sum((l - avg) ** 2 for l in lengths) / len(lengths)) ** 0.5

    print(f"\n=== Burstiness Check ===")
    print(f"Sentences analyzed: {len(sentences)}")
    print(f"Average length: {avg:.1f} words")
    print(f"Std deviation: {std:.1f} words")
    print(f"Min/Max: {min(lengths)} / {max(lengths)} words")
    length_dist = Counter(min(l // 5 * 5, 40) for l in lengths)
    print("Distribution (bucketed by 5):")
    for bucket in sorted(length_dist):
        label = f"{bucket}-{bucket+4}"
        bar = "█" * length_dist[bucket]
        print(f"  {label:8s}: {bar} ({length_dist[bucket]})")

    if std < 4:
        print("\n⚠  WARNING: Low burstiness (std < 4). Detectors will flag this.")
        print("   Run a second LLM pass with [STYLE: aggressive] on body paragraphs.")
    elif std < 6:
        print("\n⚡ CAUTION: Moderate burstiness. May pass most detectors.")
    else:
        print("\n✓ Good burstiness. Sentence lengths vary naturally.")


def main():
    parser = argparse.ArgumentParser(description="Post-process document.xml for humanization")
    parser.add_argument("xml_path", help="Path to unpacked/word/document.xml")
    parser.add_argument("--dry-run", action="store_true", help="Show changes without writing")
    parser.add_argument("--report", action="store_true", help="Verbose change report")
    parser.add_argument("--burstiness", action="store_true", help="Check sentence burstiness")
    args = parser.parse_args()

    xml_path = Path(args.xml_path)
    if not xml_path.exists():
        print(f"Error: {xml_path} not found", file=sys.stderr)
        sys.exit(1)

    stats = process_document_xml(xml_path, dry_run=args.dry_run, report=args.report)

    if args.burstiness or args.report:
        check_burstiness(xml_path)

    return 0 if stats["changes"] >= 0 else 1


if __name__ == "__main__":
    sys.exit(main())
