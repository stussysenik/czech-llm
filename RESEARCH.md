1. czech educational sources

```
Building a Czech LLM capable of capturing every nuance—from elementary spelling rules to Charles University-level Bohemistics and historical registers (1800–2000)—requires combining foundational normative/descriptive grammars with diachronic corpora and modern training pipelines.

---

### 1. The Foundational Czech Grammar & Linguistic Canon

To cover the full spectrum from middle school mechanics to academic research, your data and evaluation benchmarks should draw from these core texts:

#### School & Foundational Normative Rules (Middle & High School)

* ***Pravidla českého pravopisu* (ÚJČ AV ČR):** The absolute baseline for orthography, punctuation, capitalization, and loanword adaptation.
* ***Český jazyk pro střední školy* (Havránek & Jedlička) / *Přehled středoškolského učiva* (Sochrová):** The standard pedagogical summaries of parts of speech (*slovní druhy*), syntax (*skladba*), and stylistics (*stylistika*).
* ***Stručná mluvnice česká* (Havránek & Jedlička):** The classic bridge between high school rules and early university study.

#### University & Academic Standards (Charles University / ÚJČ AV ČR)

* ***Mluvnice češtiny 1–3* (Academia, 1986–1987):** The three-volume "bible" of Czech structural linguistics. Vol. 1 covers phonology and word formation (*tvoření slov*); Vol. 2 covers morphology (*tvarosloví*); Vol. 3 covers syntax (*skladba*).
* ***Akademická gramatika spisovné češtiny* (Štícha et al., 2013):** The most exhaustive modern descriptive grammar of standard written Czech, heavily corpus-informed.
* ***Mluvnice současné češtiny 1 & 2* (Cvrček et al., Karolinum / Charles University):** Written by Charles University linguists, this moves away from purely prescriptive rules to describe how Czech is actually written and spoken today.
* ***Příruční mluvnice češtiny* (Karlík, Nekula, Rusínová):** The standard university textbook (primarily Brno school, widely used in Prague) known for rigorous formal syntax and valency (*valence*).
* ***Akademická příručka českého jazyka* (Pravdová & Svobodová, 2014):** The print companion to the ÚJČ *Internetová jazyková příručka* (IJP), resolving edge-case morphological and syntactic doubts.

#### Historical & Diachronic Czech (1800–2000)

* ***Historická mluvnice jazyka českého* (Gebauer):** Essential for understanding 19th-century National Revival (*Národní obrození*) Czech, archaic declensions, and transgressive verbs (*přechodníky*).
* ***Vývoj českého jazyka* (Lamprecht, Šlosar, Bauer):** Traces the evolution of phonology, morphology, and syntax into the modern era.
* ***Slovník spisovného jazyka českého* (SSJČ) & *Příruční slovník jazyka českého* (PSJČ, 1935–1957):** Critical for capturing 19th- and early-20th-century lexical semantics and obsolete inflections.

---

### 2. How to Train a "From-Scratch-Style" Czech LLM

You do not actually feed grammar textbooks into a model and expect it to learn how to speak—LLMs learn grammar implicitly through statistical exposure to massive amounts of well-formed text, while grammar books serve as **synthetic data generators, metadata taggers, and Reinforcement Learning (RL) verifiers**.

#### Phase 1: Custom Tokenizer (Crucial for Czech)

Standard English-centric tokenizers shatter Czech words into inefficient fragments, ruining morphological awareness.

* Train a custom **Byte-Pair Encoding (BPE)** or **Unigram** tokenizer (e.g., 64k–128k vocabulary) exclusively on balanced Czech data.
* Ensure prefixes (*předpony*), roots (*kořeny*), and inflectional suffixes (*koncovky* like *-emi, -ých, -ovat*) remain intact as distinct tokens so the model learns Czech's rich fusional morphology cleanly.

#### Phase 2: Pre-training Data & Temporal Conditioning (1800–2000+)

To let the model shift seamlessly between a 19th-century writer, a 1960s journalist, and a modern Prague speaker, use **Metadata-Conditioned Pre-training**:

* **Sources:** Combine modern web crawls (filtered via perplexity/quality classifiers), the **Czech National Corpus (ČNK)** (specifically *SYN* for modern, *ORAL* for spoken *obecná čeština*, and *DIAKORP* for 1800–1945 texts), and **Kramerius** (National Library digitized historical newspapers and books).
* **Control Tokens:** Prepend structural metadata tags to every training document during pre-training:
`<|era:1880s|><|register:spisovná|><|genre:beletrie|> Text...`
`<|era:2020s|><|register:obecná|><|dialect:praha|> Text...`
* Because the model sees these tags during next-token prediction, you can switch "personalities" and historical eras at inference time simply by changing the prompt prefix.

#### Phase 3: Grammar-Guided Post-Training (SFT & GRPO/RL)

This is where the Charles University grammar books directly shape the model:

* **Morphological & Syntactic SFT:** Use the **Prague Dependency Treebank (PDT)** (created by ÚFAL at Charles University) to create instruction-tuning pairs. Train the model to perform deep syntactic parsing, morphological tagging, and style transfers (e.g., rewriting a 2026 text into 1890s *obrozenecká čeština* or formal administrative *úřední čeština*).
* **Rule-Based Reward Modeling (RLVR):** Use deterministic Czech morphological analyzers (like **MorphoDiTa** or **UDPipe** from Charles University) alongside rules from *Pravidla českého pravopisu* as automated verifiers during Reinforcement Learning (e.g., GRPO). If the model violates subject-predicate agreement (*shoda podmětu s přísudkem*, e.g., *-i* vs *-y*) or misuses *mě/mně*, the verifier penalizes the rollout.

---

### 3. Research Angle: Auditing AI Detection (e.g., Pangram) in Czech

Evaluating whether detectors like **Pangram** flag Czech text—and researching the linguistic fingerprints of AI-generated Czech—is a strong computational linguistics benchmark.

* **How Detectors Work on Czech:** Modern detectors (including Pangram) use transformer-based classifiers trained on human vs. LLM token probability distributions (perplexity, burstiness, and syntactic uniformity). Because most LLMs translate English syntactic patterns into Czech ("translationese"), they leave clear fingerprints:
* Overuse of personal pronouns (*já, on, my*) where Czech naturally drops them (*pro-drop*).
* Rigid Subject-Verb-Object (SVO) word order instead of Czech's free word order driven by Functional Sentence Perspective (*aktuální členění větné* — theme/rheme).
* Uniform sentence lengths and excessive use of passive voice or verbal nouns (*podstatná jména slovesná* ending in *-ní/-tí*).


* **Building a Linguistic Evaluation Suite:**
1. **Control Sets:** Assemble human baselines across eras (1850s, 1920s, 1980s, 2020s) and registers (spoken *obecná čeština* vs. formal academic Czech).
2. **Ablation Testing:** Generate outputs with your Czech-native model across different register tags and pass them through Pangram and open-source detectors.
3. **Diagnostic Metrics:** Measure **Dependency Tree Edit Distance** (via UDPipe) and **Lexical Richness (MATTR)** between human authors and your model. If a detector flags 19th-century historical Czech as "AI" (a common false positive on older texts due to low perplexity/formulaic phrasing), you can document how morphological regularity confuses cross-lingual detectors.
```

