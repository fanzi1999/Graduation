#!/bin/bash

# DWD层数据清洗任务
# 参数：$1 = 日期 (YYYY-MM-DD)

if [ $# -lt 1 ]; then
    echo "❌ 错误: 需要日期参数"
    echo "用法: $0 <YYYY-MM-DD>"
    exit 1
fi

DO_DATE=$1
echo "=== 🚀 [DWD层] 开始数据清洗流程: $DO_DATE ==="

# 1. 首先加载数据到ODS层
echo "  -> 步骤1: 加载数据到ODS层..."
# 1. 首先加载数据到ODS层
echo "  -> 步骤1: 加载数据到ODS层..."
cd /home/atguigu/graduation/data_cleaning || exit 1

if [ -f "ods_load.py" ]; then
    echo "    执行ODS加载: python ods_load.py $DO_DATE"
    python ods_load.py "$DO_DATE"
    ODS_RESULT=$?
    if [ $ODS_RESULT -ne 0 ]; then
        echo "❌ ODS层数据加载失败"
        exit 1
    fi
    echo "    ✅ ODS层加载成功"
else
    echo "⚠️  警告: ods_load.py 不存在，跳过ODS加载"
fi

# 2. 执行DWD清洗
echo "  -> 步骤2: 执行DWD清洗..."
if [ -f "dwd_load.py" ]; then
    echo "    执行DWD清洗: python dwd_load.py $DO_DATE"
    python dwd_load.py "$DO_DATE"
    DWD_RESULT=$?
    if [ $DWD_RESULT -ne 0 ]; then
        echo "❌ DWD层清洗失败"
        exit 1
    fi
    echo "    ✅ DWD层清洗成功"
else
    echo "❌ 错误: dwd_load.py 不存在"
    exit 1
fi

echo "=== ✅ DWD层数据清洗完成: $DO_DATE ==="
exit 0
