# Extension A

Loss: full backward-corrected DPO plus gamma*z^2/2. gamma=.05/.2/.8; matched ordinary RR-DPO control at gamma=.2. Each run uses 5,000 pairs, 3 epochs/3,750 steps, epsilon=1, RR seed=42, optimizer seed=20261030. All use the same RR file and shared chat encoding.

Results: results/validation (12 sets of 500 predictions), results/generation (400 validation responses), results/baseline_generation (300 matched baseline responses), results/logs, results/training_metadata. All 100 validation-generation prompt IDs are shared across seven models. These are different prompts from the prior baseline test-generation exercise.

Run CPU reanalysis with PYTHONPATH=src python3 scripts/rebuild_A_analysis.py. For new training/inference use python3 scripts/run_A.py --help. The defaults write to runs/ rather than replacing recorded results/.

The A coefficient was selected using validation. The best final validation result is 63.6% at gamma=.2; ordinary RR-DPO is 58.4%, full rDPO 58.0%, and the regularized ordinary control 55.0%. Unregularized full rDPO already achieves 64.6% at epoch one. Do not present this pilot as a confirmed gain over early stopping or as a general privacy/utility guarantee.

For example, from extension_A/ after loading the accelerator environment:

    python3 scripts/run_A.py all --model /path/to/Qwen2.5-1.5B-Instruct --names A_gamma_0.2 --device npu

To re-score an existing server adapter without retraining:

    python3 scripts/run_A.py evaluate --model /data1/qli736/AIAA5033/senior_experiments/models/base --models-dir /data1/qli736/AIAA5033/innovation_study_v1/runs/A/models --names A_gamma_0.2 --device npu

Inherited baseline utility scripts remain present to support the original regression tests. No human review was conducted for A.
