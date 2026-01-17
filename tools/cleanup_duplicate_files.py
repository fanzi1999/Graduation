#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清理重复和未使用的文件
"""

import os
import sys
import shutil
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# 要删除的重复和未使用文件
FILES_TO_DELETE = [
    # 1. 重复的数据生成脚本（保留 generate_frontend_data.py，它已集成到 start_complete_system.py）
    "generate_30days_data.py",  # 功能已被 generate_frontend_data.py 替代
    
    # 2. 未使用的DWD脚本（workflow中使用的是 dwd_load.py，不是 dwd_load_enhanced.py）
    "codemanager/mock/dwd_load_enhanced.py",
    
    # 3. 旧的同步脚本（现在使用SFTP自动同步，不再需要）
    "sync_frontend_to_vm.py",
    
    # 4. 重复的npm安装脚本（保留 install_npm_deps_via_ssh.py，功能更完整）
    "install_npm_deps_on_vm.sh",
    
    # 5. 样式更新脚本（一次性脚本，不再需要）
    "update_styles.py",
    
    # 6. 旧的清理脚本（保留 cleanup_duplicate_files.py，功能更完整）
    "cleanup_files.py",
    
    # 7. 重复的auto_play脚本（scheduler/workflow/auto_play.sh 功能更完整）
    "bin/auto_play.sh",
]

# 要删除的目录（重复的打包目录）
DIRS_TO_DELETE = [
    "graduation",  # 打包生成的目录，源文件在根目录
]

# 要清理的缓存和临时文件
CACHE_PATTERNS = [
    "__pycache__",
    "*.pyc",
    "*.pyo",
    ".pytest_cache",
    ".mypy_cache",
]

def delete_file(file_path):
    """删除文件"""
    full_path = os.path.join(PROJECT_ROOT, file_path)
    if os.path.exists(full_path):
        try:
            os.remove(full_path)
            return True, None
        except Exception as e:
            return False, str(e)
    return None, "文件不存在"

def delete_directory(dir_path):
    """删除目录"""
    full_path = os.path.join(PROJECT_ROOT, dir_path)
    if os.path.exists(full_path):
        try:
            shutil.rmtree(full_path)
            return True, None
        except Exception as e:
            return False, str(e)
    return None, "目录不存在"

def clean_cache_files():
    """清理缓存文件"""
    deleted_count = 0
    for root, dirs, files in os.walk(PROJECT_ROOT):
        # 跳过 .git、node_modules 等目录
        dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '.vscode', '.idea', 'graduation']]
        
        # 删除 __pycache__ 目录
        if '__pycache__' in dirs:
            cache_dir = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(cache_dir)
                deleted_count += 1
            except:
                pass
        
        # 删除 .pyc 和 .pyo 文件
        for file in files:
            if file.endswith(('.pyc', '.pyo')):
                try:
                    os.remove(os.path.join(root, file))
                    deleted_count += 1
                except:
                    pass
    
    return deleted_count

def main():
    print("="*70)
    print("  清理重复和未使用的文件")
    print("="*70)
    print()
    
    deleted_count = 0
    skipped_count = 0
    error_count = 0
    
    # 1. 删除未使用的文件
    print("📁 [1/3] 删除未使用的文件...")
    for file_path in FILES_TO_DELETE:
        result, error = delete_file(file_path)
        if result is True:
            print(f"  ✅ 删除: {file_path}")
            deleted_count += 1
        elif result is False:
            print(f"  ❌ 删除失败: {file_path} - {error}")
            error_count += 1
        else:
            print(f"  ⚠️  跳过（不存在）: {file_path}")
            skipped_count += 1
    print()
    
    # 2. 删除重复的目录（打包目录）
    print("📂 [2/3] 删除重复的打包目录...")
    for dir_path in DIRS_TO_DELETE:
        print(f"  删除打包目录: {dir_path} (如需重新打包，运行 package_graduation.py)")
        result, error = delete_directory(dir_path)
        if result is True:
            print(f"  ✅ 删除目录: {dir_path}")
            deleted_count += 1
        elif result is False:
            print(f"  ❌ 删除失败: {dir_path} - {error}")
            error_count += 1
        else:
            print(f"  ⚠️  跳过（不存在）: {dir_path}")
            skipped_count += 1
    print()
    
    # 3. 清理缓存文件
    print("🧹 [3/3] 清理缓存文件...")
    cache_deleted = clean_cache_files()
    if cache_deleted > 0:
        print(f"  ✅ 清理了 {cache_deleted} 个缓存文件/目录")
        deleted_count += cache_deleted
    else:
        print("  ✅ 没有找到缓存文件")
    print()
    
    # 总结
    print("="*70)
    print("  ✅ 清理完成!")
    print("="*70)
    print(f"  📊 统计:")
    print(f"     - 删除: {deleted_count} 个文件/目录")
    print(f"     - 跳过: {skipped_count} 个（不存在）")
    if error_count > 0:
        print(f"     - 失败: {error_count} 个")
    print()
    print("  📋 保留的核心文件:")
    print("     - generate_frontend_data.py (数据生成)")
    print("     - start_complete_system.py (一键启动)")
    print("     - run_full_pipeline.py (完整管道)")
    print("     - scheduler.py (调度器)")
    print("     - install_npm_deps_via_ssh.py (npm安装)")
    print("     - codemanager/mock/* (ETL脚本)")
    print("     - scheduler/workflow/* (工作流脚本)")
    print()

if __name__ == "__main__":
    main()
