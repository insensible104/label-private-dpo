# Experiment plan

Main: 19 new chat-format runs; clean DPO plus 2 privacy budgets x 3 RR seeds x 3 correction strengths. Forward-noise-likelihood extension: 6 further runs, reported separately.

All runs: Qwen2.5-1.5B-Instruct, 5000 training pairs, training seed 20261030, 3 epochs, batch 4, 3750 steps, shared encoding, LoRA rank16/alpha32, dropout zero. Checkpoints at 1250/2500/3750. No main endpoint is replaced based on test scores.

Validation: 100 checkpoint/export evaluations of 500 pairs. Test: 25 final adapters plus 36 intermediate candidates, 1000 pairs each. Private selection: 9 candidates per budget/training-RR condition, 20 validation-RR repeats, nested n=100/250/500. Test data were previously used, so selection results are exploratory.

Generation: 8 models x100 prompts; all 800 responses saved.

Completed prerequisites: 25 automated tests; 4 real NPU long-pair smoke runs; all6500 records encoded in chat and raw_hh formats without failures or truncations. All 25 formal training runs, 100 validation evaluations, 61 test evaluations and 8 generation jobs are complete.
