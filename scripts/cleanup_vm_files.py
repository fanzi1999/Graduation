#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清理虚拟机上的多余文件，保持与本地Graduation内容一致
根据SFTP配置，只保留必要的项目文件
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

# 虚拟机上的多余文件和目录（应该删除）
FILES_TO_DELETE = [
    "/home/atguigu/graduation/tools/bin/auto_play.sh",  # 重复的脚本
    "/home/atguigu/graduation/cleanup_project.py",  # 临时脚本
    "/home/atguigu/graduation/下一步指示.md",  # 临时文档
    "/home/atguigu/graduation/项目完成总结.md",  # 已合并的文档
    "/home/atguigu/graduation/完整使用指南.md",  # 已合并的文档
    "/home/atguigu/graduation/workflow_execution_history.json",  # 临时文件
    "/home/atguigu/graduation/scheduler.log",  # 日志文件（可以重新生成）
]

DIRS_TO_DELETE = [
    "/home/atguigu/graduation/data",  # 如果存在，数据应该在 /opt/module/applog
    "/home/atguigu/graduation/export_data",  # 如果存在，应该在 /opt/module/applog/export_data
    "/home/atguigu/graduation/logs",  # 日志目录（可以重新生成）
    "/home/atguigu/graduation/__pycache__",  # Python缓存
]

# 需要清理的异常路径格式（Windows路径格式错误）
PATHS_TO_FIX = [
    "/home/atguigu/graduation/bin\\auto_play.sh",
    "/home/atguigu/graduation/bin\\xcall",
    "/home/atguigu/graduation/bin\\xsync",
    "/home/atguigu/graduation/bin\\zk.sh",
    "/home/atguigu/graduation/workflow\\01_mock_task.sh",
    "/home/atguigu/graduation/workflow\\02_upload_task.sh",
    "/home/atguigu/graduation/workflow\\03_dwd_task.sh",
    "/home/atguigu/graduation/workflow\\04_ads_task.sh",
    "/home/atguigu/graduation/workflow\\05_export_task.sh",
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
            for line in lines[-5:]:
                if line.strip():
                    print(f"      {line}")
        
        return exit_code, out
    except Exception as e:
        print(f"      [ERROR] {str(e)}")
        return -1, ""

def main():
    print("="*70)
    print("  🧹 清理虚拟机上的多余文件")
    print("="*70)
    print()
    
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        deleted_count = 0
        failed_count = 0
        
        # 1. 删除多余文件
        print("📁 [1/3] 删除多余文件...")
        for file_path in FILES_TO_DELETE:
            print(f"  检查: {file_path}")
            exit_code, output = run_cmd(ssh, f"test -f {file_path} && rm -f {file_path} && echo '已删除' || echo '不存在'", show_output=False)
            if '已删除' in output:
                print(f"    ✅ 删除: {file_path}")
                deleted_count += 1
            elif '不存在' in output:
                print(f"    ⚠️  不存在: {file_path}")
            else:
                print(f"    ❌ 删除失败: {file_path}")
                failed_count += 1
        print()
        
        # 2. 删除多余目录
        print("📂 [2/3] 删除多余目录...")
        for dir_path in DIRS_TO_DELETE:
            print(f"  检查: {dir_path}")
            exit_code, output = run_cmd(ssh, f"test -d {dir_path} && rm -rf {dir_path} && echo '已删除' || echo '不存在'", show_output=False)
            if '已删除' in output:
                print(f"    ✅ 删除目录: {dir_path}")
                deleted_count += 1
            elif '不存在' in output:
                print(f"    ⚠️  不存在: {dir_path}")
            else:
                print(f"    ❌ 删除失败: {dir_path}")
                failed_count += 1
        print()
        
        # 3. 修复异常路径格式（Windows路径格式）
        print("🔧 [3/3] 检查异常路径格式...")
        for wrong_path in PATHS_TO_FIX:
            # 将反斜杠替换为正斜杠，检查是否存在
            fixed_path = wrong_path.replace('\\', '/')
            print(f"  检查: {wrong_path}")
            exit_code, output = run_cmd(ssh, f"test -e '{fixed_path}' && echo '存在异常路径' || echo '正常'", show_output=False)
            if '存在异常路径' in output:
                print(f"    ⚠️  发现异常路径格式: {fixed_path}")
                print(f"    💡 建议手动检查并删除")
        print()
        
        # 4. 检查目录结构
        print("📋 检查 /home/atguigu/graduation 目录结构...")
        exit_code, output = run_cmd(ssh, "ls -la /home/atguigu/graduation/ 2>/dev/null | head -30")
        
        print()
        print("="*70)
        print(f"  ✅ 清理完成!")
        print(f"     - 删除: {deleted_count} 个文件/目录")
        if failed_count > 0:
            print(f"     - 失败: {failed_count} 个")
        print()
        print("  📋 预期目录结构:")
        print("     /home/atguigu/graduation/")
        print("     ├── data_generation/")
        print("     ├── data_cleaning/")
        print("     ├── data_analysis/")
        print("     ├── frontend/")
        print("     ├── scheduler/")
        print("     ├── tools/")
        print("     ├── sql/")
        print("     └── backend/")
        print("="*70)
        
        ssh.close()
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
