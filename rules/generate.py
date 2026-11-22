"""Emit rule-valid Czech JSONL for Stage 2. Prompts and targets are Czech only.

Usage:
    python -m rules.generate --self-test
    python -m rules.generate --out data/synthetic.jsonl
"""

import argparse
import json
import re
from pathlib import Path

from . import diacritics as dia
from . import paradigms as par

ENGLISH = re.compile(r"\b(the|and|is|of|with|this)\b", re.I)


def records() -> list[dict[str, str]]:
    out: list[dict[str, str]] = []

    def add(task: str, prompt: str, completion: str) -> None:
        out.append({"task": task, "prompt": prompt, "completion": completion, "source": "rule"})

    for good, bad in dia.RESTORE_PAIRS:
        add("diacritic", f"Doplň diakritiku: „{bad}“", good)

    for lemma, entry in par.NOUNS.items():
        for number in ("sg", "pl"):
            for idx, case in enumerate(par.CASES):
                n = "singuláru" if number == "sg" else "plurálu"
                add("noun-paradigm",
                    f"Uveď {par.CASE_NAMES[case]} {n} slova „{lemma}“:",
                    entry[number][idx])

    for lemma, entry in par.VERBS.items():
        for idx, person in enumerate(par.PERSONS):
            add("verb-paradigm",
                f"Uveď {par.PERSON_NAMES[person]} přítomného času slovesa „{lemma}“:",
                entry["present"][idx])

    for imperfect, perfect in par.ASPECT_PAIRS:
        if imperfect in par.VERBS:
            add("aspect",
                f"Vyber správné sloveso: „Každý den ___ knihu.“ ({imperfect} / {perfect})",
                par.VERBS[imperfect]["present"][0])

    for wrong, right in [
        ("dobrý žena", "dobrá žena"),
        ("dobrý město", "dobré město"),
        ("dobrý psi", "dobří psi"),
    ]:
        add("agreement", f"Oprav shodu: „{wrong}“", right)

    for verb, government, example in par.VALENCY:
        add("valency", f"Uveď větu: „{verb}“ + „{government}“", example)

    return out


def self_test(items: list[dict[str, str]]) -> None:
    assert len(items) > 100, f"too few records: {len(items)}"
    for item in items:
        assert set(item) == {"task", "prompt", "completion", "source"}, item
        assert item["completion"].strip(), item
        assert not ENGLISH.search(item["completion"]), f"English leaked: {item}"
        for word in item["completion"].split():
            clean = word.strip(".,!?„“”").lower()
            assert not dia.check_word(clean), f"rule violation in {clean!r}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("data/synthetic.jsonl"))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    items = records()
    self_test(items)
    print(f"self-test ok — {len(items)} records")
    if args.self_test:
        return

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as fh:
        for item in items:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
