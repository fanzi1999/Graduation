#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证前端服务可访问性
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

def main():
    print("="*60)
    print("  🔍 验证前端服务状态")
    print("="*60)
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=30)
    
    # 检查进程
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep vite | grep -v grep")
    output = stdout.read().decode('utf-8')
    
    if 'vite' in output:
        print("✅ 前端服务进程: 运行中")
        print(f"\n进程信息:\n{output}")
    else:
        print("❌ 前端服务进程: 未运行")
    
    # 检查端口
    stdin, stdout, stderr = ssh.exec_command("netstat -tlnp 2>/dev/null | grep 5173 || ss -tlnp 2>/dev/null | grep 5173")
    port_output = stdout.read().decode('utf-8')
    
    if '5173' in port_output:
        print("\n✅ 端口5173: 正在监听")
        print(f"\n端口信息:\n{port_output}")
    else:
        print("\n❌ 端口5173: 未监听")
    
    # 检查数据文件
    print("\n📁 数据文件检查:")
    stdin, stdout, stderr = ssh.exec_command("ls -lh /home/atguigu/graduation/frontend/my-big-screen/public/data/")
    files_output = stdout.read().decode('utf-8')
    print(files_output)
    
    # 统计文件
    required_files = ['trend.csv', 'funnel.csv', 'rfm.csv', 'top5.csv', 'clustering.csv', 'deep.csv', 'ai_report.md']
    found = sum(1 for f in required_files if f in files_output)
    
    print(f"\n✅ 数据文件完整性: {found}/{len(required_files)}")
    
    print("\n" + "="*60)
    print("  🌐 前端大屏访问地址:")
    print("  http://192.168.10.102:5173")
    print("="*60)
    
    ssh.close()

if __name__ == "__main__":
    main()

