# Label-Private Preference Optimization: Correction, Stability, and Private Model Selection

**Group 23 | AIAA 5033: AI Security and Privacy (Fall 2026)**  
**The Hong Kong University of Science and Technology (Guangzhou)**  
**Assigned Topic:** `1-8: Differential Privacy` (Confidentiality)  
**Authors:** Xiaoteng CHEN, Wenjuan ZHANG, Quanjun LI

This repository contains the complete source code, deterministic splits, privatized Randomized Response (RR) releases, training/evaluation logs, decoded response audits, private model selection records, unit tests, final IEEE report, and defense slides for our study of finite-sample **Local Label Differential Privacy (Local Label-DP)** in LLM preference alignment.

---

## Key Findings Summary

Using `Qwen2.5-1.5B-Instruct` (BF16 LoRA $r=16, \alpha=32$) and 5,000 deduplicated Anthropic HH-RLHF (`helpful-base`) training pairs across $\varepsilon \in \{1, 2\}$ and 3 independent RR seeds (`42, 43, 44`), we evaluate **25 controlled main/forward runs** (`22.65 NPU-hours` on 4x Ascend 910 NPUs) plus **4 exploratory Extension A runs**:

1. **Bounded Objectives Outperform Unbiased Backward Correction (RQ1):**
   - **Ordinary RR-DPO ($\lambda=0$):** **`57.07%`** ($\varepsilon=1$) and **`61.87%`** ($\varepsilon=2$) test accuracy (vs. Clean DPO `63.70%`).
   - **Full Backward Correction (rDPO, $\lambda=1$):** drops to `55.23%` ($\varepsilon=1$) and `58.93%` ($\varepsilon=2$), losing in 5 of 6 realizations.
   - **Partial Correction ($\lambda=0.5$):** degrades worst (`53.30%` / `56.93%`), losing all 6 realizations.
   - **Bounded Forward Correction ($L_{\text{forw}}$):** **`57.03%`** ($\varepsilon=1$) and **`61.47%`** ($\varepsilon=2$), matching RR-DPO with tightly bounded test mean absolute margins (`2.12–2.20` at $\varepsilon=1$, `2.64–2.76` at $\varepsilon=2$).

