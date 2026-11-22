# Czech LLM Recipe — Grammar-Grounded, Czech-Native

**Role:** design recipe (teacher mode). No training code yet — this is the direction and the reasoning that makes it durable.

**Date:** 2026-11-22

---

## Context

Goal: a generative model whose Czech is produced *from Czech grammar*, not reached by way of another language. "No translation" is a hard design constraint: parallel corpora may be used only as a diagnostic instrument, never as the source of the model's voice or as a training target.

The thesis: for a morphologically rich, diacritic-bearing, free-word-order language, the cheapest path to quality is not more scale but **more grammar per token** — encode Czech's rule system into the tokenizer, the pretext tasks, the instruction set, the reward, and the decoder. The model reasons in Czech because its whole training signal is Czech and its objectives are Czech linguistic objects ( paradigms, cases, aspect, diacritics ), not translated strings.

```mermaid
flowchart TD
    A[Czech-only corpus + rule inventory] --> B[Stage 0: tokenizer + grammar contract]
    B --> C[Stage 1: continued pretraining + diacritic & paradigm objectives]
    C --> D[Stage 2: grammar-grounded Czech instruction tuning]
    D --> E[Stage 3: grammar-reward preference optimization]
    E --> F[Stage 4: constrained decoding at inference]
    F --> G[Eval: diacritics, agreement, aspect, native rating]
    G -->|errors| A
```

---

## 1. Why Czech breaks a generic recipe

| Property | Consequence for the model |
|---|---|
| Diacritics are phonemic and morphological | `a/á`, `by/bý`, `mít/mýt`, `rada/ráda` are different words. Dropping marks is a meaning error, not a cosmetic one. |
| 7 cases × 3 genders × 2 numbers (+ masculine animate) | Nouns, adjectives, determiners and past-tense verbs must agree across long distances. |
| Aspect (perfective / imperfective) | Present form of a perfective verb is a *future* (`napíšu` = I will write). Getting aspect wrong changes tense. |
| Free word order + topic–focus articulation | Surface order is driven by information structure, not by a fixed SVO template. A translation-shaped model will sound foreign. |
| Clitics in Wackernagel (2nd) position | `jsem, se, si, mi, ho, byl bych` must attach to the clause's first constituent, not travel with the verb. |
| Lexical i/y and ě/e | Some distinctions are etymological, not phonological — rules get the model most of the way, data must finish. |
| Rich valency | Each verb governs its own case frame (`pomáhat + dat`, `číst + acc`, `zajímat se o + acc`). |

Design consequence: treat grammar as a **first-class training signal**, not as an afterthought patched on at inference.

---

## 2. The rule inventory (the grammar contract)

This is the load-bearing artifact. It is compiled once, stored as data (a table / small rule engine), and consumed by stages 2, 3 and 4. It is not prose in the model's prompt.

### 2.1 Diacritics and orthography

Inventory: short/long vowels `a á e é i í y ý o ó u ú`, plus `ě`, `ů`; consonants with caron `č ř š ž ď ť ň`.

- **Long vowels:** `á é í ó ú ý`. `ó` is largely analogical/loanword; length is still phonemic.
- **`ů` vs `ú`:** long `u` is written `ú` at the start of a word (`úterý`, `úhel`, `ústa`) and `ů` inside the stem (`kůň`, `stůl`, `důl`, `nůž`). Morphological alternation is the real teacher: `ů ↔ o` in derived forms (`kůň/koně`, `sůl/solený`, `důl/dolina`). Train the alternation, not just the spelling.
- **i/y after consonants:**
  - After `č š ž ř j c ď ť ň` → always `i/í` (never `y/ý`): `číst`, `šít`, `žít`, `řeka`, `jít`, `cítit`.
  - After `d t n` → `i/í/ě` signals a soft consonant [ď/ť/ň] (`dítě`, `ticho`, `něco`); `y/ý` signals hard (`dým`, `týden`, `nýbrž`). Here diacritic choice = palatalization choice.
  - After `h ch k r` → `y/ý` in native words (`hýbat`, `chýba`, `kývat`, `rýma`); `i` mainly in loans.
  - After `b p v f m s z` → both occur; the choice is lexical/etymological (`mít` vs `mýt`, `bílý` vs `být`). Rules cannot settle this — the corpus must.
