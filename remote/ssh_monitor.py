#!/usr/bin/env python
# coding: utf-8
"""监控训练进度，直到扫描完成并开始GPU训练"""
import paramiko, time, re, os

# SSH 密码从环境变量 AUTODL_PWD 读取，不写入代码
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("connect.westc.seetacloud.com", port=21205, username="root", password=os.environ["AUTODL_PWD"])

def run(cmd, timeout=30):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode()
    err = stderr.read().decode()
    return out + err

# 轮询检查，最多等 10 分钟
started = False
for i in range(20):
    time.sleep(30)
    log = run("tail -5 /root/train.log 2>/dev/null")
    proc = run("ps aux | grep 2-yolo-train | grep -v grep | head -1")
    gpu = run("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader")
    # 检查进度
    m = re.search(r'(\d+\.?\d*)%', log)
    pct = m.group(1) if m else "?"
    print(f"[{(i+1)*30}s] 扫描:{pct}% GPU显存:{gpu.strip()} 进程:{'存活' if proc.strip() else '已结束'}")

    # 检查是否开始训练（出现 epoch 或 GPU 利用率上升）
    if "epoch" in log.lower() or "Epoch" in log:
        print("训练已进入 epoch 阶段！")
        started = True
        break
    # GPU 显存明显上升说明开始训练
    try:
        mem = int(re.search(r'(\d+)', gpu).group(1))
        if mem > 1000:
            print("GPU 显存使用上升，训练已开始！")
            started = True
            break
    except:
        pass
    # 进程结束可能是出错或快速完成
    if not proc.strip():
        print("进程已结束，检查日志...")
        break

# 打印最终日志
print("=" * 60)
print("最终日志（最后 60 行）：")
print("=" * 60)
print(run("tail -60 /root/train.log"))

print("=" * 60)
print("GPU 状态：")
print("=" * 60)
print(run("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv"))

client.close()