2. **Mechanism & Generation Collapse (RQ2):**
   - Although backward inversion is unbiased in population expectation over fresh flips, a **one-shot static RR dataset** lacks opposing flip realizations once pairs are memorized ($z \to +\infty$). This leaves a constant negative gradient drive ($-0.582$ at $\varepsilon=1, \lambda=1$) that explodes Epoch-3 test `|Margin|` to **`88.92`** (`38x` higher than RR-DPO's `2.31`), causing severe whitespace saturation (`94.8%` mean whitespace; `99.6%` on Test Prompt #4 under $\lambda=0.5$) and lexical looping (`" as as as..."`, `0.809` 4-gram repetition under $\lambda=1$).

3. **Private Model Selection & Disagreement-Aware Tightening (RQ3):**
   - Across `1,800` validation selection trials ($K=9$ checkpoints, 20 repeats), noisy argmax at $n=500$ risks picking a strictly worse checkpoint in **`26.7%–28.3%`** of runs, while worst-case Hoeffding bounds are overly conservative ($r = 32.9\text{ pp}$ at $\varepsilon=1$).
   - Leveraging **public validation texts** to compute empirical prediction disagreement $D_k$ at **zero privacy cost** shrinks the confidence radius by $\sqrt{D_k}$. Measured across all 24 candidate-default pairs, median $D_k$ is `0.282` ($\varepsilon=1$) and `0.265` ($\varepsilon=2$), cutting required validation samples by **`3.5x–3.8x`** (up to `10.0x–15.6x` for Epoch-2 $\lambda=0$ checkpoints).

4. **Exploratory Causal Pilot — Quadratic Margin Brake (`extension_A/`):**
   - Adding a flip-invariant quadratic brake $\frac{\gamma}{2}z^2$ ($\gamma=0.2$) at $\varepsilon=1$, seed 42 drops Epoch-3 validation `|Margin|` from `96.11` to **`0.74`**, restores fluent decoding (`4-gram rep 0.792 -> 0.006`), and lifts validation accuracy from `58.0%` to **`63.6%`**, whereas applying the same penalty to ordinary RR-DPO (matched control) drops it to **`55.0%`**.
   - *Scope note:* Strictly framed as an exploratory single-seed validation pilot with no test-set reuse (unregularized Epoch-1 rDPO reached `64.6%`); multi-seed test verification remains future work.

---

## Repository Structure

```text
.
├── baseline_study/          # Core 25-run study: source package, 25 unit tests, configs, splits, RR files, runs & analysis
│   ├── src/preference_privacy/
│   ├── scripts/             # Data prep, RR generation, DPO/rDPO/Forward training, private selection, plotting
│   ├── tests/               # Unit tests for losses/gradients, chat masking, RR seed isolation, selection barriers
│   ├── runs/                # Saved evaluation predictions, 800 generation outputs, selection trials, and logs
│   └── docs/literature/     # Primary paper summaries and 210-point algebraic verification (max error <= 2.28e-13)
├── extension_A/             # Exploratory causal pilot (z^2 brake at gamma=0.05/0.2/0.8 + matched RR-DPO control)
│   ├── src/preference_privacy/
│   ├── scripts/
│   ├── tests/
│   └── results/             # Validation predictions, 700 validation-prompt responses, bootstrap CIs & summary CSVs
├── report/                  # Final submitted IEEE A4 PDF (6 pages main text + 1 page balanced references)
├── presentation/            # Final 12-slide HKUST(GZ)-styled defense deck + chart/equation generation scripts
├── rebuild_analysis.sh      # Reproduce CPU statistical tables & figures directly from saved predictions
├── MODEL_ACCESS.md          # Base model setup and NPU retraining notes
└── ARCHIVE_NOTES.md         # Original archive provenance notes
```

*(Note: Model checkpoints `.safetensors` weights and duplicated per-checkpoint `tokenizer.json` blobs are excluded to keep this repository lightweight and GitHub-compatible; all saved predictions, margins, decoded generations, and analysis CSVs needed to verify every table and figure in the paper are included.)*

---

## Quick Verification (CPU-Only, No Weights Needed)

To reproduce all statistical tables and figures from the saved predictions (`Python 3.10+`, `numpy`, `matplotlib`):

```bash
bash rebuild_analysis.sh
```

Or run the Extension A causal pilot analysis:

```bash
PYTHONPATH=extension_A/src python3 extension_A/scripts/rebuild_A_analysis.py
```

To run the automated unit tests:

```bash
PYTHONPATH=baseline_study/src pytest baseline_study/tests
PYTHONPATH=extension_A/src pytest extension_A/tests
```

---

## Experimental Configuration & Compute Budget

- **Backbone & Reference Policy:** `Qwen2.5-1.5B-Instruct` (frozen $\pi_{\text{ref}}$ via disabled LoRA adapters)
- **LoRA & Optimization:** BF16 LoRA ($r=16, \alpha=32$, dropout `0.0` on all attention/MLP projections), gradient checkpointing, 3 epochs (`3,750` steps), batch size `4` (`grad_accum=1`), peak LR `1e-4` (5% warmup, cosine decay), $\beta=0.1$, max length `1,536`, completion-only masking, FP32 eager attention evaluation (`PyTorch 2.6`, `torch-npu 2.6`, `Transformers 4.57.6`, `PEFT 0.18.1`)
- **Hardware & Cost:** `4x` Ascend 910 NPUs; `22.65 NPU-hours` across the 25 main/forward runs (`53.34–55.68 min/run`, peak allocated/reserved `21.32 / 49.65 GiB`)

---

## Member Contributions & AI Assistance Transparency

- **Xiaoteng CHEN:** Experiment planning and theoretical formulation
- **Wenjuan ZHANG:** Statistical data analysis and presentation design
- **Quanjun LI:** Pipeline implementation and NPU experiment execution

In accordance with the AIAA 5033 Three-Always AI Policy, OpenAI Codex / AI coding assistants supported script scaffolding, execution checks, and drafting support; all mathematical proofs, numerical verifications (`210` algebraic points verified to `<= 2.28e-13`), primary literature checks, and final experimental outputs were critically verified by the authors.