- **`ě`:** written after `d t n` (`děti`, `tělo`, `něco`) and after `b p m v f s z` in set positions (`pět`, `město`, `vědět`); after hard `h ch k r` write `e`. After `ř` write `e` (`řeč`, `moře`).
- **`ř`:** a near-unique Czech phoneme (palatalized r, [rʒ]/[ɼ]); keep it atomic in the vocabulary — never decompose it.
- **Orthographic era:** normalize training text to current (post-2018) orthography; tag pre-reform text so the model can read it but does not imitate it.

### 2.2 Nouns — declension contract

- 7 cases: nominative, genitive, dative, accusative, vocative, locative, instrumental.
- 3 genders, with **masculine split into animate / inanimate**. This is not a detail: animate masculine accusative = genitive (`vidím psa`), inanimate accusative = nominative (`vidím stůl`).
- ~14 productive paradigms (`vzory`): `muž, muzeum, stroj, dub`; `žena, jiskra, ulice, dlaň, píseň`; `město, moře, úsilí, kuře, datum`.
- Encode as `(lemma, gender, animacy, stem-type, case, number) → form`. Generate full tables programmatically; every table row is a training example.

### 2.3 Verbs — the richest signal

- **Aspect pairs:** `dělat/udělat`, `psát/napsat`, `číst/přečíst`, `brát/vzít`, `jít/dojít`. Prefixes (`do-, na-, o-, od-, po-, pod-, před-, pře-, s-, vy-, za-, pro-, roz-, u-, z-`) are the main aspect/meaning engine — train prefix→aspect→sense as a structured task.
- **Iteratives:** `jít/chodit`, `nést/nosit`, `vézt/vozit`, `číst/čítat`. Aspect and iteration are different axes; keep them separate in the rule table.
- **Conjugation:** five traditional classes, taught through model verbs (`dělat → dělám`, `činit → činím`, `rozumět → rozumím`, `brát → beru`, `pít → piji`). Encode person/number endings as tables, not as examples.
- **Tense/aspect interaction:** imperfective present = present (`dělám`); perfective present form = future (`napíšu`); imperfective future = `budu dělat`.
- **Past tense agrees with the subject** in gender and number: `dělal / dělala / dělalo / dělali / dělaly`. The auxiliary `jsem` is a clitic; both orders (`dělal jsem` / `jsem dělal`) are grammatical with different focus.
- **Irregular anchor verbs:** `být` (jsem, jsi, je, jsme, jste, jsou / byl… / budu… / bych…), `jít`, `mít`, `chtít`, `moci`, `vědět`, `dát`. Give these dedicated dense tables.
- **Non-finite:** infinitive, present/minulý participle (`dělající`, `udělaný`), verbal noun (`dělání`, `čtení`), transgressive (`dělaje`, `udělav`) — mostly for reading/analysis, low generation priority.

### 2.4 Syntax and agreement

- Subject–verb agreement in person and number; adjective/determiner–noun agreement in case, number, gender, animacy.
- Clitics occupy second position in the clause (`jsem, jsi, se, si, mi, ti, ho, mu, ji, je, mě, tě`); generate minimal pairs for placement.
- Valency frames as data: `pomáhat + dat`, `dát + acc + dat`, `číst + acc`, `zajímat se o + acc`, `spoléhat se na + acc`, `děkovat + dat`, `učit se + dat`? (use `učit se něco` / `učit se od někoho` — encode the actual frames).
- Preposition governance: `do/od/bez + gen`, `k/ke + dat`, `na/v + acc|loc`, `s/se + instr`, `pro + acc`.
- Negation: `ne-` on the verb; the object stays accusative (`nemám auto`) — do not import a genitive-of-negation rule from other Slavic languages.
- Numerals: `dva/tři/čtyři + nom-pl` (or gen-sg for inanimates in some styles), `pět+ + gen-pl`.

---

## 3. Data plan (Czech only)