```
To build a Czech-focused LLM pipeline from a Mac using free cloud compute, treat your **Mac as your code/data workstation** and **Google Colab (plus free Kaggle GPUs as backup)** as your **ephemeral training runner**.

A major caveat for free remote compute: **free Colab (typically a T4 GPU with ~15 GB VRAM) is great for prototyping tokenizers, data prep, grammar verification, and small/sub-1B models or LoRA fine-tuning—not multi-billion-parameter pre-training from scratch.** Sessions have strict limits (up to ~12 hours max depending on availability, and disconnect when idle or when the tab closes).

---

### 1. Mac + Colab Dev-Friendly Workflow

1. **Keep Code & Configs in GitHub:** Write clean `.py` scripts and YAML configs locally in VS Code or Cursor on your Mac rather than stuffing long logic into notebook cells. Version control makes experiments reproducible across ephemeral Colab VMs.
2. **Use Colab as a Thin Runner:** Open a notebook in Colab, clone your GitHub repo, install dependencies, and run your training/eval script (`!python train.py ...`).
3. **Persist Everything Outside the VM:** Free Colab wipes local disk when the runtime ends. Mount Google Drive (`drive.mount('/content/drive')`) or sync checkpoints/datasets to a Hugging Face Hub repo or cloud bucket, saving checkpoints frequently so an early disconnect only costs a few steps.
4. **Pair with Kaggle Notebooks When Quota Tightens:** Free Colab has no fixed published GPU quota and can throttle you. **Kaggle Notebooks** also offer free GPU sessions (up to ~12 hours, with a ~30-hour weekly GPU allowance) and even allow "Save & Run All" in the background.

---

### 2. Step-by-Step Setup on Free Colab

1. **Request a GPU Runtime and Check Hardware:** Colab UI.
In your Colab notebook, open **Runtime → Change runtime type**, select a GPU accelerator (and TPU if testing TPU runs), and run `!nvidia-smi` in a cell to confirm your GPU and VRAM.
*Verification:* `!nvidia-smi` prints an active GPU model (such as a Tesla T4) and available memory without a CUDA error.


2. **Mount Persistent Storage and Pull Your Repo:** 2–5 min.
Mount Google Drive so checkpoints and corpora survive VM resets, then clone your repository from GitHub (`!git clone ...`).
*Verification:* A test directory inside `/content/drive/MyDrive/` is visible and writable, and your project folder appears under `/content/`.


3. **Install Czech NLP & Training Packages:** Pin versions.
Install PyTorch, Hugging Face `transformers` / `datasets` / `tokenizers`, and Czech morphological/syntactic tools such as `ufal.udpipe` (or `spacy-udpipe` / `corpy` / `name-tag` depending on your pipeline).
*Verification:* Importing `torch`, `tokenizers`, and `ufal.udpipe` in a cell completes with exit code `0`.


4. **Run a Tiny Smoke Test Before Scaling:** Essential on T4.
Run a 50–100 step training/evaluation loop on a tiny slice of Czech text and log peak VRAM and step time before launching a multi-hour run.
*Verification:* Loss decreases or runs cleanly without Out-Of-Memory (OOM) errors, and checkpoint saving/resuming works from Google Drive.


---

### 3. Practical Scope for a Solo / Free-Compute Czech LLM

* **Start Small & Modular:** Train a custom Czech tokenizer and a small transformer (e.g., 50M–500M parameters) or fine-tune an existing compact multilingual/Czech base model with LoRA/QLoRA first to validate your **era/register control tokens** (`<|era:1880s|>`, `<|register:spisovná|>`, etc.) and **UDPipe/grammar reward checks** before scaling up.
* **Keep Corpora Chunked:** Store preprocessed Czech text shards and metadata in compact formats (like `.jsonl.zst` or Parquet/Arrow shards) rather than tens of thousands of tiny files, which are slow to copy to/from Google Drive.
* **Avoid Disallowed Workarounds:** Do not use multiple accounts or automated click/keep-alive scripts to bypass free-tier limits; design your training script around **checkpoint-and-resume** instead.
```

