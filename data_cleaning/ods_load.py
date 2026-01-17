import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import lit
import os

# 配置 Hadoop 用户
os.environ['HADOOP_USER_NAME'] = 'atguigu'

def main():
    if len(sys.argv) < 2:
        print("❌ 错误: 未传入日期参数。")
        sys.exit(1)
        
    do_date = sys.argv[1]
    print(f"=== 🚀 [ODS层] 加载数据: {do_date} ===")

    # 1. 初始化 Spark (关键修改：开启非严格模式)
    spark = SparkSession.builder \
        .appName(f"Gmall_ODS_{do_date}") \
        .master("local[*]") \
        .enableHiveSupport() \
        .config("spark.sql.hive.convertMetastoreOrc", "false") \
        .config("spark.hadoop.hive.exec.dynamic.partition", "true") \
        .config("spark.hadoop.hive.exec.dynamic.partition.mode", "nonstrict") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")

    # ================= 1. 重置并创建表结构 =================
    print(" -> 正在重置 Hive 表结构 (DROP & CREATE)...")
    spark.sql("CREATE DATABASE IF NOT EXISTS gmall")
    
    # --- 1.1 用户表 (全量) ---
    spark.sql("DROP TABLE IF EXISTS gmall.ods_user_info") # 关键：删除旧表
    spark.sql("""
        CREATE TABLE gmall.ods_user_info (
            id BIGINT,
            login_name STRING,
            nick_name STRING,
            name STRING,
            gender STRING,
            age INT,
            create_time STRING
        )
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
        STORED AS TEXTFILE
    """)

    # --- 1.2 商品表 (全量) ---
    spark.sql("DROP TABLE IF EXISTS gmall.ods_sku_info")
    spark.sql("""
        CREATE TABLE gmall.ods_sku_info (
            id BIGINT,
            spu_id BIGINT,
            price DECIMAL(16,2),
            sku_name STRING,
            category3_id BIGINT,
            create_time STRING
        )
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
        STORED AS TEXTFILE
    """)

    # --- 1.3 订单表 (分区) ---
    spark.sql("DROP TABLE IF EXISTS gmall.ods_order_info")
    spark.sql("""
        CREATE TABLE gmall.ods_order_info (
            id BIGINT,
            user_id BIGINT,
            total_amount DECIMAL(10,2),
            create_time STRING
        )
        PARTITIONED BY (dt STRING)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
        STORED AS TEXTFILE
    """)

    # --- 1.4 订单详情表 (分区) ---
    spark.sql("DROP TABLE IF EXISTS gmall.ods_order_detail")
    spark.sql("""
        CREATE TABLE gmall.ods_order_detail (
            id BIGINT,
            order_id BIGINT,
            sku_id BIGINT,
            sku_name STRING,
            order_price DECIMAL(10,2),
            sku_num INT
        )
        PARTITIONED BY (dt STRING)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
        STORED AS TEXTFILE
    """)

    # --- 1.5 日志表 (分区) ---
    spark.sql("DROP TABLE IF EXISTS gmall.ods_log")
    spark.sql("""
        CREATE TABLE gmall.ods_log (
            line STRING
        )
        PARTITIONED BY (dt STRING)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY '\001'
        STORED AS TEXTFILE
    """)

    # ================= 2. 加载数据 =================
    
    # === A. 用户表 ===
    print(" -> 处理用户表 (user_info)...")
    user_path = '/origin_data/gmall/db/user_info/user_info.csv'
    try:
        df_user = spark.read.csv(user_path, header=False)
        # 对应 Mock CSV 9列 -> 选7列
        df_user = df_user.selectExpr(
            "CAST(_c0 AS BIGINT)", "_c1", "_c2", "_c3", "_c6", "CAST(_c7 AS INT)", "_c8"
        )
        df_user.write.mode("overwrite").insertInto("gmall.ods_user_info")
        print("    ✅ 用户表加载成功")
    except Exception as e:
        print(f"    ❌ 用户表加载失败: {e}")

    # === B. 商品表 ===
    print(" -> 处理商品表 (sku_info)...")
    sku_path = '/origin_data/gmall/db/sku_info/sku_info.csv'
    try:
        df_sku = spark.read.csv(sku_path, header=False)
        df_sku = df_sku.selectExpr(
            "CAST(_c0 AS BIGINT)", "CAST(_c1 AS BIGINT)", "CAST(_c2 AS DECIMAL(16,2))", 
            "_c3", "CAST(_c4 AS BIGINT)", "_c5"
        )
        df_sku.write.mode("overwrite").insertInto("gmall.ods_sku_info")
        print("    ✅ 商品表加载成功")
    except Exception as e:
        print(f"    ❌ 商品表加载失败: {e}")

    # === C. 订单信息表 (分区) ===
    print(f" -> 处理订单表 (order_info, dt={do_date})...")
    order_path = f"/origin_data/gmall/db/order_info/dt={do_date}"
    try:
        df_order = spark.read.csv(order_path, header=False)
        # 选4列 + dt列
        df_order = df_order.selectExpr(
            "CAST(_c0 AS BIGINT)", 
            "CAST(_c4 AS BIGINT)", 
            "CAST(_c2 AS DECIMAL(10,2))", 
            "_c5"
        )
        df_order = df_order.withColumn("dt", lit(do_date))
        df_order.write.mode("overwrite").insertInto("gmall.ods_order_info")
        print("    ✅ 订单表加载成功")
    except Exception as e:
        print(f"    ❌ 订单表加载失败: {e}")

    # === D. 订单详情表 (分区) ===
    print(f" -> 处理订单详情 (order_detail, dt={do_date})...")
    detail_path = f"/origin_data/gmall/db/order_detail/dt={do_date}"
    try:
        df_detail = spark.read.csv(detail_path, header=False)
        # 选6列 + dt列
        df_detail = df_detail.selectExpr(
            "CAST(_c0 AS BIGINT)", "CAST(_c1 AS BIGINT)", "CAST(_c2 AS BIGINT)",
            "_c3", "CAST(_c4 AS DECIMAL(10,2))", "CAST(_c5 AS INT)"
        )
        df_detail = df_detail.withColumn("dt", lit(do_date))
        df_detail.write.mode("overwrite").insertInto("gmall.ods_order_detail")
        print("    ✅ 订单详情加载成功")
    except Exception as e:
        print(f"    ❌ 订单详情加载失败: {e}")

    # === E. 日志表 (分区) ===
    print(f" -> 处理日志表 (log, dt={do_date})...")
    log_path = f"/origin_data/gmall/log/app_log/dt={do_date}"
    try:
        df_log = spark.read.text(log_path)
        df_log = df_log.withColumnRenamed("value", "line")
        df_log = df_log.withColumn("dt", lit(do_date))
        df_log.write.mode("overwrite").insertInto("gmall.ods_log")
        print("    ✅ 日志表加载成功")
    except Exception as e:
        print(f"    ❌ 日志表加载失败: {e}")

    spark.stop()

if __name__ == '__main__':
    main()