# AIAA5033: baseline study and extension A

This is the experiment code/data/results package. Submit the final PDF and Overleaf source ZIP separately. This archive contains no Overleaf manuscript sources or model/optimizer weights.

- baseline_study/: complete earlier 25-run study, data splits/RR releases, predictions, logs, generation outputs, analysis, model-selection observations, and metadata. Its README describes that baseline study.
- extension_A/: four completed A/control runs, editable source and configurations, raw validation predictions, training logs/checkpoint metadata, and 700 actual validation-prompt responses (four new models and three existing baselines).
- rebuild_analysis.sh: rerun baseline and A statistical analysis without weights. Python 3.10+, NumPy and Matplotlib are needed; see baseline_study/requirements-analysis.txt.
- MODEL_ACCESS.md: inference/retraining prerequisites and server model paths.

A is an exploratory validation-selected extension: epsilon=1, RR seed=42, optimizer seed=20261030. It has no test evaluation. The earlier baseline test set was already used. Neither single-condition gains nor conditional bootstrap intervals establish cross-seed superiority or a win over early stopping. Training-label privacy is separate from the clean-validation access used in the A pilot.

Configurations and files can be edited normally. All new training/inference commands write to this extracted package's extension_A/runs/ directory.
