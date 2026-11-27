import paramiko, sys, os

# 通用 SSH helper：python ssh_probe.py "<远程命令>" [timeout]
# SSH 密码从环境变量 AUTODL_PWD 读取，不写入代码
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("connect.westc.seetacloud.com", port=21205, username="root", password=os.environ["AUTODL_PWD"])

cmd = sys.argv[1] if len(sys.argv) > 1 else "echo no command"
timeout = int(sys.argv[2]) if len(sys.argv) > 2 else 120
stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
print(stdout.read().decode())
err = stderr.read().decode()
if err:
    print("STDERR:")
    print(err)
client.close()
