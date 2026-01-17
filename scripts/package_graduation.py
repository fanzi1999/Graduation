#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Graduation项目打包脚本
将所有graduation项目相关文件打包到graduation文件夹
"""

import os
import shutil
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
TARGET_DIR = os.path.join(PROJECT_ROOT, "graduation")

# 需要打包的核心目录（完整目录结构）
CORE_DIRS = [
    "backend",          # 后端SpringBoot代码
    "bin",              # 工具脚本
    "codemanager",      # 数据生成和ETL脚本
    "my-big-screen",    # 前端Vue代码
    "sql",              # SQL脚本
    "workflow",         # 工作流脚本
]

# 需要打包的核心Python脚本
CORE_SCRIPTS = [
    "start_complete_system.py",      # 一键启动系统
    "run_full_pipeline.py",          # 完整数据管道
    "scheduler.py",                  # 调度器
    "scheduler_visualizer.py",       # 调度器可视化
    "generate_frontend_data.py",     # 快速生成前端数据
    "generate_30days_data.py",       # 生成30天数据
    "install_npm_deps_via_ssh.py",   # npm依赖安装
    "sync_frontend_to_vm.py",        # 同步前端到VM
    "update_styles.py",              # 样式更新
    "verify_data_sync.py",           # 验证数据同步
    "verify_frontend.py",            # 验证前端
    "cleanup_files.py",              # 清理文件脚本
]

# 需要打包的配置文件
CONFIG_FILES = [
    "scheduler_config.json",         # 调度器配置
    "graduation_thesis_rule.cursorrules",        # AI规则文件
    "graduation_thesis_rule_en.cursorrules",     # AI规则文件（英文）
]

# 需要打包的文档文件
DOC_FILES = [
    "系统使用手册.md",
    "毕业设计系统文档.md",
    "答辩PPT大纲.md",
    "项目总结与优化报告.md",
    "毕业设计：轻量化数仓与AI报告.pdf",
]

# 需要排除的文件/目录
EXCLUDE_PATTERNS = [
    "__pycache__",
    ".git",
    ".vscode",
    "node_modules",
    ".idea",
    "*.pyc",
    "*.pyo",
    ".DS_Store",
]

def should_exclude(path):
    """检查路径是否应该被排除"""
    for pattern in EXCLUDE_PATTERNS:
        if pattern in path:
            return True
    return False

def copy_directory(src, dst):
    """复制目录，排除不需要的文件"""
    if not os.path.exists(src):
        print(f"  ⚠️  警告: 源目录不存在: {src}")
        return False
    
    os.makedirs(dst, exist_ok=True)
    
    copied_count = 0
    for root, dirs, files in os.walk(src):
        # 过滤排除的目录
        dirs[:] = [d for d in dirs if not should_exclude(os.path.join(root, d))]
        
        # 计算相对路径和目标路径
        rel_path = os.path.relpath(root, src)
        dst_path = os.path.join(dst, rel_path)
        os.makedirs(dst_path, exist_ok=True)
        
        # 复制文件
        for file in files:
            if should_exclude(file):
                continue
            
            src_file = os.path.join(root, file)
            dst_file = os.path.join(dst_path, file)
            
            try:
                shutil.copy2(src_file, dst_file)
                copied_count += 1
            except Exception as e:
                print(f"    ⚠️  复制文件失败: {src_file} -> {e}")
    
    print(f"    ✅ 已复制 {copied_count} 个文件")
    return True

def copy_file(src, dst_dir):
    """复制单个文件"""
    if not os.path.exists(src):
        print(f"  ⚠️  警告: 文件不存在: {src}")
        return False
    
    try:
        os.makedirs(dst_dir, exist_ok=True)
        shutil.copy2(src, dst_dir)
        print(f"    ✅ {os.path.basename(src)}")
        return True
    except Exception as e:
        print(f"    ❌ 复制失败: {src} -> {e}")
        return False

def main():
    print("="*70)
    print("  📦 Graduation项目打包工具")
    print("="*70)
    print()
    
    # 如果目标目录已存在，询问是否删除
    if os.path.exists(TARGET_DIR):
        print(f"⚠️  目标目录已存在: {TARGET_DIR}")
        response = input("是否删除并重新创建? (y/n): ").strip().lower()
        if response == 'y':
            print(f"  删除旧目录...")
            shutil.rmtree(TARGET_DIR)
        else:
            print("  取消打包")
            return
    
    # 创建目标目录
    os.makedirs(TARGET_DIR, exist_ok=True)
    print(f"📁 创建目标目录: {TARGET_DIR}\n")
    
    # 1. 复制核心目录
    print("📂 [1/4] 复制核心目录...")
    for dir_name in CORE_DIRS:
        src = os.path.join(PROJECT_ROOT, dir_name)
        dst = os.path.join(TARGET_DIR, dir_name)
        print(f"  复制目录: {dir_name}/")
        copy_directory(src, dst)
    print()
    
    # 2. 复制核心Python脚本
    print("🐍 [2/4] 复制核心Python脚本...")
    for script in CORE_SCRIPTS:
        src = os.path.join(PROJECT_ROOT, script)
        copy_file(src, TARGET_DIR)
    print()
    
    # 3. 复制配置文件
    print("⚙️  [3/4] 复制配置文件...")
    for config in CONFIG_FILES:
        src = os.path.join(PROJECT_ROOT, config)
        copy_file(src, TARGET_DIR)
    print()
    
    # 4. 复制文档文件
    print("📄 [4/4] 复制文档文件...")
    docs_dir = os.path.join(TARGET_DIR, "docs")
    os.makedirs(docs_dir, exist_ok=True)
    for doc in DOC_FILES:
        src = os.path.join(PROJECT_ROOT, doc)
        copy_file(src, docs_dir)
    print()
    
    # 生成README
    readme_content = """# Graduation 项目

