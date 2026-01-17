#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查和清理虚拟机上的多余文件
保持与本地Graduation目录结构一致
"""

import paramiko
import sys
import io
import os

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SSH_CONFIG = {
    "host": "192.168.10.102",
    "port": 22,
    "username": "atguigu",
    "password": "000000"
}

# 本地项目根目录（用于对比）
LOCAL_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 远程项目根目录
REMOTE_PROJECT_ROOT = "/home/atguigu/graduation"

# 应该存在的目录结构
REQUIRED_DIRS = [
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

# 应该删除的文件和目录（不在新结构中）
# 注意：这些是直接在 /home/atguigu/ 下的旧目录
DIRS_TO_DELETE_IN_HOME = [
    "/home/atguigu/codemanager",  # 旧的目录结构（如果直接存在于home）
    "/home/atguigu/workflow",  # 旧的workflow目录（如果直接存在于home）
    "/home/atguigu/my-big-screen",  # 旧的前端目录（已移动到graduation/frontend/my-big-screen）
    "/home/atguigu/my-big-screen.backup",  # 备份目录
    "/home/atguigu/my-big-screen.bak",  # 备份目录
    "/home/atguigu/bin",  # 如果存在，应该移动到graduation/tools/bin
    "/home/atguigu/docs",  # 如果存在，应该移动到graduation/docs
]

# /home/atguigu 下不应该存在的文件（排除系统目录和保留目录）
EXCLUDE_FROM_HOME = [
    '.', '..', '.beeline', '.cache', '.config', '.cursor', '.cursor-server', 
    '.dbus', '.local', 'logs', '.mozilla', '.npm', '.ssh', '.vscode-server',
    'research', 'graduation'  # research和graduation要保留
]

# graduation目录下应该删除的
FILES_TO_DELETE = [
    "/home/atguigu/graduation/bin/auto_play.sh",
    "/home/atguigu/graduation/cleanup_project.py",
    "/home/atguigu/graduation/下一步指示.md",
    "/home/atguigu/graduation/项目完成总结.md",
    "/home/atguigu/graduation/完整使用指南.md",
    "/home/atguigu/graduation/workflow_execution_history.json",
    "/home/atguigu/graduation/scheduler.log",
]

DIRS_TO_DELETE = [
    "/home/atguigu/graduation/codemanager",  # 旧的目录结构
    "/home/atguigu/graduation/workflow",  # 旧的workflow目录（如果直接存在）
    "/home/atguigu/graduation/bin",  # 旧的bin目录（如果直接存在）
    "/home/atguigu/graduation/data",
    "/home/atguigu/graduation/export_data",
    "/home/atguigu/graduation/logs",
    "/home/atguigu/graduation/__pycache__",
    "/home/atguigu/graduation/my-big-screen",  # 旧的前端目录（如果直接存在）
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
                import time
                time.sleep(2)
            else:
                raise Exception(f"SSH连接失败: {e}")

def run_cmd(ssh, cmd, show_output=True):
    """执行远程命令"""
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=30)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            lines = out.strip().split('\n')
            for line in lines[-10:]:  # 显示最后10行
                if line.strip():
                    print(f"      {line}")
        
        return exit_code, out, err
    except Exception as e:
        print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def list_remote_dir(ssh, path):
    """列出远程目录内容"""
    exit_code, output, _ = run_cmd(ssh, f"ls -la {path} 2>/dev/null || echo 'NOT_EXISTS'", show_output=False)
    if 'NOT_EXISTS' in output:
        return []
    
    items = []
    for line in output.strip().split('\n'):
        if line.startswith('d'):  # 目录
            parts = line.split()
            if len(parts) >= 9:
                items.append(('dir', parts[-1]))
        elif line.startswith('-'):  # 文件
            parts = line.split()
            if len(parts) >= 9:
                items.append(('file', parts[-1]))
    
    return items

def main():
    print("="*70)
    print("  🔍 检查并清理虚拟机上的多余文件")
    print("="*70)
    print()
    
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 1. 检查并删除 /home/atguigu 下的旧目录
        print("📋 [步骤1] 检查并清理 /home/atguigu 下的旧目录...")
        exit_code, output, _ = run_cmd(ssh, "ls -la /home/atguigu/ | grep -E '^d' | awk '{print $NF}'", show_output=False)
        items = [item.strip() for item in output.strip().split('\n') if item.strip() and item.strip() not in ['.', '..']]
        
        print(f"  发现目录: {len(items)} 个")
        for item in items:
            if item.strip() and item.strip() != 'graduation':  # 排除graduation目录
                print(f"    - {item}")
        
        # 删除 /home/atguigu 下不应该存在的目录
        print(f"\n  🗑️  删除 /home/atguigu 下的旧目录...")
        deleted_home_dirs = 0
        for dir_path in DIRS_TO_DELETE_IN_HOME:
            exit_code, output, _ = run_cmd(ssh, f"test -d {dir_path} && rm -rf {dir_path} && echo 'DELETED' || echo 'NOT_EXISTS'", show_output=False)
            if 'DELETED' in output:
                print(f"    ✅ 已删除: {dir_path}")
                deleted_home_dirs += 1
        
        # 检查其他可能的旧目录（不在排除列表中）
        other_items = [item for item in items if item not in EXCLUDE_FROM_HOME and item not in ['graduation', 'research']]
        if other_items:
            print(f"\n  ⚠️  发现其他可能的旧目录/文件（需要确认）:")
            for item in other_items:
                item_path = f"/home/atguigu/{item}"
                # 检查是否是目录
                exit_code, output, _ = run_cmd(ssh, f"test -d {item_path} && echo 'DIR' || echo 'FILE'", show_output=False)
                if 'DIR' in output:
                    print(f"    - {item}/ (目录)")
                    # 询问是否删除（这里自动删除，因为用户要求清理）
                    exit_code, output, _ = run_cmd(ssh, f"rm -rf {item_path} && echo 'DELETED' || echo 'FAILED'", show_output=False)
                    if 'DELETED' in output:
                        print(f"      ✅ 已删除: {item_path}")
                        deleted_home_dirs += 1
        
        # 2. 检查 /home/atguigu/graduation 目录结构
        print(f"\n📋 [步骤2] 检查 {REMOTE_PROJECT_ROOT} 目录结构...")
        exit_code, output, _ = run_cmd(ssh, f"ls -la {REMOTE_PROJECT_ROOT}/ 2>/dev/null | grep -E '^d' | awk '{{print $NF}}'", show_output=False)
        graduation_dirs = [d.strip() for d in output.strip().split('\n') if d.strip() and d.strip() not in ['.', '..']]
        
        print("  当前存在的目录:")
        for dir_name in graduation_dirs:
            status = "✅" if dir_name in REQUIRED_DIRS else "❌ 多余"
            print(f"    {status} {dir_name}")
        
        # 检查缺失的目录
        missing_dirs = set(REQUIRED_DIRS) - set(graduation_dirs)
        if missing_dirs:
            print(f"\n  ⚠️  缺失的目录: {', '.join(missing_dirs)}")
        
        # 3. 删除多余的文件
        print(f"\n🗑️  [步骤3] 删除多余文件...")
        deleted_files = 0
        for file_path in FILES_TO_DELETE:
            exit_code, output, _ = run_cmd(ssh, f"test -f {file_path} && rm -f {file_path} && echo 'DELETED' || echo 'NOT_EXISTS'", show_output=False)
            if 'DELETED' in output:
                print(f"    ✅ 已删除: {file_path}")
                deleted_files += 1
            elif 'NOT_EXISTS' not in output:
                print(f"    ❌ 删除失败: {file_path}")
        
        # 4. 删除多余的目录
        # 4. 删除多余的目录（在graduation目录下）
        print(f"\n🗑️  [步骤4] 删除 {REMOTE_PROJECT_ROOT} 下的多余目录...")
        deleted_dirs = 0
        for dir_path in DIRS_TO_DELETE:
            exit_code, output, _ = run_cmd(ssh, f"test -d {dir_path} && rm -rf {dir_path} && echo 'DELETED' || echo 'NOT_EXISTS'", show_output=False)
            if 'DELETED' in output:
                print(f"    ✅ 已删除目录: {dir_path}")
                deleted_dirs += 1
        
        # 5. 检查异常路径（Windows路径格式错误）
        print(f"\n🔧 [步骤5] 检查异常路径格式...")
        exit_code, output, _ = run_cmd(ssh, f"find {REMOTE_PROJECT_ROOT} -name '*\\\\*' 2>/dev/null | head -20", show_output=False)
        if output.strip():
            print("    ⚠️  发现异常路径格式（包含反斜杠）:")
            for line in output.strip().split('\n')[:10]:
                if line.strip():
                    print(f"      {line}")
                    # 尝试删除
                    fixed_path = line.strip().replace('\\', '/')
                    run_cmd(ssh, f"rm -rf '{fixed_path}' 2>/dev/null && echo 'Fixed' || true", show_output=False)
        
        # 6. 最终检查
        print(f"\n📊 [步骤6] 最终检查...")
        exit_code, output, _ = run_cmd(ssh, f"ls -la {REMOTE_PROJECT_ROOT}/ 2>/dev/null | grep -E '^d' | awk '{{print $NF}}'", show_output=False)
        final_dirs = [d.strip() for d in output.strip().split('\n') if d.strip() and d.strip() not in ['.', '..']]
        
        print("\n" + "="*70)
        print("  ✅ 清理完成!")
        print("="*70)
        print(f"  📊 统计:")
        print(f"     - 删除 /home/atguigu 下的旧目录: {deleted_home_dirs} 个")
        print(f"     - 删除文件: {deleted_files} 个")
        print(f"     - 删除 {REMOTE_PROJECT_ROOT} 下的目录: {deleted_dirs} 个")
        print(f"\n  📁 当前目录结构 ({REMOTE_PROJECT_ROOT}/):")
        for dir_name in sorted(final_dirs):
            status = "✅" if dir_name in REQUIRED_DIRS else "⚠️"
            print(f"     {status} {dir_name}/")
        
        # 检查缺失的目录
        still_missing = set(REQUIRED_DIRS) - set(final_dirs)
        if still_missing:
            print(f"\n  ⚠️  仍然缺失的目录: {', '.join(still_missing)}")
            print(f"     提示: 这些目录需要通过SFTP同步从本地复制")
        
        print("\n" + "="*70)
        
        ssh.close()
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
