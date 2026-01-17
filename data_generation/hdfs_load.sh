#!/bin/bash

# HDFS上传脚本 - 上传单日数据到HDFS
# 使用方法: bash hdfs_load.sh YYYY-MM-DD
# 示例: bash hdfs_load.sh 2025-11-01

LOCAL_WAREHOUSE="/opt/module/applog/data_warehouse"
MOCK_CACHE="/opt/module/applog/mock_cache"
HDFS_ROOT="/origin_data/gmall"

# 获取日期参数（从命令行第一个参数获取）
DATE=$1

# 参数校验
if [ -z "$DATE" ]; then
    echo "❌ 错误: 请指定日期参数"
    echo "使用方法: $0 YYYY-MM-DD"
    echo "示例: $0 2025-11-01"
    exit 1
fi

# 验证日期格式
if ! date -d "$DATE" >/dev/null 2>&1; then
    echo "❌ 错误: 日期格式不正确，请使用 YYYY-MM-DD 格式"
    echo "示例: $0 2025-11-01"
    exit 1
fi

echo "=== 开始将数据上传至 HDFS (Hive标准版) ==="
echo "📅 上传日期: $DATE"

# 1. 准备HDFS目录结构
echo "  -> 创建HDFS目录结构..."
hadoop fs -mkdir -p $HDFS_ROOT/db/user_info
hadoop fs -mkdir -p $HDFS_ROOT/db/sku_info
hadoop fs -mkdir -p $HDFS_ROOT/log/app_log
hadoop fs -mkdir -p $HDFS_ROOT/db/order_info
hadoop fs -mkdir -p $HDFS_ROOT/db/order_detail

# 2. 上传全量表（维度表，从mock_cache读取）
echo "  -> 正在上传维度表..."
if [ -f "$MOCK_CACHE/user_info.csv" ]; then
    hadoop fs -put -f $MOCK_CACHE/user_info.csv $HDFS_ROOT/db/user_info/
    echo "    ✅ 用户信息表上传成功"
elif [ -f "$LOCAL_WAREHOUSE/user_info.csv" ]; then
    hadoop fs -put -f $LOCAL_WAREHOUSE/user_info.csv $HDFS_ROOT/db/user_info/
    echo "    ✅ 用户信息表上传成功（从data_warehouse）"
else
    echo "    ⚠️  警告: 未找到用户信息表（已检查: $MOCK_CACHE 和 $LOCAL_WAREHOUSE）"
fi

if [ -f "$MOCK_CACHE/sku_info.csv" ]; then
    hadoop fs -put -f $MOCK_CACHE/sku_info.csv $HDFS_ROOT/db/sku_info/
    echo "    ✅ 商品信息表上传成功"
elif [ -f "$LOCAL_WAREHOUSE/sku_info.csv" ]; then
    hadoop fs -put -f $LOCAL_WAREHOUSE/sku_info.csv $HDFS_ROOT/db/sku_info/
    echo "    ✅ 商品信息表上传成功（从data_warehouse）"
else
    echo "    ⚠️  警告: 未找到商品信息表（已检查: $MOCK_CACHE 和 $LOCAL_WAREHOUSE）"
fi

# 3. 上传指定日期的增量数据（关键：只上传单日数据，不循环）
echo "  -> 正在上传 $DATE 的增量数据..."

# 3.1 上传日志数据（使用 dt= 分区格式）
# mock_full_data.py 生成的日志文件在 mock_cache 目录
hdfs_log_dir="$HDFS_ROOT/log/app_log/dt=$DATE"
hadoop fs -mkdir -p "$hdfs_log_dir"
log_file="$MOCK_CACHE/app-${DATE}.log"
if [ -f "$log_file" ]; then
    hadoop fs -put -f "$log_file" "$hdfs_log_dir/"
    echo "    ✅ 日志数据上传成功 → $hdfs_log_dir"
else
    echo "    ⚠️  警告: 未找到日志文件 $log_file"
fi

# 3.2 上传订单信息（使用 dt= 分区格式）
# mock_full_data.py 生成的订单文件在 mock_cache 目录
hdfs_order_dir="$HDFS_ROOT/db/order_info/dt=$DATE"
hadoop fs -mkdir -p "$hdfs_order_dir"
order_file="$MOCK_CACHE/order_info.csv"
if [ -f "$order_file" ]; then
    hadoop fs -put -f "$order_file" "$hdfs_order_dir/"
    echo "    ✅ 订单信息上传成功 → $hdfs_order_dir"
else
    echo "    ⚠️  警告: 未找到订单信息文件 $order_file"
fi

# 3.3 上传订单详情（使用 dt= 分区格式）
# mock_full_data.py 生成的订单详情文件在 mock_cache 目录
hdfs_detail_dir="$HDFS_ROOT/db/order_detail/dt=$DATE"
hadoop fs -mkdir -p "$hdfs_detail_dir"
detail_file="$MOCK_CACHE/order_detail.csv"
if [ -f "$detail_file" ]; then
    hadoop fs -put -f "$detail_file" "$hdfs_detail_dir/"
    echo "    ✅ 订单详情上传成功 → $hdfs_detail_dir"
else
    echo "    ⚠️  警告: 未找到订单详情文件 $detail_file"
fi

echo ""
echo "=== ✅ 数据上传完毕 (日期: $DATE) ==="
echo "📁 HDFS路径:"
echo "   日志: $hdfs_log_dir"
echo "   订单信息: $hdfs_order_dir"
echo "   订单详情: $hdfs_detail_dir"