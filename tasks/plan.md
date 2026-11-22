# Implementation Plan: Czech LLM Foundation + Overnight Training Path

Source spec: `/Users/senik/Desktop/czech-llm/RECIPE.md`

## Overview

The device is the wrong place for the training run and the right place for the foundation. Build the CPU-only foundation locally (grammar rules, synthetic data, tokenizer config), then hand a ready-to-run notebook to a free T4 on Colab or Kaggle for the overnight run. No model weights are downloaded to this machine.

Owner-requested from-scratch v1 is specified in `RECIPE.md` §9 (6 layers × 512 dim × 8 heads, 256 context, ~30M params, random init, three Czech-only losses). This plan covers the foundation and the pretrained proof; §9 is the next build phase after publication.

## Hardware facts (terminal-verified 2026-11-22)

- MacBook Air M4, 10 CPU cores (4P/6E), 8-core GPU, Metal 4
- 16 GB unified memory
- **3.8 GiB free disk** — the binding constraint, not RAM
- Python 3.13.12, `uv`, `brew` present; no ML libraries installed

## Architecture decisions

- **Local = Stage 0 only.** Rule engine, synthetic data, tokenizer training. All CPU, ~100 MB footprint. Rationale: disk and thermal envelope make local training the wrong trade even where memory would allow a 0.5B LoRA.
- **Remote = free T4 (Colab or Kaggle).** Rationale: 16 GB VRAM fits a Czech GPT-2 (124M) full fine-tune or a small-model LoRA with room for the grammar mix. No spend.
- **Base model default `lchaloupsky/czech-gpt2-oscar`** (MIT, Czech-native, text-generation, verified via HuggingFace API 2026-11-22). Configurable in the notebook. Rationale: already Czech-pretrained; byte-level BPE matches our tokenizer decision; honors "no translation".
- **Rule engine scores, never generates prose.** The generator emits rule-valid Czech strings; the final model still produces the output.
- **No money, no download of weights on this device.** Owner login gates Colab/Kaggle; that is the only external dependency.

## Task List

### Phase 1: Local foundation (CPU, no GPU, no weights)
- [ ] Task 1: uv project scaffold + `.gitignore` + smoke check
- [ ] Task 2: diacritic and paradigm rule tables
- [ ] Task 3: synthetic JSONL generator + self-test

### Checkpoint: Foundation
- [ ] Generator exits 0 and emits valid Czech-only JSONL
- [ ] Footprint check confirms well under 3.8 GiB

### Phase 2: Tokenizer
- [ ] Task 4: tokenizer config + CPU-only training script + smoke test

### Checkpoint: Tokenizer
- [ ] Trained tokenizer round-trips `ř`, `ů`, `ě` as single tokens

### Phase 3: Overnight run
- [ ] Task 5: Colab/Kaggle notebook (install → load → train → sample)
- [ ] Task 6: README runbook with exact steps and the fork

### Checkpoint: Complete
- [ ] Notebook JSON parses; all required cells present
- [ ] Runbook names the one command / one upload the owner must do

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| 3.8 GiB free disk | High | CPU-only deps; no model weights locally; venv inside project; re-check `df` after install |
| Colab/Kaggle login is owner-gated | High | Prepare everything offline; owner runs one notebook. No attempt to auth on their behalf |
| Wrong base model | Medium | Verified via HF API; model id is a single config variable at the top of the notebook |
| Stilted rule-generated output | Medium | Synthetic set is a fraction of the mix; real Czech corpus is the majority; grammar used as signal, not template |
| Thermal throttling on M4 Air | Low | Local work is seconds of CPU, not sustained training |

## Open Questions

- None blocking. The only decision left is the training tier (Colab vs Kaggle vs paid GPU), which is presented as a fork at the end, not an interview.