- **Backbone:** Czech National Corpus (synchronic subcorpora), Czech Wikipedia, licensed books, Czech legislation/official text, technical and medical text.
- **Informal register:** Czech forums/Reddit/comments — frequently written *without* diacritics. Keep as a separate, labeled register so the model can read it but does not default to it.
- **Rule-generated synthetic set:** the entire rule inventory rendered as correct sentences — every paradigm row, every aspect pair, every valency frame, every minimal pair (a/á, i/y, ů/ú, ě/e), every agreement violation as a labeled negative. This is the "grammar-dense" portion and it is small enough to audit by hand.
- **Parallel corpora (InterCorp/ParaCzech):** diagnostic only. Never a generation target, never a prompt source. This is the operational meaning of "no translation."
- **Cleaning:** dedupe, normalize orthographic era, preserve diacritics in the clean track, keep a parallel no-diacritic track for robustness and restoration training.

---

## 4. Tokenizer

- Byte-level BPE, **NFC** normalization so `č, ř, ů, ě` stay single codepoints; document the choice. If byte-fallback is used, add explicit handling so a diacritic letter never becomes "base letter + stray combining mark" in the middle of a morpheme.
- Vocabulary 64k–128k so common inflected forms and diacritic-bearing stems earn their own tokens rather than being shredded.
- Never decompose `ř` or `ů`.
- Add task tokens: `<restoring-diacritics>`, `<complete-paradigm>`, `<check-agreement>`, `<choose-aspect>`.

---

## 5. Training stages

1. **Stage 0 — tokenizer + grammar contract.** Compile §2 into a machine-readable rule table and a small rule engine. This artifact is the single source of truth for the later stages.
2. **Stage 1 — Czech continued pretraining.** Causal LM on clean diacritic-preserving Czech. Add two pretext objectives: (a) *diacritic restoration* — strip marks from a span, predict them; (b) *paradigm completion* — mask an ending given lemma+features. Both make the model attend to exactly the distinctions that generic LM loss underweights.
3. **Stage 2 — grammar-grounded instruction tuning.** Czech-only prompts and targets. Task mix: correct continuation, diacritic restoration, paradigm completion, agreement repair, aspect selection, valency/case-frame completion, clitic placement. Every target is authored or validated against §2.
4. **Stage 3 — preference optimization with a grammar reward.** DPO/RL over pairs where the preferred output is rule-correct. Reward = LM likelihood + λ·(rule-engine score) + μ·(diacritic correctness). The rule engine and a morphological analyzer (e.g. MorphoDiTa) act as **scorers only** — never as generators, so the output stays natural.
5. **Stage 4 — constrained decoding (optional, soft).** Finite-state/grammar constraints for case agreement and diacritic validity at beam-search time, with an escape hatch so constraints never flatten style into telegraphic text.

Architecture: a standard decoder-only transformer is sufficient. The grammar comes from the data and objectives. An optional multi-task auxiliary head (POS / case / number / gender / diacritic-present) can be trained jointly and kept only to drive stage-4 constraints.

---

## 6. Evaluation

- **Intrinsic:** perplexity on held-out diacritic-preserving Czech; diacritic restoration accuracy (per-letter and per-word); paradigm-completion accuracy; agreement-error rate; aspect-choice accuracy in context.
- **Acceptability benchmark:** build from the synthetic minimal pairs and held-out paradigm cells — grammatical vs ungrammatical, including the trap cases (animate accusative, perfective-in-present, clitic placement, i/y).
- **Human:** native-speaker rating of "would a Czech say this," naturalness, and register fit. This is a user-owned gate — not self-graded.
- **Explicitly excluded:** BLEU or any score against translations. It would measure translation similarity, which is the thing we opted out of.

---

## 7. Failure modes to design against

| Risk | Countermeasure |
|---|---|
| Diacritic collapse from web text | Diacritic-preserving clean track + restoration objective; never train generation on the no-diacritic track. |
| Stilted, over-regularized output | Grammar reward is soft; rule engine scores, does not generate; keep an escape hatch in constrained decoding. |
| Perfective used in present | Explicit aspect→tense task and trap examples in the acceptability set. |
| Clitic drift | Second-position minimal pairs in stage 2 and 3. |
| Lexical i/y errors | Rules cover the productive cases; the remaining lexical cases are left to corpus frequency — accept and measure them. |
| Animacy errors in accusative | Dedicated animate/inanimate minimal pairs and a named metric. |

