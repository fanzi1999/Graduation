#!/bin/bash

# 设定要跑数的起止日期
start_date="2025-11-01"
end_date="2025-11-30"

current_date="$start_date"

echo "=== 开始批量执行 DWD 层数仓构建任务 ==="

while [ "$current_date" != $(date -d "$end_date + 1 day" +%Y-%m-%d) ]; do
    echo "------------------------------------------------"
    echo ">>>> 正在处理日期: $current_date"
    
    # 调用 Spark 脚本，并传入日期参数
    # 注意：确保 spark-submit 在你的环境变量里，或者用绝对路径
    spark-submit data_cleaning/dwd_load.py "$current_date"
    
    # 检查上一条命令是否成功
    if [ $? -eq 0 ]; then
        echo "✅ $current_date 执行成功"
    else
        echo "❌ $current_date 执行失败！停止脚本。"
        exit 1
    fi

    # 日期 +1
    current_date=$(date -d "$current_date + 1 day" +%Y-%m-%d)
done

echo "=== 🎉 所有 DWD 层数据构建完毕！ ==="