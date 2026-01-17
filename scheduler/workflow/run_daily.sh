#!/bin/bash

# 如果没传日期，默认跑昨天的（模拟真实调度）
if [ -n "$1" ]; then
    DO_DATE=$1
else
    DO_DATE=$(date -d "-1 day" +%Y-%m-%d)
fi

BASE_DIR="/home/atguigu/graduation/scheduler/workflow"

echo "=========================================================="
echo "🐬 模拟 DolphinScheduler 工作流启动 | 业务日期: $DO_DATE"
echo "=========================================================="

# 1. 模拟 DAG 依赖链： Mock -> Upload -> DWD -> ADS -> Export
# 只要任何一步失败，整个流程直接停止 (set -e 的效果)

$BASE_DIR/01_mock_task.sh $DO_DATE   || exit 1
$BASE_DIR/02_upload_task.sh $DO_DATE || exit 1
$BASE_DIR/03_dwd_task.sh $DO_DATE    || exit 1
$BASE_DIR/04_ads_task.sh $DO_DATE    || exit 1
$BASE_DIR/05_export_task.sh $DO_DATE || exit 1

echo "=========================================================="
echo "🎉 工作流执行完毕！$DO_DATE 的数据已上线。"
echo "=========================================================="
