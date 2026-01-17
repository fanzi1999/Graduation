#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动MySQL和Hive服务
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
    """创建SSH连接"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=15)
    return ssh

def run_cmd(ssh, cmd, show_output=True, timeout=60):
    """执行远程命令"""
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            for line in out.strip().split('\n'):
                if line.strip():
                    print(f"      {line}")
        
        if show_output and err and 'Warning' not in err:
            print(f"      [STDERR] {err[:300]}")
        
        return exit_code, out, err
    except Exception as e:
        if show_output:
            print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def check_mysql_status(ssh):
    """检查MySQL状态"""
    print("  🔍 检查MySQL服务状态...")
    # 检查进程
    exit_code, output, _ = run_cmd(ssh, "ps aux | grep -E '[m]ysqld'", show_output=False)
    
    if 'mysqld' in output:
        # 检查端口
        exit_code2, port_output, _ = run_cmd(ssh, "netstat -tlnp 2>/dev/null | grep 3306 || ss -tlnp 2>/dev/null | grep 3306", show_output=False)
        if '3306' in port_output:
            print("    ✅ MySQL服务正在运行（端口3306已监听）")
            return True
        else:
            print("    ⚠️  MySQL进程存在但端口未监听")
            return False
    else:
        print("    ⚠️  MySQL服务未运行")
        return False

def start_mysql(ssh):
    """启动MySQL服务"""
    print("\n  🚀 启动MySQL服务...")
    
    # 先尝试使用systemctl启动mysqld（正确的服务名）
    print("    尝试使用systemctl启动mysqld...")
    exit_code, output, err = run_cmd(ssh, "sudo systemctl start mysqld 2>&1", timeout=30, show_output=True)
    
    time.sleep(3)
    if check_mysql_status(ssh):
        print("    ✅ MySQL服务启动成功")
        return True
    
    # 如果systemctl失败，尝试service命令
    print("    systemctl启动失败，尝试service命令...")
    exit_code, output, err = run_cmd(ssh, "sudo service mysqld start 2>&1", timeout=30, show_output=True)
    time.sleep(3)
    
    if check_mysql_status(ssh):
        print("    ✅ MySQL服务启动成功")
        return True
    
    # 如果还是失败，尝试直接启动mysqld_safe
    print("    service启动失败，尝试直接启动mysqld_safe...")
    exit_code, output, err = run_cmd(ssh, "sudo nohup /usr/sbin/mysqld_safe --user=mysql > /tmp/mysqld-start.log 2>&1 &", timeout=10)
    time.sleep(5)
    
    if check_mysql_status(ssh):
        print("    ✅ MySQL服务启动成功")
        return True
    else:
        print(f"    ❌ MySQL启动失败")
        # 显示错误信息
        if err:
            print(f"    错误: {err[:300]}")
        # 检查日志
        exit_code, log_output, _ = run_cmd(ssh, "tail -20 /tmp/mysqld-start.log 2>/dev/null || echo '无日志'", show_output=True)
        return False

def check_hive_metastore_status(ssh):
    """检查Hive Metastore状态"""
    print("\n  🔍 检查Hive Metastore服务状态...")
    exit_code, output, _ = run_cmd(ssh, "jps | grep -E '[M]etaStoreService'", show_output=False)
    
    if 'MetaStoreService' in output:
        print("    ✅ Hive Metastore服务正在运行")
        return True
    else:
        print("    ⚠️  Hive Metastore服务未运行")
        return False

def start_hive_metastore(ssh):
    """启动Hive Metastore服务"""
    print("\n  🚀 启动Hive Metastore服务...")
    
    # 先检查Hadoop是否运行（Hive依赖Hadoop）
    exit_code, output, _ = run_cmd(ssh, "jps | grep -E 'NameNode|DataNode'", show_output=False)
    if 'NameNode' not in output or 'DataNode' not in output:
        print("    ⚠️  Hadoop集群未运行，先启动Hadoop...")
        run_cmd(ssh, "/opt/module/hadoop/sbin/start-dfs.sh", show_output=True)
        time.sleep(3)
    
    # 检查Hive配置
    hive_home = "/opt/module/hive"
    
    # 启动Metastore（后台运行）
    cmd = f"""nohup {hive_home}/bin/hive --service metastore > /tmp/hive-metastore.log 2>&1 &"""
    exit_code, output, err = run_cmd(ssh, cmd, timeout=10)
    time.sleep(5)
    
    # 验证是否启动成功
    if check_hive_metastore_status(ssh):
        print("    ✅ Hive Metastore服务启动成功")
        return True
    else:
        # 检查日志
        exit_code, log_output, _ = run_cmd(ssh, "tail -20 /tmp/hive-metastore.log 2>/dev/null || echo 'No log file'", show_output=False)
        print(f"    ⚠️  Hive Metastore启动可能失败，检查日志...")
        if log_output:
            print(f"    日志: {log_output[:300]}")
        return False

def check_mysql_connection(ssh):
    """测试MySQL连接"""
    print("\n  🔍 测试MySQL连接...")
    # 尝试使用mysql客户端连接（使用常见的默认配置）
    # 先尝试无密码，再尝试常见密码
    exit_code, output, err = run_cmd(ssh, "mysql -uroot -e 'SELECT 1 as test;' 2>&1", timeout=10, show_output=False)
    
    if exit_code == 0 and 'test' in output:
        print("    ✅ MySQL连接测试成功（root用户无密码）")
        return True
    
    # 尝试常见密码
    for pwd in ['000000', '123456', 'root', '']:
        exit_code, output, err = run_cmd(ssh, f"mysql -uroot -p{pwd} -e 'SELECT 1 as test;' 2>&1", timeout=10, show_output=False)
        if exit_code == 0 and 'test' in output:
            print(f"    ✅ MySQL连接测试成功（root用户，密码: {pwd if pwd else '无'}）")
            return True
    
    print(f"    ⚠️  MySQL连接测试失败（可能密码不正确）")
    print(f"    可以手动测试: mysql -uroot -p")
    return False

def main():
    print("="*70)
    print("  🚀 启动MySQL和Hive服务")
    print("="*70)
    print()
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 1. 检查并启动MySQL
        print("="*70)
        print("  📊 [步骤1] MySQL服务")
        print("="*70)
        
        if not check_mysql_status(ssh):
            if not start_mysql(ssh):
                print("\n  ❌ MySQL启动失败，请手动检查:")
                print("     1. MySQL是否已安装")
                print("     2. MySQL配置文件是否正确")
                print("     3. 端口3306是否被占用")
                print("     4. 运行: sudo systemctl status mysql")
        else:
            # MySQL已运行，测试连接
            check_mysql_connection(ssh)
        
        # 2. 检查并启动Hive Metastore
        print("\n" + "="*70)
        print("  🐝 [步骤2] Hive Metastore服务")
        print("="*70)
        
        if not check_hive_metastore_status(ssh):
            start_hive_metastore(ssh)
        else:
            print("    ✅ Hive Metastore已在运行")
        
        # 3. 最终状态检查
        print("\n" + "="*70)
        print("  ✅ 最终状态检查")
        print("="*70)
        
        mysql_ok = check_mysql_status(ssh)
        hive_ok = check_hive_metastore_status(ssh)
        
        print(f"\n  MySQL服务: {'✅ 运行中' if mysql_ok else '❌ 未运行'}")
        print(f"  Hive Metastore: {'✅ 运行中' if hive_ok else '❌ 未运行'}")
        
        if mysql_ok and hive_ok:
            print("\n  ✅ 所有服务已启动！")
        else:
            print("\n  ⚠️  部分服务未启动，请检查日志:")
            if not mysql_ok:
                print("     MySQL: sudo journalctl -u mysql -n 50")
            if not hive_ok:
                print("     Hive: tail -50 /tmp/hive-metastore.log")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
