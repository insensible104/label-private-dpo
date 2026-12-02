# 运行主实验和扩展

先加载CANN、激活.venv，并设置 PYTHONPATH=$PWD/src。默认直接运行 bash run_experiments.sh 可执行主19组、6组forward、checkpoint诊断、探索性选择、测试和生成。

单独准备主19组：

    python scripts/run_main19.py plan --suite runs/main19 --model "$PWD/models/base" --dtype bfloat16

单独训练、验证或测试（默认只打印命令，加 --execute 执行）：

    python scripts/run_main19.py train --suite runs/main19 --device npu --execute
    python scripts/run_main19.py validation --suite runs/main19 --device npu --execute
    python scripts/run_main19.py test --suite runs/main19 --device npu --execute

--jobs 可指定互不重叠的任务。每个进程只暴露一个NPU，不使用DDP。运行会覆盖指定输出文件；若要保留多个版本，可自行使用不同suite或输出目录。

主19组的第3轮adapter是主要终点。1250/2500/3750 checkpoint用于诊断和已定义的9候选选择，不按测试表现替换主结果。对每个lambda/epsilon报告3个RR种子的均值和样本SD；配对bootstrap对固定模型对逐样本重采样，不能解释为训练或RR不确定性。

脚本private_selection.py的prepare模拟验证标签RR发布并提取canonical分数；select只读公开预测和RR发布，保存choices.json；evaluate在之后使用干净验证对照和测试结果。所有选择规则、alpha=.05、子集大小和候选顺序写在代码中，可修改后重新执行。测试集已在旧项目查看，扩展结果为探索性。


8组生成共800份回答，完整输出位于runs/main19/generation。
