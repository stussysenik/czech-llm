# Czech LLM — grammar-grounded foundation

Czech-native only. Parallel corpora are diagnostic, never a generation target or prompt source.

## Hardware verdict

Training runs on a free T4, not on this Mac.

- MacBook Air M4 (10 CPU, 8-core GPU, 16 GB unified) — 3.7 GiB free disk; foundation-only
- Free T4 on Colab or Kaggle — 16 GB VRAM fits a Czech GPT-2 (124M) fine-tune with room for the grammar mix
- Base model `lchaloupsky/czech-gpt2-oscar` (MIT, Czech-native, byte-level BPE)
- No money spent; no model weights downloaded on this device

## What is on disk

- `RECIPE.md` — design: five grammar stages, rule inventory, and §9 from-scratch v1 spec
- `rules/` — diacritic and paradigm tables + generator (132 Czech-only JSONL records)
- `data/synthetic.jsonl` — the training signal to upload
- `tokenizer/` — byte-level BPE; `ř`, `ů`, `ě` are single tokens
- `notebooks/train_colab.ipynb` — the overnight run (install → load → train → sample)
- `tasks/plan.md`, `tasks/todo.md`, `JOURNAL.md` — plan, ledger, decision log

## Local commands (already run; re-run to verify)

```bash
cd /Users/senik/Desktop/czech-llm
.venv/bin/python -m rules.generate --self-test
.venv/bin/python tools/train_tokenizer.py
.venv/bin/python -c "import json; json.load(open('notebooks/train_colab.ipynb'))"
```

All three exit 0. Everything is CPU-only; footprint stays under ~100 MB.

## Remote steps (owner login required)

1. Pick Colab or Kaggle. Both are free-tier T4; neither needs payment details for compute.
2. Upload `data/synthetic.jsonl` to one location:
   - Colab — Google Drive at `MyDrive/czech-llm/data/synthetic.jsonl`
   - Kaggle — a dataset named `czech-llm` (file at the dataset root)
3. Open `notebooks/train_colab.ipynb` in that environment and run all cells.
4. The notebook mounts Drive or reads `/kaggle/input`, trains for `MAX_STEPS` (default 1500), saves to Drive or `/kaggle/working`, then prints two sample generations.

No step buys anything. If a provider asks for a card, stop — that is a different tier.

## Tuning knobs (top of notebook)

- `BASE_MODEL` — swap the Czech base model in one place
- `USE_WIKI` / `WIKI_SLICES` — real Czech corpus majority vs rule-only
- `RULE_OVERSAMPLE` — how often the grammar set repeats in the mix
- `MAX_STEPS`, `BLOCK_SIZE` — run length and context

## Remote

Private repo: https://github.com/stussysenik/czech-llm — branch `main`, owner `stussysenik`.

## Fork

Recommended: push the verified foundation, then run the pretrained notebook on a free T4 tonight; data upload is the only manual step.

From-scratch alternative: implement `RECIPE.md` §9 (6×512, 256 context, random init) as the durable v1 — no GPU spend until native review passes.

Stop and run nothing until a native speaker reviews the rule tables.
