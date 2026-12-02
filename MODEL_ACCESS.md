# Models and runtime

Model/optimizer weights and installed Python environments are excluded, following the earlier code/data-only delivery format. The archive supports CPU reanalysis directly; re-inference requires model access and retraining requires an accelerator environment.

Existing server paths:
- Base/reference: /data1/qli736/AIAA5033/senior_experiments/models/base
- A adapters/checkpoints: /data1/qli736/AIAA5033/innovation_study_v1/runs/A/models/<run-name>/adapter or checkpoint-1250/checkpoint-2500
- Baseline adapters/checkpoints: /data1/qli736/AIAA5033/senior_experiments/runs/main19/models/<run-name>/adapter
- Python environment: /data1/qli736/AIAA5033/senior_experiments/.venv/bin/python

On another machine, supply a local Qwen2.5-1.5B-Instruct base via --model and the desired adapter directory via --models-dir. An immutable upstream revision of the original base snapshot could not be recovered, so exact reconstruction from a fresh upstream download is not established. The model's documentation is https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct . For Ascend, use the recorded CANN/torch-npu environment rather than a generic CUDA install.

Raw run metadata retains the actual paths used during execution. Portable package entrypoints resolve data and output paths relative to the extracted package and accept explicit model paths. Code, data, and configurations remain editable.
