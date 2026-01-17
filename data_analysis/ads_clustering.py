#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户聚类分析模块 (K-Means) - 高性能优化版
"""

import sys
import os
from pyspark.sql import SparkSession
from pyspark.ml.clustering import KMeans
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.evaluation import ClusteringEvaluator
from pyspark.ml import Pipeline
from pyspark.sql.functions import datediff, col, lit, when, udf
from pyspark.sql.types import StringType
from pyspark.storagelevel import StorageLevel

# 配置 Hadoop 用户
os.environ['HADOOP_USER_NAME'] = 'atguigu'

def main():
    if len(sys.argv) < 2:
        print("❌ 错误: 未传入日期参数。用法: python ads_clustering.py <YYYY-MM-DD>")
        sys.exit(1)
        
    do_date = sys.argv[1]
    print(f"=== 🎯 [用户聚类分析] 开始计算日期: {do_date} ===")

    # 初始化 Spark (建议移除硬编码配置，改用 spark-submit 参数控制)
    spark = SparkSession.builder \
        .appName(f"Gmall_Clustering_{do_date}") \
        .enableHiveSupport() \
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")
    
    # =========================================================
    # 1. 构建用户特征向量 (SQL优化)
    # =========================================================
    print(" -> 步骤1: 构建用户特征向量...")
    
    # 优化点：在SQL层直接处理部分NULL值，减少Spark算子压力
    feature_sql = f"""
    SELECT 
        user_id,
        -- 购买行为
        COALESCE(count(distinct order_id), 0) as order_count,
        COALESCE(sum(total_amount), 0.0) as total_amount,
        COALESCE(avg(total_amount), 0.0) as avg_amount,
        -- 转换为标准时间戳字符串
        MAX(create_time) as last_order_time, 
        -- 浏览行为
        COALESCE(sum(if(page_id='good_detail', 1, 0)), 0) as browse_count,
        COALESCE(avg(if(page_id='good_detail', during_time, 0)), 0.0) as avg_browse_time,
        -- 活跃度
        COALESCE(count(distinct from_unixtime(cast(ts/1000 as bigint), 'yyyy-MM-dd')), 0) as active_days
    FROM (
        SELECT user_id, id as order_id, total_amount, create_time, null as page_id, null as during_time, null as ts 
        FROM gmall.dwd_trade_order_detail WHERE dt <= '{do_date}'
        UNION ALL
        SELECT uid as user_id, null, null, null, page_id, during_time, ts 
        FROM gmall.dwd_traffic_page_log WHERE dt <= '{do_date}'
    ) t
    GROUP BY user_id
    """
    
    df_features_raw = spark.sql(feature_sql)
    
    # 计算 Recency (R值)
    df_features = df_features_raw.withColumn(
        "recency_days",
        when(col("last_order_time").isNotNull(),
             datediff(lit(do_date), col("last_order_time")))
        .otherwise(365) # 如果从未购买，设为一年
    )
    
    # 填充其他潜在的 Null 值 (虽然 SQL 处理了，但为了安全再加一道)
    feature_cols = ["order_count", "total_amount", "avg_amount", 
                    "browse_count", "avg_browse_time", "active_days", "recency_days"]
    df_features = df_features.fillna(0, subset=feature_cols)

    # 🔥 优化点：数据量检查 (防止空跑报错)
    data_count = df_features.count()
    print(f" -> 特征提取完成，用户数: {data_count}")
    
    if data_count < 4:
        print("⚠️ 数据量过少 (小于聚类中心数 K=4)，跳过聚类分析。")
        spark.stop()
        sys.exit(0)

    # 🔥 优化点：特征数据缓存 (重要！)
    # 特征工程耗时，且后面要跑 Pipeline，必须缓存
    df_features.persist(StorageLevel.MEMORY_AND_DISK)

    # =========================================================
    # 2. 特征标准化 pipeline
    # =========================================================
    print(" -> 步骤2: 特征标准化...")
    
    assembler = VectorAssembler(inputCols=feature_cols, outputCol="features_raw")
    scaler = StandardScaler(inputCol="features_raw", outputCol="features", withStd=True, withMean=True)
    pipeline = Pipeline(stages=[assembler, scaler])
    
    model_pipeline = pipeline.fit(df_features)
    df_scaled = model_pipeline.transform(df_features)
    
    # =========================================================
    # 3. K-Means聚类
    # =========================================================
    print(" -> 步骤3: 执行K-Means聚类 (K=4)...")
    
    kmeans = KMeans(k=4, seed=123, featuresCol="features", predictionCol="cluster_id")
    clustering_model = kmeans.fit(df_scaled)
    df_clustered_raw = clustering_model.transform(df_scaled)

    # 🔥 优化点：聚类结果缓存 (非常重要！)
    # 后续有 4 次 action 操作 (groupBy统计, save Hive, save CSV, Evaluate)，不缓存会重跑 4 次 K-Means
    df_clustered_raw.persist(StorageLevel.MEMORY_AND_DISK)

    # =========================================================
    # 4. 智能标签打标 (适配 Mock 数据)
    # =========================================================
    print(" -> 步骤4: 分析聚类特征并打标签...")
    
    # 统计各簇的平均指标
    cluster_stats = df_clustered_raw.groupBy("cluster_id").agg({
        "order_count": "avg",
        "total_amount": "avg",
        "browse_count": "avg",
        "recency_days": "avg"
    }).collect()
    
    cluster_labels = {}
    print("\n--- 聚类中心特征分析 ---")
    for row in cluster_stats:
        cid = row["cluster_id"]
        # 注意：这里取出的 key 可能是 avg(total_amount) 或 avg(total_amount)
        # Spark SQL 列名可能略有不同，建议按索引取或者规范化列名
        avg_amt = row[f"avg(total_amount)"]
        avg_ord = row[f"avg(order_count)"]
        avg_rec = row[f"avg(recency_days)"]
        
        # 打印出来辅助调试阈值
        print(f"Cluster {cid}: Amt={avg_amt:.1f}, Orders={avg_ord:.1f}, Recency={avg_rec:.1f}")

        # 🔥 优化点：根据 Mock 数据的量级调整阈值
        # 如果是 Mock 数据，建议阈值调低一点，保证标签分布均匀
        if avg_amt > 1000 and avg_ord > 3:  # 原 5000/5
            label = "高价值活跃"
        elif avg_amt > 500 and avg_rec < 60: # 原 2000/30
            label = "潜力/沉睡"
        elif avg_ord > 2: # 原 3
            label = "高频浏览"
        else:
            label = "一般价值"
        cluster_labels[cid] = label

    # 注册 UDF
    label_udf = udf(lambda x: cluster_labels.get(x, "未知"), StringType())
    df_final = df_clustered_raw.withColumn("cluster_label", label_udf("cluster_id"))

    # =========================================================
    # 5. 保存结果到 Hive
    # =========================================================
    print(" -> 步骤5: 保存聚类结果到Hive...")
    
    spark.sql("""
        CREATE TABLE IF NOT EXISTS gmall.ads_user_clustering (
            user_id STRING, cluster_id INT, cluster_label STRING,
            order_count BIGINT, total_amount DECIMAL(16,2),
            browse_count BIGINT, active_days BIGINT, recency_days INT
        ) PARTITIONED BY (dt STRING)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE
    """)
    
    # 写入 (动态分区)
    df_final.select(
        "user_id", "cluster_id", "cluster_label", 
        "order_count", "total_amount", "browse_count", "active_days", "recency_days"
    ).createOrReplaceTempView("view_final_result")
    
    spark.sql(f"INSERT OVERWRITE TABLE gmall.ads_user_clustering PARTITION(dt='{do_date}') SELECT * FROM view_final_result")

    # =========================================================
    # 6. 导出统计 CSV (前端大屏用)
    # =========================================================
    print(" -> 步骤6: 导出统计 CSV...")
    export_path = f"file:///opt/module/applog/export_data/{do_date}/clustering"
    
    df_final.groupBy("cluster_label").agg({
        "user_id": "count",
        "total_amount": "avg"
    }).withColumnRenamed("count(user_id)", "user_num") \
      .withColumnRenamed("avg(total_amount)", "avg_gmv") \
      .coalesce(1).write.mode("overwrite").option("header", "true").csv(export_path)

    # =========================================================
    # 7. 模型评估
    # =========================================================
    print(" -> 步骤7: 模型评估...")
    try:
        evaluator = ClusteringEvaluator(predictionCol="cluster_id", featuresCol="features")
        score = evaluator.evaluate(df_final)
        print(f"✅ 轮廓系数: {score:.4f}")
    except Exception as e:
        print(f"⚠️ 评估失败: {e}")

    # 清理缓存
    df_features.unpersist()
    df_clustered_raw.unpersist()
    
    print(f"\n=== ✅ 计算完成 ===")
    spark.stop()

if __name__ == '__main__':
    main()