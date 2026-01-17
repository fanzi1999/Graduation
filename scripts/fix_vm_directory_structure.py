#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复虚拟机目录结构
将 /home/atguigu/ 下的项目目录移动到 /home/atguigu/graduation/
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

DIRS_TO_MOVE = [
    "data_generation",
    "data_cleaning",
    "data_analysis",
    "frontend",
    "scheduler",
    "tools",
    "sql",
    "backend",
    "docs",
    "config",
    "scripts",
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
        
        return exit_code, out, err
    except Exception as e:
        if show_output:
            print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def main():
    print("="*70)
    print("  🔧 修复虚拟机目录结构")
    print("="*70)
    print()
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 1. 创建 graduation 目录
        print("📁 [步骤1] 创建 /home/atguigu/graduation/ 目录...")
        exit_code, output, _ = run_cmd(ssh, "mkdir -p /home/atguigu/graduation", show_output=False)
        if exit_code == 0:
            print("  ✅ 目录创建成功或已存在")
        else:
            print(f"  ❌ 目录创建失败")
            return
        
        # 2. 移动目录到 graduation 下
        print("\n📦 [步骤2] 移动项目目录到 /home/atguigu/graduation/...")
        moved_count = 0
        
        for dir_name in DIRS_TO_MOVE:
            src_path = f"/home/atguigu/{dir_name}"
            dst_path = f"/home/atguigu/graduation/{dir_name}"
            
            # 检查源目录是否存在
            exit_code, output, _ = run_cmd(ssh, f"test -d {src_path} && echo 'EXISTS' || echo 'NOT_EXISTS'", show_output=False)
            
            if 'EXISTS' in output:
                # 如果目标已存在，先删除
                run_cmd(ssh, f"rm -rf {dst_path} 2>/dev/null || true", show_output=False)
                
                # 移动目录
                exit_code, output, _ = run_cmd(ssh, f"mv {src_path} {dst_path} && echo 'MOVED' || echo 'FAILED'", show_output=False)
                if 'MOVED' in output:
                    print(f"  ✅ {dir_name}/ → graduation/{dir_name}/")
                    moved_count += 1
                else:
                    print(f"  ❌ {dir_name}/ 移动失败")
            else:
                print(f"  ⚠️  {dir_name}/ 不存在，跳过")
        
        # 3. 检查最终结构
        print("\n📊 [步骤3] 验证最终目录结构...")
        exit_code, output, _ = run_cmd(ssh, "ls -la /home/atguigu/graduation/ | grep -E '^d' | awk '{print $NF}'", show_output=False)
        final_dirs = [d.strip() for d in output.strip().split('\n') if d.strip() and d.strip() not in ['.', '..']]
        
        print(f"  graduation/ 下的目录 ({len(final_dirs)} 个):")
        for dir_name in sorted(final_dirs):
            print(f"    ✅ {dir_name}/")
        
        print("\n" + "="*70)
        print(f"  ✅ 目录结构修复完成!")
        print(f"     - 移动了 {moved_count} 个目录")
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
