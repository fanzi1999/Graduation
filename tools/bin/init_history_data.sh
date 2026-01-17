#!/bin/bash

# 设置起止日期（生成过去一周的数据，保证趋势图有东西）
START_DATE="2025-11-10"
END_DATE="2025-11-18"

echo "=== 🚀 开始初始化演示数据 ($START_DATE ~ $END_DATE) ==="

current_date="$START_DATE"
while [ "$current_date" != $(date -d "$END_DATE + 1 day" +%Y-%m-%d) ]; do
    echo "------------------------------------------------"
    echo "📅 正在生成并处理: $current_date"
    
    # 1. 生成 Mock 数据 (调用你的 Python 脚本)
    python3 /home/atguigu/graduation/tools/bin/mock_data.py $current_date
    
    # 2. 数据加载到 Hive (这里需要你对应的大仓加载脚本，通常是 load_data.sh)
    # 假设你已经有了一个把 CSV 导入 Hive 的脚本，如果没有，你需要手动 hdfs put
    # 这里简单演示 hdfs 上传，你需要根据你的数仓脚本修改：
    hdfs dfs -mkdir -p /origin_data/gmall/log/topic_log/$current_date
    hdfs dfs -put -f /opt/module/applog/mock_cache/app-$current_date.log /origin_data/gmall/log/topic_log/$current_date/
    
    # 上传业务数据到 ODS 层 (此处省略具体 ODS 加载命令，请确保 Hive 里有数据)
    # /home/atguigu/graduation/tools/bin/hdfs_to_ods_log.sh $current_date
    # /home/atguigu/graduation/tools/bin/hdfs_to_ods_db.sh $current_date

    # 3. 运行 Spark 计算 (计算每一天，这样每一天都有结果)
    # 注意：为了演示快，可以只算最后一天，但为了趋势图，Hive里必须有前几天的数据
    
    current_date=$(date -d "$current_date + 1 day" +%Y-%m-%d)
done

echo "✅ 历史数据生成完毕！"
echo "👉 现在请运行: spark-submit ... ads_batch_run.py (计算最新一天)"