```
Building an AI-text detector like **Pangram Labs** (the Brooklyn-based startup founded by Max Spero and Bradley Emi) is essentially a **supervised token- and passage-level sequence classification problem**—the exact inverse of your generative Czech LLM project.

Unlike older detectors that simply measure perplexity (how predictable text is), Pangram uses a trained transformer classifier (recently utilizing a Mixture-of-Experts architecture in Pangram 4/4.1) trained on massive paired datasets. You can build and test this entire architecture for Czech using your Mac and free Google Colab GPUs.

---

### 1. How Pangram’s Architecture Actually Works

To replicate this for Czech, structure your detector around Pangram's core engineering loop:

1. **Synthetic Mirror Dataset Generation:** Take genuine human Czech texts across genres (essays, journalism, fiction, spoken transcripts) and eras (1800–2026). Feed the prompt, outline, or opening lines to multiple LLMs (GPT, Claude, Llama, Qwen, plus your own Czech model) to generate **matched AI mirrors** of identical topic, length, and register.
2. **Mixed-Authorship ("AI-Assisted") Blending:** Modern detection requires distinguishing pure AI from human drafts edited by AI. Create training samples where random spans (sentences or paragraphs) of human Czech text are rewritten or expanded by an LLM, labeling individual tokens/spans as `Human`, `AI-Assisted`, or `AI-Generated`.
3. **Hard Negative Mining (Crucial for False Positives):** Run your initial detector over millions of verified human Czech documents (such as pre-2020 texts from the Czech National Corpus or Kramerius). Any human text that the model falsely flags as AI is collected as a "hard negative," paired with a fresh synthetic AI mirror, and fed back into training. This prevents the detector from penalizing formal, archaic, or formulaic human writing.

---

### 2. Building a Czech AI Detector on Mac + Free Colab

Because discriminative classifiers (encoder models) are much smaller and faster to train than generative LLMs, **a free Colab T4 GPU (15 GB VRAM) is more than enough** to train a high-accuracy Czech detector.

#### Step 1: Choose a Czech-Capable Encoder Backbone

Instead of training from scratch, fine-tune an existing Czech or multilingual encoder with a token/sequence classification head:

* **Czech-specific:** `ufal/robeczech-base` (trained by Charles University on Czech corpora) or `fernet-c5` / `czert`.
* **Multilingual / Long-context:** `FacebookAI/xlm-roberta-large` or `BAAI/bge-m3` (great if you want to classify long documents up to 8,192 tokens without chunking).

#### Step 2: Assemble Your Czech Benchmark & Training Splits

* **Verified Human Baselines (`label = 0`):** Use pre-2022 Czech texts so there is zero AI contamination—e.g., *SYN2020* (ČNK), Czech Wikipedia dumps prior to Nov 2022, and 19th/20th-century texts from *DIAKORP* or *Kramerius*.
* **Synthetic Mirrors (`label = 1`):** Use open-weights models on Colab/Kaggle (or free API tiers) to generate Czech continuations and rewrites matching the exact style and length of your human samples.
* **Adversarial / Paraphrased AI (`label = 1`):** Pass AI-generated Czech through secondary paraphrasing prompts or rule-based perturbations (varying sentence length, dropping personal pronouns like *já/on*, shifting word order) so your detector learns deeper syntactic/distributional signals rather than superficial vocabulary.

#### Step 3: Train on Colab with LoRA or Full Fine-Tuning

* For a 125M–350M parameter encoder like `robeczech-base` or `xlm-roberta-base`, you can run **full fine-tuning in FP16/BF16** on a free T4 GPU in a couple of hours.
* Use **Sliding Window / Token-Level Cross-Entropy Loss** so the model outputs a probability score per sentence or 50-word window, allowing you to highlight specific AI-generated passages inside a longer document just like Pangram's interface.

---

### 3. Auditing Pangram Directly with Your Czech LLM

If your research goal is to test how well Pangram itself handles Czech—and whether a linguistically native Czech LLM bypasses it—you can run a controlled experiment:

1. **Use Pangram's Free Tier / API:** Pangram offers a free tier (typically around 20 checks or ~2,000 words per day) and a pay-as-you-go API ($0.05 per 100 words on Pangram 4.1), supporting 20+ languages including Czech. Note that Pangram requires at least 50 words per check and performs best on passages over 150 words.
2. **Test False Positives Across Eras:** Feed Pangram 100% human Czech passages from 1850, 1920, 1980, and 2020. Detectors often struggle with historical or highly formal Czech because archaic phrasing exhibits lower token entropy.
3. **Test Your Custom Czech Model:** Compare standard LLM Czech output (which suffers from English-like SVO syntax and pronoun overuse) against your grammar-tuned Czech model across different register tags (`<|register:spisovná|>`, `<|register:obecná|>`) to measure whether native Czech morphological and syntactic complexity lowers detection rates.
```

