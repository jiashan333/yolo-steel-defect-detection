#!/usr/bin/env python
# coding: utf-8
"""从 autodl 下载训练结果到本地"""
import paramiko, os

HOST = "connect.westc.seetacloud.com"
PORT = 21205
USER = "root"
# 密码从环境变量读取（PowerShell: $env:AUTODL_PWD="xxx" / bash: export AUTODL_PWD=xxx），不写入代码
PWD = os.environ["AUTODL_PWD"]

# 远程结果目录和本地保存目录
REMOTE_DIR = "/root/autodl-tmp/yolo-cases/runs/detect/train-4"
LOCAL_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "yolo-cases", "runs", "train-4"
)
os.makedirs(LOCAL_DIR, exist_ok=True)

# 要下载的文件（不含路径）
FILES = [
    "results.csv",
    "args.yaml",
    "BoxF1_curve.png",
    "BoxPR_curve.png",
    "BoxP_curve.png",
    "BoxR_curve.png",
    "confusion_matrix.png",
    "confusion_matrix_normalized.png",
    "labels.jpg",
    "train_batch0.jpg",
    "val_batch0_labels.jpg",
    "val_batch0_pred.jpg",
    "weights/best.pt",
    "weights/last.pt",
]

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=PORT, username=USER, password=PWD)
sftp = client.open_sftp()

for f in FILES:
    remote = REMOTE_DIR + "/" + f
    local = os.path.join(LOCAL_DIR, f.replace("/", os.sep))
    os.makedirs(os.path.dirname(local), exist_ok=True)
    try:
        sftp.get(remote, local)
        size = os.path.getsize(local)
        print(f"OK  {f}  ({size:,} bytes)")
    except Exception as e:
        print(f"SKIP {f}  ({e})")

sftp.close()
client.close()
print("\n下载完成，保存在:", LOCAL_DIR)
