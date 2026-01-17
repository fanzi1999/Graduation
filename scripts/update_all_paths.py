#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量更新所有文件中的路径引用
将旧的路径引用更新为新的目录结构
"""

import os
import re
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 路径替换映射（旧路径 -> 新路径）
PATH_REPLACEMENTS = [
    # 数据生成脚本
    (r'codemanager/mock/mock_full_data\.py', 'data_generation/mock_full_data.py'),
    (r'/home/atguigu/graduation/data_cleaning/mock_full_data\.py', '/home/atguigu/graduation/data_generation/mock_full_data.py'),
    (r'python3 codemanager/mock/mock_full_data\.py', 'python3 data_generation/mock_full_data.py'),
    
    # 数据清洗脚本
    (r'codemanager/mock/ods_load\.py', 'data_cleaning/ods_load.py'),
    (r'codemanager/mock/dwd_load\.py', 'data_cleaning/dwd_load.py'),
    (r'/home/atguigu/graduation/data_cleaning', '/home/atguigu/graduation/data_cleaning'),
    
    # 数据分析脚本
    (r'codemanager/mock/ads_batch_run\.py', 'data_analysis/ads_batch_run.py'),
    (r'codemanager/mock/ads_clustering\.py', 'data_analysis/ads_clustering.py'),
    (r'codemanager/mock/ads_ai_report\.py', 'data_analysis/ads_ai_report.py'),
    (r'codemanager/mock/ads_advanced\.py', 'data_analysis/ads_advanced.py'),
    
    # 前端路径
    (r'/home/atguigu/graduation/frontend/my-big-screen', '/home/atguigu/graduation/frontend/my-big-screen'),
    (r'frontend/my-big-screen/public/data', 'frontend/frontend/my-big-screen/public/data'),
    
    # 工具脚本路径
    (r'/home/atguigu/graduation/tools/bin/', '/home/atguigu/graduation/tools/bin/'),
    (r'bash /home/atguigu/graduation/tools/bin/', 'bash /home/atguigu/graduation/tools/bin/'),
    (r'/home/atguigu/graduation/tools/bin/', '/home/atguigu/graduation/tools/bin/'),
    
    # workflow路径
    (r'/home/atguigu/graduation/scheduler/scheduler/workflow/', '/home/atguigu/graduation/scheduler/scheduler/workflow/'),
    (r'scheduler/workflow/', 'scheduler/scheduler/workflow/'),
    
    # HDFS上传脚本
    (r'codemanager/mock/hdfs_load\.sh', 'data_generation/hdfs_load.sh'),
]

def update_file_paths(file_path):
    """更新单个文件中的路径引用"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        updated_count = 0
        
        for old_pattern, new_path in PATH_REPLACEMENTS:
            pattern = re.compile(old_pattern)
            matches = pattern.findall(content)
            if matches:
                content = pattern.sub(new_path, content)
                updated_count += len(matches)
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return updated_count, None
        else:
            return 0, None
            
    except Exception as e:
        return 0, str(e)

def main():
    print("="*70)
    print("  🔄 批量更新所有路径引用")
    print("="*70)
    print()
    
    # 需要检查的文件类型
    file_extensions = ['.py', '.sh', '.json', '.md', '.yml']
    
    updated_files = 0
    total_replacements = 0
    
    # 遍历项目目录
    for root, dirs, files in os.walk(PROJECT_ROOT):
        # 跳过不需要的目录
        dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', '.vscode', 'research']]
        
        for file in files:
            if any(file.endswith(ext) for ext in file_extensions):
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, PROJECT_ROOT)
                
                count, error = update_file_paths(file_path)
                if error:
                    print(f"  ❌ {rel_path}: {error}")
                elif count > 0:
                    print(f"  ✅ {rel_path}: 更新了 {count} 处路径引用")
                    updated_files += 1
                    total_replacements += count
    
    print()
    print("="*70)
    print(f"  ✅ 路径更新完成!")
    print(f"     - 更新文件: {updated_files} 个")
    print(f"     - 总替换次数: {total_replacements} 次")
    print("="*70)

if __name__ == "__main__":
    main()
