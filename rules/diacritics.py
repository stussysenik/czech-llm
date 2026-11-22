"""Diacritic rules from RECIPE.md section 2.1. Data + one cheap checker.

The generator uses these as labelled pairs. The model is never told to
imitate these strings as prose — they are a training signal only.
"""

# Linguistic contrast pairs — BOTH members are correct Czech words.
# Kept as reference only; never used as diacritic-restoration labels.
MINIMAL_PAIRS = [
    ("mít", "mýt"),       # have / wash — i vs y
    ("rada", "ráda"),     # advice / glad(f) — a vs á
    ("pas", "pás"),       # passport / belt — a vs á
]

# (correct, corrupted). The corrupted form is what informal web text produces.
# These are the only pairs valid as diacritic-restoration labels.
RESTORE_PAIRS = [
    ("kůň", "kúň"),       # horse — ů inside stem
    ("úhel", "ůhel"),     # angle — ú word-initial
    ("pět", "pet"),       # five — ě stripped
    ("město", "mesto"),   # town — ě stripped
    ("děti", "deti"),     # children — ě stripped
    ("řeka", "reka"),     # river — ř stripped
    ("cítit", "cýtit"),   # feel — i after c
    ("bílý", "býlý"),     # white — lexical i/y
]

# After these, y/ý is never written.
IY_ALWAYS_I = {"č", "š", "ž", "ř", "j", "c", "ď", "ť", "ň"}

# After d/t/n: i/í/ě means palatalized [ď/ť/ň], y/ý means hard.
IY_SOFT_DTN = {"d", "t", "n"}

# Native words after h, k, r take y/ý (ch is a digraph, handled by the corpus).
IY_HARD_NATIVE = {"h", "k", "r"}

# b p v f m s z — lexical; rules stop here and the corpus decides.

# ů <-> o is the real morphological teacher, not the surface spelling rule.
U_ALTERNATIONS = [
    ("kůň", "koně"),
    ("sůl", "solený"),
    ("důl", "dolina"),
    ("nůž", "nože"),
]


def check_word(word: str) -> list[str]:
    """Return rule violations for one lowercased Czech word."""
    problems: list[str] = []
    if word.startswith("ů"):
        problems.append("ů cannot start a word; use ú")
    for i, ch in enumerate(word[:-1]):
        if ch in IY_ALWAYS_I and word[i + 1] in "yý":
            problems.append(f"y/ý after {ch} must be i/í")
    return problems
