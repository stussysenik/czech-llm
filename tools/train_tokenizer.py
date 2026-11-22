"""Train the Czech byte-level BPE tokenizer on the rule set + a small Czech sample.

CPU only, no model weights. Run: python tools/train_tokenizer.py
"""

import json
from pathlib import Path

from tokenizers import Tokenizer, decoders, models, normalizers, pre_tokenizers, processors, trainers

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs/tokenizer.json"
DATA = ROOT / "data/synthetic.jsonl"
OUT = ROOT / "tokenizer/tokenizer.json"
UNK = "<unk>"

SAMPLE = [
    "Český jazyk má sedm pádů a tři rody.",
    "Každé ráno piji kávu a čtu noviny.",
    "Děti si hrají na zahradě pod starým dubem.",
    "Kůň běžel přes pole k řece.",
    "Město leží na břehu řeky.",
    "Pět studentů studuje českou gramatiku.",
    "Úhel dopadu se měří ve stupních.",
    "Důl byl hluboký a temný.",
    "Sůl se rozpustila ve vodě.",
    "Nůž ležel na stole vedle chleba.",
    "Píšu dopis příteli každý týden.",
    "Když prší, zůstávám doma.",
    "Pomáhám kamarádovi s úkoly.",
    "Zajímám se o historii a literaturu.",
    "Spoléhám se na tebe.",
    "Děkuji učiteli za radu.",
    "Dobrý den, jak se máte?",
    "Bílý kůň stál před domem.",
    "Cítím se dobře.",
    "Čtu knihu o české gramatice.",
]


def corpus() -> list[str]:
    lines = list(SAMPLE)
    for raw in DATA.read_text(encoding="utf-8").splitlines():
        row = json.loads(raw)
        lines += [row["prompt"], row["completion"]]
    return lines


def main() -> None:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))

    tok = Tokenizer(models.BPE(unk_token=UNK))
    tok.normalizer = normalizers.NFC()
    tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tok.decoder = decoders.ByteLevel()
    tok.post_processor = processors.ByteLevel(trim_offsets=False)

    trainer = trainers.BpeTrainer(
        vocab_size=cfg["vocab_size"],
        special_tokens=cfg["special_tokens"],
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
        show_progress=False,
    )
    tok.train_from_iterator(corpus(), trainer=trainer)

    # Do NOT add raw Unicode chars as AddedToken here. ByteLevel's decoder
    # expects byte-alphabet strings; raw chars decode to wrong bytes.
    # BPE training over Czech text produces the correct atomic merges itself.

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tok.save(str(OUT))

    for ch in cfg["atomic_chars"]:
        ids = tok.encode(ch).ids
        back = tok.decode(ids)
        assert back == ch, f"round-trip failed for {ch!r}: {back!r}"
        print(f"{ch}: {len(ids)} token(s), round-trip ok")
    for ch in ("ř", "ů", "ě"):
        assert len(tok.encode(ch).ids) == 1, f"{ch!r} is not a single token"
    print(f"saved {OUT} — vocab {tok.get_vocab_size()}")


if __name__ == "__main__":
    main()
