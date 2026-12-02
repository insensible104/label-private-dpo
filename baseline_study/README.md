# AIAA5033 new experiment code, data and results

This is the independently executed senior_experiments project. The computation is complete: 25 three-epoch training runs (main19 plus six forward-correction baselines), 100 validation evaluations, 61 test evaluations, 1800 private-validation selection decisions and 800 generated responses. Figures and statistical tables are included.

Included: source and tests; ordinary editable configurations; original helpful-base data and fixed processed splits; six shared RR training datasets; training and evaluation logs; checkpoint metadata and LoRA configurations; all saved scores and generation text; model-selection inputs, decisions and analysis; actual environment versions; smoke/test observations; scientific PNG/PDF figures and literature notes.

Model/optimizer weights and installed Python environments are excluded. Tokenizer assets and non-weight checkpoint metadata are retained. The full model copies remain in /data1/qli736/AIAA5033/senior_experiments on the server. Old-project results and Overleaf manuscript sources are not part of this archive.

## Read the results

- runs/main19/summary_validation/summary.md and summary_test/summary.md
- runs/main19/forward_results.csv
- runs/main19/selection/selection_summary.csv
- runs/main19/figures/
- runs/main19/generation/
- EXPERIMENT_PLAN.md, STATUS.md, environment.json

## Rebuild statistics on CPU

Use Python 3.10+:

    python3 -m pip install -r requirements-analysis.txt
    python3 scripts/rebuild_analysis.py

This reuses recorded selection decisions. To deliberately recompute selection rules too, add --rerun-selection. Data locations are adjusted to the extracted directory. No model weights are needed for this analysis command.

## Training or model inference

Prepare the matching Ascend/CANN torch and torch-npu installation, then the overlay dependencies documented in environment.json and requirements-server-overlay.txt. The root requirements-tested.txt is the original author's CPU test reference, not the Ascend installation recipe. Put the base model at models/base or supply its location explicitly. Run bash run_experiments.sh, or the individual scripts described in docs/RUN_MAIN19.md. Rerunning targets may replace their specified output files. All code, settings and data remain editable.

The fixed test set was already used in the prior project; model-selection findings are exploratory. Main19 RR variation is conditional on one training seed; it is not three training-seed replications. Example-bootstrap intervals condition on each fitted model pair. Forward results are an extension and are kept separate from the main19 comparison.
