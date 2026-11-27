# yolo-steel-defect-detection

基于 YOLOv12 的钢材表面缺陷检测项目：完成数据标注格式转换、训练脚本配置、AutoDL 云端 GPU 远程训练全流程，并自研了一套 SSH 远程训练流水线脚本（上传数据集、启动/重启训练、实时监控训练进度、回传训练结果与权重）。

## 项目内容

### 训练流程（train/）

- `convert_annotations.py`：标注格式转换，生成 YOLO 训练所需的 labels
- `3-yolo-steel.py`：钢材缺陷检测主训练脚本
  - YOLOv12 架构（从 `yolov12.yaml` 配置构建）
  - 100 epochs + patience=50 早停
  - 数据增强：Mosaic 1.0 / Mixup 0.1 / Copy-Paste 0.1 / Scale 0.5
  - 32GB 显存 AutoDL 云服务器训练
- `4-yolo-steel-predict.py`：训练完成后的推理验证
- `2-yolo-train.py`：COCO 基础训练用例（对照实验）
- `1-yolo-predict.py`：模型基础预测用例

### 远程训练流水线（remote/）

在本地与 AutoDL 云 GPU 之间自动化训练闭环（paramiko 实现）：

| 脚本 | 功能 |
|---|---|
| `ssh_upload.py` | SFTP 上传数据集与训练脚本，自动逐级创建远程目录 |
| `ssh_run_train.py` | 杀掉旧训练进程 → 上传修改后的脚本 → 重新启动训练 |
| `ssh_monitor.py` | 轮询远程训练日志，实时监控训练进度 |
| `ssh_download.py` | 训练完成后自动下载 results.csv、曲线图、best.pt 等结果到本地 |
| `ssh_probe.py` | 通用远程命令执行器，用于调试与状态探测 |

SSH 密码通过环境变量 `AUTODL_PWD` 读取，不写入代码。

### 训练结果（results/train-4/）

- `weights/best.pt`：训练产出的最优权重（5.2MB）
- `confusion_matrix.png` / `confusion_matrix_normalized.png`：混淆矩阵
- `BoxF1_curve.png` / `BoxPR_curve.png` / `BoxP_curve.png` / `BoxR_curve.png`：P/R/F1 曲线
- `results.csv`：逐 epoch 训练指标
- `train_batch0.jpg` / `val_batch0_pred.jpg`：训练 batch 与验证预测可视化

## 快速开始

```bash
pip install ultralytics paramiko pyyaml

# 1. 数据标注转换
python train/convert_annotations.py

# 2. 远程训练（先设置环境变量）
# PowerShell: $env:AUTODL_PWD="你的AutoDL密码"
python remote/ssh_upload.py <本地数据集> <远程路径>
python remote/ssh_run_train.py
python remote/ssh_monitor.py

# 3. 结果回传
python remote/ssh_download.py

# 4. 本地推理
python train/4-yolo-steel-predict.py
```

## 说明

- 训练基于 Ultralytics YOLOv12（AGPL-3.0），训练结果与权重为本项目实际产出
- 数据集（钢材表面缺陷图像）体积较大未入库，经 `convert_annotations.py` 转换后上传云端训练
- 本项目为 AI 视觉检测实战项目，由本人完成数据准备、训练配置、远程流水线开发与结果分析