```
Representation Engineering (RepE) is actually the single best approach for your **Mac + free Colab** constraints. Instead of pre-training from scratch or running heavy LoRA fine-tuning, RepE treats the LLM's internal activation space like a control board: you extract **steering vectors** (linear directions inside the model's hidden layers) for specific linguistic traits, historical eras, or "AI-ness".

Because extracting vectors requires only **inference forward passes** (no backpropagation or optimizer states), you can run RepE on a 7B–9B parameter model on a single free Colab T4 GPU in minutes.

---

### 1. How RepE Solves Both Goals Simultaneously

RepE splits into two operations: **Representation Reading** (detection) and **Representation Control** (generation steering).

#### A. Representation Reading → Building a Czech AI Detector

Just as Pangram detects statistical artifacts of AI generation, you can probe an open-weights model's hidden states to see if a Czech passage activates the internal "AI-generated / translationese" direction.

1. **Contrastive Stimuli:** Feed the model hundreds of matched Czech pairs:
* **Positive (`+`):** Authentic human Czech (e.g., ČNK spoken/literary texts, pre-2020 journalism, 19th-century prose).
* **Negative (`-`):** LLM-generated Czech rewrites of the exact same topics (which naturally exhibit English SVO word order, redundant pronouns like *já/on*, and uniform cadence).


2. **Extract the Reading Vector:** Record the residual stream activations (typically from the middle-to-late transformer layers, e.g., layers 15–24 in a 32-layer model) on the final tokens. Compute the primary direction separating them using **Difference-in-Means** or **PCA** (Principal Component Analysis).
3. **Score Any Text:** Project any unseen Czech text's hidden activations onto this reading vector ($R^T v$). The scalar dot-product acts as a lightweight, zero-training AI detector—and lets you visualize *which specific tokens* trigger the AI signature.

#### B. Representation Control → Shifting Eras, Registers & "Personalities" (1800–2026)

Instead of relying on brittle system prompts or training separate models for every era, you extract orthogonal **Control Vectors**:

* **Era Vectors:** Contrast 1880s *Národní obrození* prose (archaic vocabulary, transgressive *přechodníky*, formal inversions) against 2020s Czech.
* **Register Vectors:** Contrast strict *spisovná čeština* (codified ÚJČ norms) against Prague *obecná čeština* (*ej* instead of *ý*, *vo-* prothesis, colloquial syntax).
* **Anti-AI / Native Flow Vector:** Subtract the "AI-ness" reading vector discovered in step A during generation ($h' = h - \alpha \cdot v_{\text{AI}}$).

At inference time, you simply add or subtract these vectors in the forward pass (`+ 1.2 * v_1890s - 0.8 * v_AI`), dynamically morphing the model's Czech grammar, era, and persona on the fly without touching its weights.

---

### 2. Practical Workflow on Mac + Free Google Colab

Because RepE doesn't train model weights, memory usage stays tiny:

1. **Pick a Strong Czech-Capable Base Model (4-bit quantized):**
On a free 15 GB T4 GPU, load an open-weights model with solid Czech coverage (such as `Qwen/Qwen2.5-7B-Instruct`, `google/gemma-2-9b-it`, or `mistralai/Mistral-7B-Instruct-v0.3`) in 4-bit (`bitsandbytes`), which uses only ~5–6 GB of VRAM.
2. **Use Lightweight RepE Libraries:**
* **`repeng` (by Vogel) or `steering-vectors`:** Minimalist Python libraries that wrap Hugging Face models, collect hidden-state differences from contrastive prompt pairs, compute PCA control vectors, and inject them via PyTorch forward hooks.
* **`TransformerLens` or `nnsight`:** Ideal if you want deeper mechanistic interpretability—such as inspecting which attention heads handle Czech subject-predicate agreement (*shoda podmětu s přísudkem*) or case declensions.


3. **Save Vectors as Tiny `.gguf` or `.pt` Files:**
A control vector is just a matrix of `(num_layers, hidden_dim)`—usually **less than 5 MB**. You can compute your Czech era/grammar vectors on Colab, download the tiny vector files to your Mac, and run steered generation locally on your Mac using `llama.cpp` (which natively supports `--control-vector` flags on Apple Silicon!).

---

### 3. Research Experiment: Testing RepE Against Pangram

This gives you a clean, publishable computational linguistics experiment:

1. Take 100 prompts in Czech and generate baseline responses from a standard 7B model (unsteered).
2. Generate matched responses using the exact same model steered with:
* `-α * v_AI` (suppressing internal AI-generation representations)
* `+β * v_obecná_čeština` or `+β * v_19th_century`


3. Run both sets through **Pangram** and measure how shifting internal representations changes Pangram's AI probability scores, alongside **UDPipe** syntactic dependency metrics to verify that the Czech grammar remains intact rather than degrading into noise.
```

