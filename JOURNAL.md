# Journal

Append-only. Decisions and context live here; views (RECIPE.md) are rewritten from it.

## 2026-11-22

- Opened the project on an empty workspace; teacher-mode design only, no training code.
- Wrote `RECIPE.md`: Czech-native, grammar-grounded training recipe. Decision — "no translation" is a hard constraint: parallel corpora are diagnostic only, never a generation target or prompt source.
- Decision — grammar is a first-class training signal via five stages: rule contract, diacritic/paradigm pretext tasks, Czech-only instruction tuning, soft grammar reward, optional constrained decoding.
- Decision — `ř` and `ů` stay atomic in the tokenizer; NFC normalization; diacritic preservation enforced in the clean training track.
- Decision — rule engine and morphological analyzer act as scorers only, never generators, to avoid stilted output.
- Next: expand §2 of RECIPE.md into `GRAMMAR.md` and the `rules/` generator; validate the contract with native review before spending compute.

### 2026-11-22 — foundation build

- Decision — training moves to a free T4 (Colab/Kaggle); this M4 is foundation-only. Binding constraint is 3.7 GiB free disk, not RAM. No weights downloaded locally, no spend.
- Built `pyproject.toml` + `.gitignore`; `uv sync` green (tokenizers 0.23.3), disk still 3.7 GiB.
- Built `rules/diacritics.py` + `rules/paradigms.py`; import green. Generator emits 132 Czech-only JSONL records; self-test exits 0.
- Fixed data bug — three "minimal pairs" were both-valid words, invalid as restoration labels. Split `MINIMAL_PAIRS` (reference) from `RESTORE_PAIRS` (corrupted→correct).
- Trained byte-level BPE tokenizer; `ř/ů/ě/č/š/ž/ď/ň` single tokens, `ť` two, full sentences round-trip. Vocab 825 on the smoke set.
- Fixed tokenizer bug — manual `AddedToken` for raw Unicode chars broke the ByteLevel decoder (`ě`→`\x1b`). Removed; BPE training produces correct atomic merges. Recorded in tokenizer config rationale.
- Wrote `notebooks/train_colab.ipynb` (9 cells): install → mount → mix rule data with Czech Wikipedia → train → save → sample. Valid JSON, `BASE_MODEL` is a single top variable.
- Wrote `README.md` runbook with the hardware verdict, local verify commands, the one upload, and the fork. All six tasks verified; ledger closed.

### 2026-11-22 — from-scratch direction + publish

- Decision — owner asked for a from-scratch path; recorded as `RECIPE.md` §9 (6 layers × 512 dim × 8 heads, 256 context, ~30M params, random init). Pretrained path in §5 stays as the fast proof; §9 is the durable v1.
- Decision — §9 trains on three Czech-only losses: causal LM + diacritic restoration + paradigm completion. Rule engine and MorphoDiTa score, never generate.
- Decision — four GitHub repos recorded as unconfirmed candidates for the grammar contract and scoring (`qiq/Czech-morphology`, `Innokentii-Smirnov/CzechFST`, `lukyjanek/czech-inflectional-classifier`, `ercanipek/czech-gec`). None selected, none a generation source.
- Remote — private repo `stussysenik/czech-llm` created; `origin` added; default branch `main`. Owner authorized publish this turn.
- Published the verified foundation: rules, tokenizer, notebook, docs; ledger closed 26/26.
