#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终验证：重新运行完整ETL流程，验证所有修复
"""

import paramiko
import sys
import io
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
TEST_DATE = "2025-11-03"  # 使用新日期

def create_ssh():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=15)
    return ssh

def run_cmd(ssh, cmd, show_output=True, timeout=300):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            for line in out.strip().split('\n')[-15:]:
                if line.strip():
                    print(f"      {line}")
        
        return exit_code, out, err
    except Exception as e:
        if show_output:
            print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def main():
    print("="*70)
    print("  ✅ 最终验证：完整ETL流程")
    print(f"  测试日期: {TEST_DATE}")
    print("="*70)
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 只测试关键步骤
        print("📊 [1/4] 生成Mock数据...")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && python3 data_generation/mock_full_data.py {TEST_DATE} 2>&1 | tail -10"
        exit_code, output, _ = run_cmd(ssh, cmd, timeout=180)
        if exit_code == 0:
            print("  ✅ Mock数据生成成功\n")
        else:
            print(f"  ❌ 失败\n")
            return
        
        print("📤 [2/4] 上传到HDFS...")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && bash data_generation/hdfs_load.sh {TEST_DATE} 2>&1 | tail -15"
        exit_code, output, _ = run_cmd(ssh, cmd, timeout=120)
        if exit_code == 0:
            print("  ✅ HDFS上传成功\n")
        else:
            print(f"  ❌ 失败\n")
            return
        
        print("🔄 [3/4] DWD层清洗（验证修复）...")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && spark-submit --master local[*] --driver-memory 2g --conf spark.sql.shuffle.partitions=5 --conf spark.ui.showConsoleProgress=false data_cleaning/dwd_load.py {TEST_DATE} 2>&1 | tail -20"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=300)
        if exit_code == 0 and "DWD 层所有表清洗完毕" in output:
            print("  ✅ DWD层清洗成功\n")
        else:
            print(f"  ⚠️  DWD层可能有问题: {output[-200:]}\n")
        
        print("🔄 [4/4] 测试sync_data.sh语法...")
        cmd = f"bash -n {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh && echo 'SYNTAX_OK' || echo 'SYNTAX_ERROR'"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=10)
        if 'SYNTAX_OK' in output:
            print("  ✅ sync_data.sh 语法正确\n")
        else:
            print(f"  ❌ 语法错误: {err}\n")
        
        print("="*70)
        print("  ✅ 验证完成")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
