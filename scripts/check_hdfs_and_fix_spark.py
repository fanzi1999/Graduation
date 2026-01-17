#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查HDFS目录并修复Spark事件日志配置
"""

import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SSH_CONFIG = {
    "host": "192.168.10.102",
    "port": 22,
    "username": "atguigu",
    "password": "000000"
}

def create_ssh():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=15)
    return ssh

def run_cmd(ssh, cmd, show_output=True, timeout=60):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            for line in out.strip().split('\n'):
                if line.strip():
                    print(f"      {line}")
        
        return exit_code, out, err
    except Exception as e:
        if show_output:
            print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def main():
    print("="*70)
    print("  🔍 检查HDFS目录和Spark配置")
    print("="*70)
    print()
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 1. 检查HDFS根目录
        print("="*70)
        print("  📁 [步骤1] 检查HDFS根目录")
        print("="*70)
        print()
        
        run_cmd(ssh, "hdfs dfs -ls / 2>&1 | head -20", show_output=True)
        
        # 2. 检查是否有/directory目录
        print("\n  检查/directory目录...")
        exit_code, output, _ = run_cmd(ssh, "hdfs dfs -ls /directory 2>&1", show_output=True)
        
        # 3. 检查Spark配置（如果有spark-defaults.conf）
        print("\n" + "="*70)
        print("  ⚙️  [步骤2] 检查Spark配置")
        print("="*70)
        print()
        
        print("  检查spark-defaults.conf...")
        run_cmd(ssh, "grep -i eventlog /opt/module/spark-yarn/conf/spark-defaults.conf 2>/dev/null || echo '配置文件不存在或没有eventlog配置'", show_output=True)
        
        print("\n  检查环境变量...")
        run_cmd(ssh, "env | grep -i spark | grep -i event || echo '无相关环境变量'", show_output=True)
        
        print("\n" + "="*70)
        print("  💡 解决方案")
        print("="*70)
        print()
        print("  问题：Spark尝试在 hdfs://hadoop102:8020/directory 创建事件日志")
        print("  解决：有两种方案")
        print()
        print("  方案1：禁用事件日志（推荐，适合本地模式）")
        print("    - 在Spark配置中添加: spark.eventLog.enabled=false")
        print()
        print("  方案2：创建正确的事件日志目录")
        print("    - hdfs dfs -mkdir -p /spark/eventLog")
        print("    - 在Spark配置中使用: spark.eventLog.dir=hdfs://hadoop102:8020/spark/eventLog")
        print()
        print("  我将使用方案1，在ods_load.py中禁用事件日志")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
