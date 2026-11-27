import paramiko, sys, os

# SFTP 上传：python ssh_upload.py <本地路径> <远程路径> [<本地> <远程> ...]
# SSH 密码从环境变量 AUTODL_PWD 读取，不写入代码
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("connect.westc.seetacloud.com", port=21205, username="root", password=os.environ["AUTODL_PWD"])
sftp = client.open_sftp()

args = sys.argv[1:]
for i in range(0, len(args), 2):
    local, remote = args[i], args[i + 1]
    # 确保远程父目录存在
    remote_parent = os.path.dirname(remote)
    try:
        sftp.stat(remote_parent)
    except FileNotFoundError:
        # 逐级创建
        parts = remote_parent.strip("/").split("/")
        cur = ""
        for p in parts:
            cur += "/" + p
            try:
                sftp.stat(cur)
            except FileNotFoundError:
                sftp.mkdir(cur)
    sftp.put(local, remote)
    print("uploaded", local, "->", remote)

sftp.close()
client.close()