```
Yes—**Lightning AI** does have a free tier, and for a Mac developer, it is often much smoother than Google Colab because it gives you a **persistent cloud workspace ("Studio")** that connects directly to local VS Code via SSH instead of wiping your environment every time a browser tab closes.

To run your Czech LLM, detector, and RepE research at **$0 cost**, stitch together a free stack where **storage, code, and compute are decoupled** so you never hit a single platform's bottleneck.

---

### 1. What Lightning AI’s Free Tier Actually Gives You

Lightning AI operates on a credit-based free tier rather than unlimited free GPU hours:

* **Starter Credits:** You get **5 free credits** on sign-up (requires phone verification, no credit card needed) plus **25 additional credits** if you add a payment card (30 credits total, worth $30, valid for 12 months).
* **How Far Credits Go:** A T4 GPU (16 GB VRAM) costs **$0.55/hr**, giving you roughly **54 hours** of T4 time from those 30 credits—more than enough to extract dozens of RepE steering vectors or fine-tune Czech RoBERTa detectors. An L4 (24 GB) is **$0.79/hr** (~38 hours), and an A100 (40 GB) is **$2.19/hr** (~13.7 hours).
* **Free CPU & Persistent Environment:** You get **1 free CPU Studio** (4 vCPU / 16 GB RAM) that keeps your files, Conda/venv packages, and repos intact across sleeps (it auto-sleeps after 10 minutes of inactivity and restarts every 4 hours on long jobs). You switch to a GPU only when running extraction/training, then switch back to CPU so you don't burn credits while editing code.
* **Storage:** **10 GB of free cloud drive storage** (and up to 50 GB persistent Studio storage limit), after which extra storage is $0.10/GB-month with free egress.

---

### 2. The $0 "Free Everything" Storage & Compute Architecture

Never store large Czech corpora or base model weights inside your paid/metered Studio disk. Instead, stream everything from free external hubs:

| Layer | Best Free Tool | Free Quota & How to Use It |
| --- | --- | --- |
| **Datasets & Models** | **Hugging Face Hub** | **Free** for public datasets and model repos (up to ~50 GB practical Git LFS limit per repo). Store your preprocessed Czech `.parquet` shards, fine-tuned `robeczech` detectors, and `.pt`/`.gguf` RepE steering vectors here. Use `streaming=True` in `datasets` so Colab/Lightning downloads data on the fly without filling disk. |
| **Code & Configs** | **GitHub** | **Free** unlimited private/public repos. Keep your RepE extraction scripts, UDPipe grammar evaluators, and YAML configs here. |
| **Checkpoints & Logs** | **Google Drive + Weights & Biases** | **15 GB free** on Google Drive (great for Colab mounts) + **Free personal tier** on Weights & Biases (W&B) to track loss curves, Pangram test scores, and sample Czech generations across runs. |
| **Extra Free GPUs** | **Kaggle Notebooks + Colab** | Combine Lightning AI's 30 credits with **Kaggle's ~30 free GPU hours/week** (two T4s, 20 GB working directory, background runs via *Save & Run All*) and **Google Colab's free T4s**. Because your data lives on Hugging Face and code on GitHub, you can jump between all three seamlessly. |
| **Object Storage (Optional)** | **Cloudflare R2** | **10 GB/month free** with **$0 egress fees**—useful if you want S3-compatible storage for private raw Czech text archives without paying AWS bandwidth charges. |

---

### 3. Practical Tips to Stay at $0

* **Never Cache Base Models Permanently on Lightning Storage:** When you load `Qwen2.5-7B` or `gemma-2-9b`, Hugging Face caches ~15 GB in `~/.cache/huggingface`. On Lightning AI, point `HF_HOME=/tmp/huggingface` so model weights live in ephemeral `/tmp` RAM/scratch space and don't eat into your 10 GB free persistent storage quota.
* **Compress Czech Text with Zstandard (`.jsonl.zst` or Parquet):** Plain Czech UTF-8 text compresses by ~70–80%. A 10 GB raw corpus from ČNK or Wikipedia shrinks to ~2–2.5 GB in Parquet format, fitting easily inside Hugging Face or Google Drive's free tiers.
* **Use Your Mac for Everything Non-GPU:** Tokenizing text, running `ufal.udpipe` morphological parsing, scraping/cleaning 19th-century texts, and running local inference with your extracted RepE control vectors (`llama.cpp`) run super fast natively on Apple Silicon—saving 100% of your cloud GPU credits for forward-pass vector extraction and classifier training.
```