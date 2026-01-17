import sys
from pyspark.sql import SparkSession
import os

# 配置 Hadoop 用户
os.environ['HADOOP_USER_NAME'] = 'atguigu'

def main():
    if len(sys.argv) < 2:
        print("❌ 错误: 未传入日期参数。")
        sys.exit(1)
        
    do_date = sys.argv[1]
    print(f"=== 🚀 [DWD层] 启动数据清洗任务: {do_date} ===")

    # 🔥 Spark 配置
    spark = SparkSession.builder \
        .appName(f"Gmall_DWD_{do_date}") \
        .master("local[*]") \
        .enableHiveSupport() \
        .config("spark.driver.memory", "4g") \
        .config("spark.executor.memory", "2g") \
        .config("spark.sql.shuffle.partitions", "10") \
        .config("spark.ui.showConsoleProgress", "false") \
        .config("spark.sql.sources.partitionOverwriteMode", "dynamic") \
        .config("spark.eventLog.enabled", "false") \
        .config("spark.sql.hive.convertMetastoreOrc", "false") \
        .config("spark.hadoop.hive.exec.dynamic.partition", "true") \
        .config("spark.hadoop.hive.exec.dynamic.partition.mode", "nonstrict") \
        .getOrCreate()
        
    spark.sparkContext.setLogLevel("WARN")

    # 0. 创建DWD表结构
    # ⚠️ 修正1：删除了 DROP TABLE 语句，防止误删历史数据！
    print(f" -> 检查/创建DWD表结构...")
    
    # DWD 订单明细宽表
    spark.sql("""
        CREATE TABLE IF NOT EXISTS gmall.dwd_trade_order_detail (
            id BIGINT,
            order_id BIGINT,
            user_id BIGINT,
            sku_id BIGINT,
            sku_name STRING,
            category STRING,
            order_price DECIMAL(10,2),
            sku_num INT,
            total_amount DECIMAL(10,2),
            create_time STRING
        )
        PARTITIONED BY (dt STRING)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
        STORED AS TEXTFILE
    """)
    
    # DWD 流量日志表
    spark.sql("""
        CREATE TABLE IF NOT EXISTS gmall.dwd_traffic_page_log (
            uid STRING,
            page_id STRING,
            item STRING,
            during_time BIGINT,
            ts BIGINT
        )
        PARTITIONED BY (dt STRING)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
        STORED AS TEXTFILE
    """)

    # 1. 流量日志清洗 (JSON解析)
    print(f" -> [1/2] 清洗 dwd_traffic_page_log ...")
    sql_log = f"""
        INSERT OVERWRITE TABLE gmall.dwd_traffic_page_log PARTITION(dt='{do_date}')
        SELECT
            get_json_object(line, '$.common.uid') as uid,
            get_json_object(line, '$.page.page_id') as page_id,
            get_json_object(line, '$.page.item') as item,
            CAST(get_json_object(line, '$.page.during_time') AS BIGINT) as during_time,
            CAST(get_json_object(line, '$.ts') AS BIGINT) as ts
        FROM gmall.ods_log
        WHERE dt='{do_date}'
    """
    try:
        spark.sql(sql_log)
        print("    ✅ 流量日志清洗成功")
    except Exception as e:
        print(f"❌ 流量日志清洗失败: {e}")
        sys.exit(1)

    # 2. 订单详情宽表构建 (Join ODS表)
    print(f" -> [2/2] 构建 dwd_trade_order_detail ...")
    
    # ⚠️ 修正2：补全了截断的 SQL 语句
    # ⚠️ 修正3：完善了分类映射逻辑 (101-114)
    sql_order = f"""
        INSERT OVERWRITE TABLE gmall.dwd_trade_order_detail PARTITION(dt='{do_date}')
        SELECT
            CAST(od.id AS BIGINT), 
            CAST(od.order_id AS BIGINT), 
            CAST(oi.user_id AS BIGINT), 
            CAST(od.sku_id AS BIGINT), 
            od.sku_name, 
            CASE 
                WHEN sku_info.category3_id = '101' THEN '数码3C'
                WHEN sku_info.category3_id = '102' THEN '服装'
                WHEN sku_info.category3_id = '103' THEN '家居'
                WHEN sku_info.category3_id = '104' THEN '美妆'
                WHEN sku_info.category3_id = '105' THEN '食品'
                WHEN sku_info.category3_id = '106' THEN '运动'
                WHEN sku_info.category3_id = '107' THEN '图书'
                WHEN sku_info.category3_id = '108' THEN '母婴'
                WHEN sku_info.category3_id = '109' THEN '家电'
                WHEN sku_info.category3_id = '110' THEN '汽车用品'
                WHEN sku_info.category3_id = '111' THEN '玩具'
                WHEN sku_info.category3_id = '112' THEN '宠物用品'
                WHEN sku_info.category3_id = '113' THEN '办公用品'
                WHEN sku_info.category3_id = '114' THEN '户外用品'
                ELSE '其他'
            END as category,
            od.order_price, 
            od.sku_num, 
            oi.total_amount, 
            oi.create_time
        FROM gmall.ods_order_detail od
        JOIN gmall.ods_order_info oi
        ON od.order_id = oi.id AND od.dt = oi.dt
        LEFT JOIN gmall.ods_sku_info sku_info
        ON CAST(od.sku_id AS STRING) = CAST(sku_info.id AS STRING)
        WHERE od.dt='{do_date}'
        AND to_date(oi.create_time) IS NOT NULL 
    """
    

    try:
        spark.sql(sql_order)
        print("    ✅ 订单宽表构建成功")
    except Exception as e:
        print(f"❌ 订单宽表构建失败: {e}")
        sys.exit(1)

    print(f"✅ {do_date} DWD 层所有表清洗完毕！")
    spark.stop()

if __name__ == '__main__':
    main()