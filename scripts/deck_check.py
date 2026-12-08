#!/usr/bin/env python3
"""Compare the text of an old deck and a rebuilt deck, using two text dumps.

Usage:
    python -I scripts/deck_check.py old.txt new.txt [--max-words 60]

Each dump starts every slide with a line "[slide N]", then one line per body
paragraph, then one line "notes: ..." (empty when the slide has no notes).
See references/claim-inventory.md for how to produce the dumps.

Reports numbers lost, claims lost, dense slides, missing notes, slide count
change, banned words, dashes and emoji in the new deck. Prints a score out of
100. Exits 0 always; this is a report, not a gate. Standard library only.
"""
import argparse
import re

BANNED = [
    "delve", "seamless", "robust", "leverage", "elevate", "unlock", "tapestry",
    "crucial", "pivotal", "landscape", "journey", "empower", "harness",
    "streamline", "holistic", "synergy", "game-changer", "cutting-edge",
    "comprehensive", "powerful",
]
EM_DASH = "\u2014"
EN_DASH = "\u2013"
DASH_ENTITY = re.compile(r"&(?:mdash|ndash|#8212|#8211);", re.I)
DOUBLE_HYPHEN = re.compile(r"\s--\s")
EMOJI = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?[%kKMB]?")
STOP = {
    "that", "this", "with", "from", "were", "have", "been", "will", "into", "their",
    "there", "which", "about", "after", "before", "over", "under", "these", "those",
    "what", "when", "where", "also", "than", "then", "they", "them", "your", "more",
    "most", "just", "only", "other", "such", "each", "many", "some", "was", "and",
    "for", "the", "are", "its", "our", "but", "not", "one", "two",
}


def normalise_numbers(s):
    s = re.sub(r"\s*percent\b", "%", s, flags=re.I)
    s = re.sub(r"\s*million\b", "M", s, flags=re.I)
    s = re.sub(r"\s*billion\b", "B", s, flags=re.I)
    s = re.sub(r"\s*thousand\b", "k", s, flags=re.I)
    return s


def numbers_in(s):
    found = []
    for tok in NUMBER.findall(normalise_numbers(s)):
        found.append(tok.replace(",", ""))
    return found


def content_words(s):
    return {w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in STOP}


def parse(text):
    slides = []
    current = None
    for line in text.splitlines():
        m = re.match(r"^\[slide\s+(\d+)\]\s*$", line.strip(), re.I)
        if m:
            current = {"num": int(m.group(1)), "body": [], "notes": ""}
            slides.append(current)
            continue
        if current is None or not line.strip():
            continue
        if line.strip().lower().startswith("notes:"):
            current["notes"] = line.strip()[6:].strip()
        else:
            current["body"].append(line.strip())
    return slides


def claims_of(slides):
    out = []
    for slide in slides:
        for line in slide["body"]:
            for sent in re.split(r"(?<=[.!?])\s+", line):
                if len(sent.split()) >= 6:
                    out.append((slide["num"], sent.strip()))
    return out


def main():
    ap = argparse.ArgumentParser(description="Compare an old and a rebuilt deck text dump.")
    ap.add_argument("old", help="text dump of the source deck")
    ap.add_argument("new", help="text dump of the rebuilt deck")
    ap.add_argument("--max-words", type=int, default=60, help="word limit per slide body (default 60)")
    args = ap.parse_args()

    with open(args.old, encoding="utf-8") as fh:
        old = parse(fh.read())
    with open(args.new, encoding="utf-8") as fh:
        new = parse(fh.read())

    print(f"deck-check: {args.old} vs {args.new}")
    print()
    if not new:
        print("  [FAIL] new dump has no [slide N] lines")
        print()
        print("Score: 0/100")
        return

    results = []  # (rule, cost, details list)

    # Numbers
    new_text_all = " ".join(" ".join(s["body"]) + " " + s["notes"] for s in new)
    new_numbers = set(numbers_in(new_text_all))
    lost_numbers = []
    for slide in old:
        for n in numbers_in(" ".join(slide["body"])):
            if n not in new_numbers and (slide["num"], n) not in lost_numbers:
                lost_numbers.append((slide["num"], n))
    results.append(("numbers kept from the source", min(40, 6 * len(lost_numbers)),
                    [f"slide {s} lost {n}" for s, n in lost_numbers]))

    # Claims (word coverage against the whole new text)
    new_words = content_words(new_text_all)
    lost_claims = []
    for num, sent in claims_of(old):
        cw = content_words(sent)
        if not cw:
            continue
        if len(cw & new_words) / len(cw) < 0.5:
            lost_claims.append((num, sent))
    results.append(("claims kept from the source", min(28, 4 * len(lost_claims)),
                    [f"slide {s}: {c[:90]}" for s, c in lost_claims[:6]]))

    # Density
    dense = []
    for slide in new:
        words = sum(len(line.split()) for line in slide["body"])
        if words > args.max_words:
            dense.append(f"slide {slide['num']} has {words} words")
    results.append((f"slide body at or under {args.max_words} words", min(16, 4 * len(dense)), dense))

    # Notes
    missing = [f"slide {s['num']}" for s in new if not s["notes"]]
    results.append(("speaker notes on every slide", min(12, 2 * len(missing)), missing))

    # Slide count
    count_cost = 6 if len(old) != len(new) else 0
    results.append(("slide count matches source", count_cost,
                    [] if not count_cost else [f"source {len(old)}, rebuild {len(new)}"]))

    # Copy rules on the new deck
    banned_hits = []
    for word in BANNED:
        n = len(re.findall(r"\b" + re.escape(word) + r"\b", new_text_all, re.I))
        if n:
            banned_hits.append(f"{word} x{n}")
    results.append(("no banned words", min(8, 2 * len(banned_hits)), banned_hits))

    dashes = (new_text_all.count(EM_DASH) + new_text_all.count(EN_DASH)
              + len(DASH_ENTITY.findall(new_text_all)) + len(DOUBLE_HYPHEN.findall(new_text_all)))
    results.append(("no em or en dashes", min(9, 3 * dashes), [f"found {dashes}"] if dashes else []))

    emoji = len(EMOJI.findall(new_text_all))
    results.append(("no emoji", min(9, 3 * emoji), [f"found {emoji}"] if emoji else []))

    total_cost = 0
    failed = 0
    for rule, cost, details in results:
        total_cost += cost
        if cost:
            failed += 1
            print(f"  [FAIL] {rule}, -{cost}")
            for d in details:
                print(f"         - {d}")
        else:
            print(f"  [PASS] {rule}")

    score = max(0, 100 - total_cost)
    print()
    print(f"Source: {len(old)} slides, {len(claims_of(old))} claims, {len(set(numbers_in(' '.join(' '.join(s['body']) for s in old))))} distinct numbers.")
    print(f"Rebuild: {len(new)} slides, {sum(len(s['body']) for s in new)} body lines.")
    print(f"{failed} rule(s) failed.")
    print(f"Score: {score}/100")


if __name__ == "__main__":
    main()
