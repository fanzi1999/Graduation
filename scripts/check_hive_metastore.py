#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查并修复Hive Metastore启动问题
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
    print("  🔍 检查Hive Metastore启动问题")
    print("="*70)
    print()
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 1. 检查Hive Metastore日志
        print("="*70)
        print("  📋 [步骤1] 检查Hive Metastore日志")
        print("="*70)
        print()
        
        exit_code, output, _ = run_cmd(ssh, "tail -50 /tmp/hive-metastore.log 2>/dev/null || echo '日志文件不存在'", show_output=True)
        
        # 2. 检查是否有旧的Metastore进程
        print("\n" + "="*70)
        print("  🔍 [步骤2] 检查进程和端口")
        print("="*70)
        print()
        
        run_cmd(ssh, "jps | grep -i metastore || echo '无Metastore进程'", show_output=True)
        run_cmd(ssh, "netstat -tlnp 2>/dev/null | grep 9083 || ss -tlnp 2>/dev/null | grep 9083 || echo '端口9083未监听'", show_output=True)
        
        # 3. 检查Hive配置
        print("\n" + "="*70)
        print("  ⚙️  [步骤3] 检查Hive配置")
        print("="*70)
        print()
        
        print("  Hive配置文件:")
        run_cmd(ssh, "cat /opt/module/hive/conf/hive-site.xml | grep -A 5 -E 'javax.jdo|metastore|mysql'", show_output=True)
        
        # 4. 测试MySQL连接（Hive需要MySQL）
        print("\n" + "="*70)
        print("  🗄️  [步骤4] 测试MySQL连接")
        print("="*70)
        print()
        
        run_cmd(ssh, "mysql -uroot -e 'SHOW DATABASES;' 2>&1 | head -10", show_output=True)
        
        # 5. 尝试启动Hive Metastore（前台模式查看错误）
        print("\n" + "="*70)
        print("  🚀 [步骤5] 尝试启动Hive Metastore")
        print("="*70)
        print()
        print("  注意：如果前面有错误，我们需要修复配置")
        print("  先尝试后台启动...")
        
        # 先杀掉旧的进程
        run_cmd(ssh, "pkill -9 -f 'hive.*metastore' 2>/dev/null || true", show_output=False)
        time.sleep(2)
        
        # 启动Metastore并等待几秒
        hive_home = "/opt/module/hive"
        cmd = f"cd {hive_home} && nohup bin/hive --service metastore > /tmp/hive-metastore-new.log 2>&1 &"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=10)
        time.sleep(8)  # 给Metastore更多时间启动
        
        # 检查是否启动成功
        print("\n  检查启动结果...")
        exit_code, output, _ = run_cmd(ssh, "jps | grep -i metastore || echo 'Metastore进程未找到'", show_output=True)
        
        if 'MetaStoreService' in output:
            print("\n  ✅ Hive Metastore启动成功！")
        else:
            print("\n  ⚠️  Hive Metastore未启动，查看最新日志...")
            run_cmd(ssh, "tail -30 /tmp/hive-metastore-new.log", show_output=True)
            
            print("\n  💡 可能的原因:")
            print("    1. MySQL连接配置错误（检查hive-site.xml中的JDBC连接）")
            print("    2. Hive元数据库不存在（需要初始化Hive schema）")
            print("    3. MySQL用户权限问题")
            print("\n  建议:")
            print("    - 检查hive-site.xml中的javax.jdo.option.ConnectionURL")
            print("    - 检查javax.jdo.option.ConnectionUserName和ConnectionPassword")
            print("    - 确保Hive元数据库存在: CREATE DATABASE IF NOT EXISTS metastore_db;")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
