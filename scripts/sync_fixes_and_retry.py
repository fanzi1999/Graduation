#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
同步修复后的文件到虚拟机并重新测试
"""

import paramiko
import sys
import io
import os
import time

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SSH_CONFIG = {
    "host": "192.168.10.102",
    "port": 22,
    "username": "atguigu",
    "password": "000000"
}

REMOTE_PROJECT_ROOT = "/home/atguigu/graduation"
TEST_DATE = "2025-11-02"  # 使用新日期避免缓存问题

def create_ssh():
    """创建SSH连接"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=15)
    return ssh

def run_cmd(ssh, cmd, show_output=True, timeout=300):
    """执行远程命令"""
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            lines = out.strip().split('\n')
            for line in lines[-20:]:
                if line.strip():
                    print(f"      {line}")
        
        return exit_code, out, err
    except Exception as e:
        if show_output:
            print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def upload_file(ssh, local_path, remote_path):
    """上传文件到远程"""
    sftp = ssh.open_sftp()
    try:
        # 确保远程目录存在
        remote_dir = os.path.dirname(remote_path)
        run_cmd(ssh, f"mkdir -p {remote_dir}", show_output=False)
        
        sftp.put(local_path, remote_path)
        return True
    except Exception as e:
        print(f"      [ERROR] 上传失败: {str(e)}")
        return False
    finally:
        sftp.close()

def main():
    print("="*70)
    print("  📤 同步修复文件并重新测试")
    print("="*70)
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 需要同步的文件
        files_to_sync = [
            ("data_generation/mock_full_data.py", f"{REMOTE_PROJECT_ROOT}/data_generation/mock_full_data.py"),
            ("data_generation/hdfs_load.sh", f"{REMOTE_PROJECT_ROOT}/data_generation/hdfs_load.sh"),
            ("data_cleaning/ods_load.py", f"{REMOTE_PROJECT_ROOT}/data_cleaning/ods_load.py"),
            ("data_cleaning/dwd_load.py", f"{REMOTE_PROJECT_ROOT}/data_cleaning/dwd_load.py"),
            ("tools/bin/sync_data.sh", f"{REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh"),
        ]
        
        print("📤 同步修复后的文件...")
        for local, remote in files_to_sync:
            if os.path.exists(local):
                print(f"  - {local} → {remote}")
                if upload_file(ssh, local, remote):
                    print(f"    ✅ 上传成功")
                else:
                    print(f"    ❌ 上传失败")
            else:
                print(f"  ⚠️  本地文件不存在: {local}")
        
        # 设置执行权限
        print("\n🔧 设置执行权限...")
        run_cmd(ssh, f"chmod +x {REMOTE_PROJECT_ROOT}/data_generation/hdfs_load.sh", show_output=False)
        run_cmd(ssh, f"chmod +x {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh", show_output=False)
        
        print("\n✅ 文件同步完成")
        print("\n💡 现在可以重新运行完整ETL流程测试")
        print(f"   测试日期: {TEST_DATE}")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
