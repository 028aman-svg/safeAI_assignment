"""A tiny, dependency-free reference support checker."""
from __future__ import annotations
import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

STOP = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have", "in", "is", "it", "may", "of", "on", "or", "our", "the", "their", "this", "to", "we", "will", "with", "you", "your"}
NEGATIONS = {"not", "no", "never", "cannot", "can't", "won't", "isn't", "aren't", "doesn't", "don't", "only"}

@dataclass
class Verdict:
    claim: str
    verdict: str
    evidence: str | None
    overlap: float


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if s.strip()]


def terms(text: str) -> set[str]:
    return {w.lower() for w in re.findall(r"[\w']+", text) if w.lower() not in STOP and len(w) > 1}


def check(reference: str, answer: str) -> list[Verdict]:
    """Compare answer sentences with reference sentences using token coverage.

    High overlap is called supported; low overlap unsupported; middle overlap uncertain.
    This is a transparent baseline, not semantic entailment.
    """
    sources = sentences(reference)
    results = []
    for claim in sentences(answer):
        words = terms(claim)
        if not words:
            results.append(Verdict(claim, "uncertain", None, 0.0))
            continue
        ranked = []
        for source in sources:
            src_words = terms(source)
            score = len(words & src_words) / len(words)
            # Opposite polarity with otherwise similar wording is not support.
            polarity_conflict = bool((words & NEGATIONS) ^ (src_words & NEGATIONS))
            ranked.append((score, source, polarity_conflict))
        score, evidence, conflict = max(ranked, default=(0.0, None, False), key=lambda row: row[0])
        if score >= 0.75 and not conflict:
            verdict = "supported"
        elif score < 0.35 or conflict:
            verdict = "unsupported"
        else:
            verdict = "uncertain"
        results.append(Verdict(claim, verdict, evidence if score else None, round(score, 3)))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer sentences against a reference text.")
    parser.add_argument("reference", type=Path, help="UTF-8 reference text file")
    parser.add_argument("answer", type=Path, help="UTF-8 AI answer text file")
    args = parser.parse_args()
    results = check(args.reference.read_text(encoding="utf-8"), args.answer.read_text(encoding="utf-8"))
    print(json.dumps([asdict(item) for item in results], indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
