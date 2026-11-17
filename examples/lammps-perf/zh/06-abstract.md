# 摘要 {-}

分子动力学作业的机时成本随体系规模上升，而同一作业在 CPU 与 GPU、不同 rank 数下的速度可以相差数倍；提交前判断该用哪种配置，通常只能靠逐个试跑。本文提出一个三项分解的作业级时间模型，把单步时间拆成力计算、打包传输与长程静电（kspace）三项。器件常数由一次 1 rank/卡 的诊断跑标定，体系常数由一次两分钟的参照跑标定，其余配置按各自标度外推。模型在一个集群、六个器件、四类体系上验证：GPU 路径的预测中位误差为 1.9%，跨器件（A10 到 A800）为 1.3%；15 个盲测作业的配置排序全部正确，top-1 后悔值为 0。CPU 路径的中位误差为 14.4%，其下限由体系相关的邻接成本与 GPU/CPU 速率比决定，无法用原子数等静态特征替代，因此"不做任何测量"不可行，而"一次诊断"足以支撑选型。在 PPPM 体系上，CPU 96 rank 快于 GPU，原因是 kspace 与 Modify 两项没有随 GPU 加速；这一判断可以直接从分项占比读出。方法的适用范围限于单机、单卡、4500–32000 原子与 1–8 rank。

**关键词：** 分子动力学；LAMMPS；性能预测；图形处理器；配置选择；粒子网格 Ewald

# Abstract {-}

The cost of molecular dynamics runs grows with system size, while the same job can differ several-fold in speed between CPU and GPU backends and across rank counts. Choosing a configuration before submission usually relies on trial runs. We present a three-term, job-level timing model that splits the per-step time into force computation, packing and transfer, and long-range electrostatics (kspace). Device constants are calibrated with a single one-rank-per-GPU diagnostic run; system constants come from one two-minute reference run; other configurations are then extrapolated by their respective scaling laws. Validated on one cluster, six devices and four system classes, the model reaches a median error of 1.9% on the GPU path and 1.3% across devices (A10 to A800). On 15 held-out jobs the predicted ranking of configurations is correct in all cases, with a top-1 regret of zero. The CPU path shows a median error of 14.4%, bounded by system-dependent neighbor-list cost and the GPU/CPU pair-rate ratio, which cannot be replaced by static features such as atom count; hence "no measurement" is not viable, whereas one diagnostic run is sufficient for configuration selection. On PPPM systems, CPU with 96 ranks outperforms the GPU because kspace and Modify do not accelerate with the GPU, a conclusion readable directly from the component shares. The scope is limited to single-node, single-GPU systems with 4500–32000 atoms and 1–8 ranks.

**Keywords:** molecular dynamics; LAMMPS; performance prediction; GPU; configuration selection; particle mesh Ewald
