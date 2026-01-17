#!/bin/bash
DT=$1
echo "[Task 02] 正在上传 $DT 日志到 HDFS..."

LOCAL_LOG="/opt/module/applog/mock_cache/app-$DT.log"
HDFS_PATH="/origin_data/gmall/log/topic_log/$DT"

# HDFS 操作
hdfs dfs -mkdir -p $HDFS_PATH
hdfs dfs -put -f $LOCAL_LOG $HDFS_PATH/

if [ $? -eq 0 ]; then echo "✅ HDFS 上传成功"; else echo "❌ HDFS 上传失败"; exit 1; fi
