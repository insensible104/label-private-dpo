# 当前实现的运行验证

服务器原有torch/torch-npu/CANN通过独立.venv提供兼容的Transformers/PEFT。tests_server.log记录本目录实际自动化测试，不把原包的macOS记录当作NPU结果。

runs/smoke_npu/results.json记录真实Qwen2.5-1.5B四种损失的8步长样本训练。四组均完成，损失为有限值，峰值allocated显存约21.3GiB。这证明当前短训练路径可运行，不能替代正式25组结果或证明全部训练稳定。

runs/token_audit.json由全量6500条样本审计生成，记录chat/raw_hh编码失败与截断情况。正式训练状态、实际日志和统计分别见PROGRESS.json、runs/main19/logs、runs/main19/summary_*。不存在的结果不填入汇总。