---

## 8. Deliverables / next steps

- [ ] `GRAMMAR.md` — expand §2 into the full machine-readable rule table (the contract).
- [ ] `rules/` — rule engine + paradigm generator that emits the synthetic set.
- [ ] `data/` manifest — corpus list, licensing, orthographic-era tags.
- [ ] Tokenizer training script + vocabulary audit for `ř`, `ů`, `ě`.
- [ ] Stage 1 config with the two pretext objectives wired in.
- [ ] Acceptability benchmark v0 from minimal pairs.

Operating note: the first four steps are pure data + rules and cost no GPU; validate the grammar contract against native review before spending compute.

---

## 9. From-scratch v1 — the owner-requested direction

The pretrained path in §5 is the fast proof. This section records the from-scratch direction as the durable v1: a small Czech-only transformer whose weights start random and whose only signal is Czech grammar and Czech text. No pretrained weights, no English, no parallel corpus as target or prompt source.

### 9.1 Model spec

| Field | Value |
|---|---|
| Architecture | decoder-only transformer, random init (no pretrained weights) |
| Layers | 6 |
| Model dim | 512 |
| Attention heads | 8 (64 dim per head) |
| Context | 256 tokens |
| Vocabulary | byte-level BPE, NFC, ~24k; `ř/ů/ě` atomic |
| Parameters | ~30M (embeddings dominate at this vocab) |
| Precision | fp16 on T4 |
| Seeding | fixed seed, recorded with every run |

Rationale: 256 context is enough for a paradigm cell or a clause, the unit of every grammar objective in §2. 6×512 is the smallest stack that holds case agreement across a clause without overfitting the tiny synthetic set. ~30M keeps a full from-scratch run inside a free T4 session.

### 9.2 Objectives

Training is a weighted sum of three Czech-only losses; the rule data supplies all three labels:

1. **Causal LM** — next-token cross-entropy on clean diacritic-preserving Czech (corpus + `data/synthetic.jsonl`). The general language signal.
2. **Diacritic restoration** — strip a span of marks, predict the marked span. Teaches `a/á`, `i/y`, `ů/ú`, `ě/e` distinctions that plain LM loss underweights.
3. **Paradigm completion** — mask an ending given lemma + features (case, number, gender, person, aspect). Teaches the declension/conjugation tables as a generative skill, not a memorized string.

`Loss = CE_lm + λ·CE_restore + μ·CE_paradigm`. λ and μ are sweep knobs. The rule engine and MorphoDiTa **score, never generate** (§2, §5).

### 9.3 Expected behavior

The acceptance test is behavioral, not a loss number. Two smoke prompts, answered in Czech:

- `Doplň diakritiku: „mesto“` → `město`
- `Uveď 1. osobu singuláru slovesa „psát“` → `píšu`

Beyond the smoke set: correct animate accusative (`vidím psa`), perfective-in-present read as future (`napíšu` = I will write), and second-position clitics (`dělal jsem` / `jsem dělal`). A native-speaker rating of "would a Czech say this" is the final gate and is owner-owned (§6).

### 9.4 GitHub tool candidates

Candidate sources for the machine-readable grammar contract (§2) and for scoring. These are **candidates, not selected dependencies** — the owner referred to "the github" without naming a repo, so confirm against native review before wiring any in:

- `qiq/Czech-morphology` — morphology tables; candidate to fill out §2.2/2.3 paradigms
- `Innokentii-Smirnov/CzechFST` — finite-state morphology; candidate for soft constrained decoding (§4/§5)
- `lukyjanek/czech-inflectional-classifier` — inflection classification; candidate for scoring paradigm correctness
- `ercanipek/czech-gec` — grammatical error correction; candidate for the §6 acceptability set
- MorphoDiTa — already named in §5 as the reference scorer

Licensing and Czech-nativity of each must be checked before use. None is a generation source.

### 9.5 Status

Documented direction only. The notebook in `notebooks/` still runs the pretrained path (§5). Swapping `BASE_MODEL` for a from-scratch config with these hyperparameters is the next implementation step, recorded here so the decision is durable before any GPU spend.