## 目录结构

```
graduation/
├── backend/                    # 后端SpringBoot代码
├── bin/                        # 工具脚本
├── codemanager/mock/          # 数据生成和ETL脚本
├── my-big-screen/             # 前端Vue代码
├── sql/                       # SQL脚本
├── scheduler/workflow/                  # 工作流脚本
├── docs/                      # 项目文档
├── *.py                       # Python辅助脚本
├── *.json                     # 配置文件
└── *.cursorrules              # AI规则文件
```

## 快速开始

### 1. 环境要求
- CentOS 7 / Linux
- Hadoop 3.x
- Hive 3.x
- Spark 3.x
- Python 3.7+
- Node.js 16+

### 2. 部署到虚拟机

```bash
# 上传到 /home/atguigu/graduation
scp -r graduation/* atguigu@192.168.10.102:/home/atguigu/graduation/
```

### 3. 一键启动

```bash
# 在Windows本地执行（自动SSH到虚拟机）
python start_complete_system.py
```

### 4. 查看文档

详细使用说明请查看 `docs/系统使用手册.md`

## 核心功能

- ✅ 数据生成：模拟电商数据（用户、商品、订单、日志）
- ✅ 数据存储：HDFS存储原始数据
- ✅ 数据仓库：ODS/DWD/ADS三层架构
- ✅ 数据分析：RFM模型、K-Means聚类、转化漏斗
- ✅ AI报告：集成DeepSeek API生成智能报告
- ✅ 数据可视化：Vue.js前端大屏展示

## 技术栈

- **存储**: HDFS (Hadoop)
- **数据仓库**: Hive
- **计算引擎**: Spark
- **机器学习**: Spark MLlib (K-Means)
- **调度系统**: 自研Python DAG调度器
- **AI集成**: DeepSeek API
- **前端**: Vue 3 + ECharts + DataV
- **后端**: SpringBoot + MySQL

---
生成时间: {generate_time}
""".format(generate_time=__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    readme_path = os.path.join(TARGET_DIR, "README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)
    print(f"  ✅ 生成 README.md")
    
    # 统计信息
    print()
    print("="*70)
    print("  ✅ 打包完成!")
    print("="*70)
    print(f"📁 目标目录: {TARGET_DIR}")
    print(f"📊 目录大小: {get_dir_size(TARGET_DIR) / 1024 / 1024:.2f} MB")
    print()
    print("📋 打包内容:")
    print(f"  - 核心目录: {len(CORE_DIRS)} 个")
    print(f"  - Python脚本: {len(CORE_SCRIPTS)} 个")
    print(f"  - 配置文件: {len(CONFIG_FILES)} 个")
    print(f"  - 文档文件: {len(DOC_FILES)} 个")
    print()
    print("🚀 下一步:")
    print(f"  # 上传到虚拟机")
    print(f"  scp -r {TARGET_DIR}/* atguigu@192.168.10.102:/home/atguigu/graduation/")
    print()

def get_dir_size(path):
    """计算目录大小（字节）"""
    total = 0
    try:
        for entry in os.scandir(path):
            if entry.is_file():
                total += entry.stat().st_size
            elif entry.is_dir() and not should_exclude(entry.path):
                total += get_dir_size(entry.path)
    except Exception:
        pass
    return total

if __name__ == "__main__":
    main()
