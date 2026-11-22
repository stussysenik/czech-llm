# Tasks

Source plan: `tasks/plan.md` — update in place, checkboxes are the only record of progress.

## Task 1: uv project scaffold

**Description:** Create a minimal uv-managed Python project with a lockless dependency set (tokenizers only) and a `.gitignore` that keeps venv, data and caches out of version control.

**Acceptance criteria:**
- [x] `pyproject.toml` declares Python >=3.11 and `tokenizers`
- [x] `uv venv` succeeds and `.venv` is gitignored

**Verification:**
- [x] `uv sync` exits 0
- [x] `df -h /Users/senik` still shows >2 GiB free

**Dependencies:** None
**Files:** `pyproject.toml`, `.gitignore`
**Scope:** S

## Task 2: grammar rule tables

**Description:** Encode the diacritic rules and the model paradigm tables from RECIPE.md §2 as small Python data modules.

**Acceptance criteria:**
- [x] `rules/diacritics.py` exports minimal pairs and i/y after-consonant classes
- [x] `rules/paradigms.py` exports noun, verb and adjective tables with correct Czech forms

**Verification:**
- [x] `python -m rules.paradigms` prints all tables without KeyError

**Dependencies:** Task 1
**Files:** `rules/diacritics.py`, `rules/paradigms.py`
**Scope:** S

## Task 3: synthetic generator + self-test

**Description:** Emit rule-valid Czech JSONL training records for the five Stage-2 tasks, with a self-test that fails on empty or non-Czech records.

**Acceptance criteria:**
- [x] `python -m rules.generate --self-test` exits 0
- [x] Output JSONL has `task`, `prompt`, `completion`, `source` keys

**Verification:**
- [x] Generator runs; `wc -l data/synthetic.jsonl` > 100
- [x] Spot-check 5 records by eye

**Dependencies:** Task 2
**Files:** `rules/generate.py`, `data/synthetic.jsonl`
**Scope:** S

## Checkpoint: Foundation
- [x] Generator green, footprint green

## Task 4: tokenizer training script

**Description:** Train a byte-level BPE tokenizer on the synthetic set plus a tiny Czech sample, with NFC normalization and atomic `ř`/`ů`/`ě`.

**Acceptance criteria:**
- [x] `configs/tokenizer.json` records the BPE spec
- [x] Trained tokenizer round-trips `ř`, `ů`, `ě` without decomposing them

**Verification:**
- [x] `python tools/train_tokenizer.py` exits 0
- [x] Round-trip assertion passes

**Dependencies:** Task 3
**Files:** `configs/tokenizer.json`, `tools/train_tokenizer.py`, `tokenizer/`
**Scope:** S

## Checkpoint: Tokenizer
- [x] Round-trip proof printed

## Task 5: remote training notebook

**Description:** Build a Colab/Kaggle-compatible ipynb: install deps, load Czech GPT-2, mix synthetic grammar data with a Czech corpus slice, train, save, and sample-generation check.

**Acceptance criteria:**
- [x] Notebook is valid JSON
- [x] `BASE_MODEL` is a single variable near the top
- [x] A diacritic-and-agreement sample prompt is in the last cell

**Verification:**
- [x] `python -c "import json; json.load(open(...))"` exits 0
- [x] Cell count and cell types checked

**Dependencies:** Task 3
**Files:** `notebooks/train_colab.ipynb`
**Scope:** M

## Task 6: runbook

**Description:** README that states the hardware verdict, the exact local commands, the exact remote steps, and the one fork.

**Acceptance criteria:**
- [x] Names the free-tier requirement and the upload step
- [x] No step requires spending money

**Verification:**
- [x] README read end-to-end; commands match the scripts on disk

**Dependencies:** Task 5
**Files:** `README.md`
**Scope:** S

## Checkpoint: Complete
- [x] Notebook parses, runbook matches disk, journal updated
