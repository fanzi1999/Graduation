#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
远程验证和运行完整系统
1. 检查虚拟机目录结构
2. 按照手册执行完整流程
3. 修复遇到的问题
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
REQUIRED_DIRS = [
    "data_generation",
    "data_cleaning",
    "data_analysis",
    "frontend",
    "scheduler",
    "tools",
    "sql",
    "backend",
]

def create_ssh():
    """创建SSH连接"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    for attempt in range(3):
        try:
            ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                        username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=15)
            return ssh
        except Exception as e:
            if attempt < 2:
                print(f"    连接尝试 {attempt+1}/3 失败，重试...")
                time.sleep(2)
            else:
                raise Exception(f"SSH连接失败: {e}")

def run_cmd(ssh, cmd, show_output=True, timeout=60):
    """执行远程命令"""
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            lines = out.strip().split('\n')
            for line in lines:
                if line.strip():
                    print(f"      {line}")
        
        if err and show_output:
            print(f"      [STDERR] {err}")
        
        return exit_code, out, err
    except Exception as e:
        if show_output:
            print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def check_directory_structure(ssh):
    """检查目录结构"""
    print("\n" + "="*70)
    print("  📋 [步骤1] 检查虚拟机目录结构")
    print("="*70)
    
    # 1. 检查 /home/atguigu/ 目录
    print("\n📁 检查 /home/atguigu/ 目录...")
    exit_code, output, _ = run_cmd(ssh, "ls -la /home/atguigu/ | grep -E '^d' | awk '{print $NF}'", show_output=False)
    home_items = [item.strip() for item in output.strip().split('\n') if item.strip() and item.strip() not in ['.', '..']]
    
    print(f"  发现 {len(home_items)} 个目录/文件:")
    for item in home_items[:15]:
        print(f"    - {item}")
    
    # 2. 检查 /home/atguigu/graduation/ 目录
    print(f"\n📁 检查 {REMOTE_PROJECT_ROOT}/ 目录...")
    exit_code, output, _ = run_cmd(ssh, f"ls -la {REMOTE_PROJECT_ROOT}/ 2>/dev/null | grep -E '^d' | awk '{{print $NF}}' || echo 'DIR_NOT_EXISTS'", show_output=False)
    
    if 'DIR_NOT_EXISTS' in output:
        print(f"  ❌ 目录不存在: {REMOTE_PROJECT_ROOT}")
        print(f"  💡 需要创建目录并同步代码")
        return False, []
    else:
        graduation_dirs = [d.strip() for d in output.strip().split('\n') if d.strip() and d.strip() not in ['.', '..']]
        print(f"  当前存在的目录 ({len(graduation_dirs)} 个):")
        for dir_name in sorted(graduation_dirs):
            status = "✅" if dir_name in REQUIRED_DIRS else "⚠️"
            print(f"    {status} {dir_name}/")
        
        # 检查缺失的目录
        missing_dirs = set(REQUIRED_DIRS) - set(graduation_dirs)
        if missing_dirs:
            print(f"\n  ⚠️  缺失的目录: {', '.join(sorted(missing_dirs))}")
            return False, list(missing_dirs)
        else:
            print(f"\n  ✅ 所有必需的目录都存在")
            return True, []

def check_key_files(ssh):
    """检查关键文件是否存在"""
    print("\n📄 检查关键文件...")
    
    key_files = [
        "data_generation/generate_frontend_data.py",
        "data_generation/mock_full_data.py",
        "tools/start_complete_system.py",
        "frontend/my-big-screen/package.json",
        "scheduler/scheduler.py",
    ]
    
    missing_files = []
    for file_path in key_files:
        full_path = f"{REMOTE_PROJECT_ROOT}/{file_path}"
        exit_code, output, _ = run_cmd(ssh, f"test -f {full_path} && echo 'EXISTS' || echo 'NOT_EXISTS'", show_output=False)
        if 'EXISTS' in output:
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} - 缺失")
            missing_files.append(file_path)
    
    return len(missing_files) == 0, missing_files

def main():
    print("="*70)
    print("  🔍 远程验证和运行完整系统")
    print("="*70)
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 步骤1: 检查目录结构
        dirs_ok, missing_dirs = check_directory_structure(ssh)
        
        # 步骤2: 检查关键文件
        files_ok, missing_files = check_key_files(ssh)
        
        if not dirs_ok or not files_ok:
            print("\n" + "="*70)
            print("  ⚠️  代码不完整，需要同步")
            print("="*70)
            print("\n缺失的目录:", missing_dirs if missing_dirs else "无")
            print("缺失的文件:", missing_files if missing_files else "无")
            print("\n💡 请使用SFTP同步代码到虚拟机")
            return
        
        print("\n✅ 目录结构和关键文件检查通过")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
