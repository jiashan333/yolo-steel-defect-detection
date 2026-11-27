#!/usr/bin/env python
# coding: utf-8
"""杀掉旧训练进程、上传修改后的脚本、重新启动训练"""
import paramiko, time, os

HOST = "connect.westc.seetacloud.com"
PORT = 21205
USER = "root"
# 密码从环境变量读取（PowerShell: $env:AUTODL_PWD="xxx" / bash: export AUTODL_PWD=xxx），不写入代码
PWD = os.environ["AUTODL_PWD"]
PY = "/root/miniconda3/bin/python"
LOCAL_SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "yolo-cases", "2-yolo-train.py"
)
REMOTE_SCRIPT = "/root/autodl-tmp/yolo-cases/2-yolo-train.py"

def connect():
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, port=PORT, username=USER, password=PWD)
    return c

def run(cmd, timeout=30):
    c = connect()
    print(">>>", cmd)
    stdin, stdout, stderr = c.exec_command(cmd, timeout=timeout)
    try:
        out = stdout.read().decode()
        err = stderr.read().decode()
    except Exception:
        out, err = "(通道超时)", ""
    if out:
        print(out)
    if err:
        print("STDERR:", err)
    c.close()
    return out, err

# 1. 杀掉所有旧训练进程
print("[1] 杀掉旧训练进程")
run("pkill -9 -f 2-yolo-train.py 2>/dev/null; sleep 2; echo killed")
run("ps aux | grep 2-yolo-train | grep -v grep; echo '---'; nvidia-smi --query-gpu=memory.used --format=csv,noheader")

# 2. 上传修改后的脚本
print("[2] 上传修改后的脚本")
c = connect()
sftp = c.open_sftp()
sftp.put(LOCAL_SCRIPT, REMOTE_SCRIPT)
print("uploaded", LOCAL_SCRIPT, "->", REMOTE_SCRIPT)
sftp.close()
c.close()

# 3. 写启动脚本并执行
print("[3] 启动训练")
c = connect()
sftp = c.open_sftp()
with sftp.open("/root/launch_train.sh", "w") as f:
    f.write("#!/bin/bash\n")
    f.write("cd /root/autodl-tmp/yolo-cases\n")
    f.write("nohup " + PY + " 2-yolo-train.py > /root/train.log 2>&1 < /dev/null &\n")
    f.write("echo $! > /root/train.pid\n")
    f.write("echo STARTED\n")
sftp.chmod("/root/launch_train.sh", 0o755)
sftp.close()
c.close()

run("bash /root/launch_train.sh", timeout=15)

# 4. 等待 60 秒后检查（给足时间跳过缓存扫描，因为缓存已存在）
print("=" * 60)
print("[4] 等待 60 秒后检查日志（缓存已存在，启动应更快）...")
print("=" * 60)
time.sleep(60)

print("训练日志（最后 30 行）：")
run("tail -30 /root/train.log")
print("进程状态：")
run("ps aux | grep 2-yolo-train | grep -v grep | head -3")
print("GPU 状态：")
run("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv")
