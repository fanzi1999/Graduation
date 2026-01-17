#!/bin/bash

# ============================================================
# 脚本名称: backfill.sh
# 功能描述: 批量补录历史数据 (支持 -s 开始日期 -e 结束日期)
# 使用示例: ./backfill.sh -s 2025-11-10 -e 2025-11-18
# ============================================================

# 1. 定义帮助函数
usage() {
    echo "❌ 错误: 参数缺失"
    echo "用法: $0 -s <开始日期> -e <结束日期>"
    echo "示例: $0 -s 2025-11-01 -e 2025-11-05"
    exit 1
}

# 2. 解析命令行参数 (-s 和 -e)
while getopts "s:e:" opt; do
  case $opt in
    s) START_DATE="$OPTARG" ;;
    e) END_DATE="$OPTARG" ;;
    *) usage ;;
  esac
done

# 3. 校验参数是否为空
if [ -z "$START_DATE" ] || [ -z "$END_DATE" ]; then
    usage
fi

echo "=========================================================="
echo "🚀 启动区间补数任务"
echo "📅 开始日期: $START_DATE"
echo "📅 结束日期: $END_DATE"
echo "=========================================================="

# 4. 循环补数逻辑
current_date="$START_DATE"
end_ts=$(date -d "$END_DATE" +%s) # 转换为时间戳，方便比较

while [ $(date -d "$current_date" +%s) -le $end_ts ]; do
    echo "----------------------------------------------------------"
    echo "▶️ [正在执行] 日期: $current_date"
    
    # 调用总控调度脚本 (遇到错误立即停止)
    /home/atguigu/graduation/scheduler/workflow/run_daily.sh $current_date
    if [ $? -ne 0 ]; then
        echo "❌ [严重错误] $current_date 处理失败，补数任务终止！"
        exit 1
    fi
    
    # 日期 +1 天
    current_date=$(date -d "$current_date + 1 day" +%Y-%m-%d)
    
    # 稍微暂停 1 秒，防止日志刷太快看不清
    sleep 1
done

echo "=========================================================="
echo "✅ 所有日期 ($START_DATE ~ $END_DATE) 补数完成！"
echo "=========================================================="
