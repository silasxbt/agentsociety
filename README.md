# AISS Final：AISS 2026（清华）决赛材料汇总

项目：《社工探访、互助结对与志愿匹配：独居老人社会支持干预的分层智能体模拟》
作者：惠栋帅、兰振华、王才厚
代码仓库：https://github.com/silasxbt/agentsociety（`examples/v2/elder_support/`）
整理日期：2026-12-10。本文件夹是**副本**，正本仍在 `~/Desktop/agentsociety` 和两台 GCP 机器上。

## 1_背景
- `赛题与评审标准_challenge.md`：大赛官方说明，包括主办方、七大研究方向、奖项，以及 5 个评审维度（社会科学价值、问题创新性、方法严谨性、科学发现与理论贡献、影响与拓展潜力）。
- `研究随手记_notes.md`：团队最初的研究设想和问答。
- `FINAL_REVIEW_20261019.md`：初赛后评审提的六个问题，以及我们的分析和处理。
- `PLAN_FINALS_20261021.md`：决赛执行计划和各项完成状态。
- `提交材料清单_SUBMISSION.md`：提交邮箱、打包清单和诚实性自检项。
- `README.md`：实验目录说明。

## 2_时间线
- `时间线.md`：**12 月 16 日提交截止，12 月 19–20 日答辩与颁奖**，另附截止前待办。

## 3_核心交付物
- `论文_中文_最新.pdf`：中文主稿，12 月 10 日编译，含最新的架构图和第 3 页重绘的两张图。
- `论文_英文_11月14日旧版.pdf`：英文稿，**还没同步 12 月的修改**。
- `PPT_最新_12月10日.pptx`：答辩 PPT（取自桌面 ppt [Autosaved].pptx，共 10 页）。
- `论文源码/`：tex 源文件、数字宏 `numbers.tex`、参考文献，以及全部图表和对应 CSV。

## 4_实验产物
- `韩国机_silasvps-kr/elder_support_tmp.tar.gz`（112MB）：最完整的一份实验记录。包括主批次 `batch`（11 个有效 run）、Astra 模型对照、新路由 Astra 四场和组合实验的轨迹，以及各次运行目录。
- `美国机_silasvps/elder_support_tmp.tar.gz`（7MB）：美国机上的实验目录，主要是规则层零成本扫描的产物。
- `本机_tmp/`：本机仓库里的 tmp 汇总文件（如 `comparison.json`，作图用）。
- `EVIDENCE.md`、`MODEL_COMPARE.md`、`ROUTER_INCIDENT_20261021.md`：证据台账、模型对照记录和路由事故记录。
- `受限原始调查数据_勿外传/srv_agentsociety_data.tar.gz`（80MB）：CLHLS / CHARLS 原始微观数据。**受数据使用协议约束，不得上传、提交或分享**，只供本机核对用。

解压：`tar -xzf 文件名.tar.gz`
