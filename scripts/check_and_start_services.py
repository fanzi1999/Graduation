#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查并启动MySQL和Hive服务（增强版）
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
    print("  🔍 检查MySQL和Hive安装情况")
    print("="*70)
    print()
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 1. 检查MySQL安装
        print("="*70)
        print("  📊 检查MySQL安装")
        print("="*70)
        
        # 检查MySQL进程
        print("\n  检查MySQL进程...")
        exit_code, output, _ = run_cmd(ssh, "ps aux | grep -E '[m]ysqld|[m]ysql'", show_output=True)
        
        # 检查MySQL安装位置
        print("\n  检查MySQL安装位置...")
        run_cmd(ssh, "which mysql mysqld mysql_safe 2>/dev/null || find /usr -name mysqld 2>/dev/null | head -5 || find /opt -name mysqld 2>/dev/null | head -5", show_output=True)
        
        # 检查MySQL服务名
        print("\n  检查MySQL服务名...")
        run_cmd(ssh, "systemctl list-unit-files | grep -i mysql || service --status-all 2>/dev/null | grep -i mysql", show_output=True)
        
        # 检查MySQL端口
        print("\n  检查MySQL端口3306...")
        run_cmd(ssh, "netstat -tlnp 2>/dev/null | grep 3306 || ss -tlnp 2>/dev/null | grep 3306 || lsof -i:3306 2>/dev/null", show_output=True)
        
        # 检查MySQL配置文件
        print("\n  检查MySQL配置文件...")
        run_cmd(ssh, "ls -la /etc/my.cnf /etc/mysql/my.cnf ~/.my.cnf 2>/dev/null | head -10", show_output=True)
        
        # 2. 检查Hive安装
        print("\n" + "="*70)
        print("  🐝 检查Hive安装")
        print("="*70)
        
        print("\n  检查Hive目录...")
        run_cmd(ssh, "ls -ld /opt/module/hive* 2>/dev/null || echo 'Hive目录未找到'", show_output=True)
        
        print("\n  检查Hive配置...")
        run_cmd(ssh, "ls -la /opt/module/hive/conf/hive-site.xml 2>/dev/null || echo 'hive-site.xml未找到'", show_output=True)
        
        # 3. 尝试手动启动MySQL（如果找到mysqld）
        print("\n" + "="*70)
        print("  🚀 尝试启动MySQL")
        print("="*70)
        
        # 检查是否有mysqld_safe
        exit_code, output, _ = run_cmd(ssh, "which mysqld_safe || find /usr -name mysqld_safe 2>/dev/null | head -1", show_output=False)
        if output.strip():
            mysqld_safe_path = output.strip().split('\n')[0]
            print(f"\n  找到mysqld_safe: {mysqld_safe_path}")
            print(f"  尝试启动MySQL...")
            
            # 检查MySQL数据目录
            exit_code, datadir, _ = run_cmd(ssh, "grep datadir /etc/my.cnf 2>/dev/null | awk '{print $3}' || echo '/var/lib/mysql'", show_output=False)
            datadir_path = datadir.strip() or '/var/lib/mysql'
            print(f"  MySQL数据目录: {datadir_path}")
            
            # 检查数据目录是否存在
            exit_code, output, _ = run_cmd(ssh, f"ls -ld {datadir_path} 2>/dev/null || echo '数据目录不存在'", show_output=True)
            
            # 尝试启动（需要root权限）
            print(f"\n  执行启动命令（需要sudo权限）...")
            cmd = f"sudo nohup {mysqld_safe_path} --user=mysql --datadir={datadir_path} > /tmp/mysql-start.log 2>&1 &"
            exit_code, output, err = run_cmd(ssh, cmd, timeout=10)
            time.sleep(3)
            
            # 检查是否启动成功
            exit_code, output, _ = run_cmd(ssh, "ps aux | grep -E '[m]ysqld'", show_output=True)
            if 'mysqld' in output:
                print("  ✅ MySQL可能已启动，检查端口...")
                time.sleep(2)
                exit_code, output, _ = run_cmd(ssh, "netstat -tlnp 2>/dev/null | grep 3306 || ss -tlnp 2>/dev/null | grep 3306", show_output=True)
            else:
                print("  ⚠️  MySQL启动可能失败，检查日志...")
                run_cmd(ssh, "tail -20 /tmp/mysql-start.log 2>/dev/null || echo '无日志文件'", show_output=True)
        
        print("\n" + "="*70)
        print("  💡 建议")
        print("="*70)
        print("\n  如果MySQL未启动，可以尝试以下命令:")
        print("  1. sudo systemctl start mysqld")
        print("  2. sudo service mysqld start")
        print("  3. sudo /etc/init.d/mysqld start")
        print("  4. sudo mysqld_safe --user=mysql &")
        print("\n  启动Hive Metastore（需要先启动MySQL）:")
        print("  nohup /opt/module/hive/bin/hive --service metastore > /tmp/hive-metastore.log 2>&1 &")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
