#!/bin/bash
DT=$1
echo "[Task 04] 启动 Spark 计算 ADS 指标 ($DT)..."

# 步骤1: 基础指标计算
echo "  -> 步骤1: 基础指标计算..."
spark-submit \
  --master local[*] \
  --driver-memory 4g \
  --executor-memory 2g \
  --conf "spark.sql.shuffle.partitions=10" \
  --conf "spark.ui.showConsoleProgress=false" \
  /home/atguigu/graduation/data_analysis/ads_batch_run.py $DT

if [ $? -ne 0 ]; then 
    echo "❌ 基础指标计算失败"
    exit 1
fi

# 步骤2: 高级分析（RFM + 漏斗）
echo "  -> 步骤2: 高级业务分析 (RFM + 漏斗)..."
spark-submit \
  --master local[*] \
  --driver-memory 4g \
  --executor-memory 2g \
  --conf "spark.sql.shuffle.partitions=10" \
  --conf "spark.ui.showConsoleProgress=false" \
  /home/atguigu/graduation/data_analysis/ads_advanced.py $DT

if [ $? -ne 0 ]; then 
    echo "❌ 高级分析失败"
    exit 1
fi

# 步骤3: 用户聚类分析 (K-Means)
echo "  -> 步骤3: 用户聚类分析 (K-Means)..."
spark-submit \
  --master local[*] \
  --driver-memory 4g \
  --executor-memory 2g \
  --conf "spark.sql.shuffle.partitions=10" \
  --conf "spark.ui.showConsoleProgress=false" \
  /home/atguigu/graduation/data_analysis/ads_clustering.py $DT

if [ $? -ne 0 ]; then 
    echo "⚠️ 聚类分析失败（非关键任务，继续执行）"
fi

# 步骤4: AI报告生成
echo "  -> 步骤4: AI报告生成..."
python3 /home/atguigu/graduation/data_analysis/ads_ai_report.py $DT

if [ $? -ne 0 ]; then 
    echo "⚠️ AI报告生成失败（非关键任务，继续执行）"
fi

echo "✅ ADS 层所有任务完成"
