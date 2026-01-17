import sys
from pyspark.sql import SparkSession
from pyspark.storagelevel import StorageLevel
import os

# 环境变量配置
os.environ['HADOOP_USER_NAME'] = 'atguigu'

def main():
    # --- 1. 参数校验 ---
    if len(sys.argv) < 2:
        print("❌ 错误: 未传入日期参数。用法: spark-submit ads_batch_run.py <YYYY-MM-DD>")
        sys.exit(1)
        
    do_date = sys.argv[1]
    export_base_path = f"file:///opt/module/applog/export_data/{do_date}"
    
    print(f"=== 🚀 [ADS层] 计算日期: {do_date} ===")

    # --- 2. 初始化 Spark (移除硬编码配置，建议通过 spark-submit 传参) ---
    # 开启 Kryo 序列化，开启自适应查询执行(AQE)
    spark = SparkSession.builder \
        .appName(f"Gmall_ADS_{do_date}") \
        .enableHiveSupport() \
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
        .config("spark.sql.adaptive.enabled", "true") \
        .config("spark.sql.sources.partitionOverwriteMode", "dynamic") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")

    # =========================================================
    # 🔥 核心优化 1: 数据预热与缓存 (避免重复扫描 HDFS)
    # =========================================================
    print(" -> [预处理] 加载并缓存基础数据...")

    # 1. 缓存今日流量日志 (复用率高：漏斗、深度、留存)
    df_log_today = spark.sql(f"SELECT uid, page_id, during_time FROM gmall.dwd_traffic_page_log WHERE dt='{do_date}'")
    # 检查数据是否存在
    if df_log_today.rdd.isEmpty():
        print(f"⚠️ {do_date} 流量数据为空，停止计算。")
        spark.stop()
        sys.exit(0)
    
    df_log_today.persist(StorageLevel.MEMORY_AND_DISK)
    df_log_today.createOrReplaceTempView("cached_log_today")

    # 2. 缓存今日订单明细 (复用率高：Top20、明细导出)
    # 仅选择需要的列，减少内存占用
    df_order_today = spark.sql(f"""
        SELECT sku_id, sku_name, category, sku_num, total_amount, user_id, create_time, order_id 
        FROM gmall.dwd_trade_order_detail WHERE dt='{do_date}'
    """)
    df_order_today.persist(StorageLevel.MEMORY_AND_DISK)
    df_order_today.createOrReplaceTempView("cached_order_today")

    # =========================================================
    # 1. 流量漏斗 (基于缓存视图)
    # =========================================================
    print(" -> 计算: 流量漏斗...")
    try:
        # 优化：直接从缓存统计，速度极快
        home_uv_row = spark.sql("SELECT count(distinct uid) FROM cached_log_today WHERE page_id='home'").collect()
        home_uv_cnt = home_uv_row[0][0] if home_uv_row else 1
    except:
        home_uv_cnt = 1
    
    if home_uv_cnt == 0: home_uv_cnt = 1 # 防止除以0

    spark.sql(f"""
        SELECT step, count(*) as uv, cast(count(*) / {home_uv_cnt} * 100 as decimal(16,2)) as rate
        FROM (
            SELECT uid,
                CASE WHEN page_id='home' THEN '1_首页'
                     WHEN page_id='good_detail' THEN '2_详情页'
                     WHEN page_id='cart' THEN '3_加购'
                     WHEN page_id='trade' THEN '4_下单'
                     WHEN page_id='payment' THEN '5_支付'
                END as step
            FROM cached_log_today 
            WHERE page_id in ('home','good_detail','cart','trade','payment')
        ) t WHERE step IS NOT NULL GROUP BY step ORDER BY step
    """).coalesce(1).write.mode("overwrite").csv(f"{export_base_path}/funnel", header=True)

    # =========================================================
    # 2. RFM 模型 (历史累积数据)
    # =========================================================
    print(" -> 计算: RFM (修正 count 逻辑)...")
    # ⚠️ 修正逻辑：明细表中 order_id 会重复，必须用 count(distinct order_id)
    # 注意：RFM 需要历史全量数据，无法利用今日缓存，必须扫全表
    spark.sql(f"""
        SELECT rfm_group, count(*) as user_count FROM (
            SELECT user_id,
                CASE WHEN sum(total_amount) > 2000 THEN '重要价值客户'
                     WHEN count(distinct order_id) > 3 THEN '重要发展客户'
                     WHEN sum(total_amount) > 500 THEN '重要保持客户'
                     ELSE '一般挽留客户'
                END as rfm_group
            FROM gmall.dwd_trade_order_detail 
            WHERE dt <= '{do_date}' 
            GROUP BY user_id
        ) t GROUP BY rfm_group
    """).coalesce(1).write.mode("overwrite").csv(f"{export_base_path}/rfm_stats", header=True)

    # =========================================================
    # 3. 7日趋势图 (最近7天数据)
    # =========================================================
    print(" -> 计算: 7日趋势...")
    # 修正逻辑：同样需要 count(distinct order_id)
    spark.sql(f"""
        SELECT dt, sum(total_amount) as gmv, count(distinct user_id) as paid_users, count(distinct order_id) as order_count
        FROM gmall.dwd_trade_order_detail
        WHERE dt >= date_sub('{do_date}', 6) AND dt <= '{do_date}'
        GROUP BY dt ORDER BY dt
    """).coalesce(1).write.mode("overwrite").csv(f"{export_base_path}/trend_stats", header=True)

    # =========================================================
    # 4. Top 20 商品 (基于缓存视图)
    # =========================================================
    print(" -> 计算: Top20 热销...")
    spark.sql(f"""
        SELECT 
            sku_id, sku_name, COALESCE(category, '未知分类') as category,
            sum(sku_num) as sales_num,
            cast(sum(total_amount) as decimal(16,2)) as sales_amount
        FROM cached_order_today
        GROUP BY sku_id, sku_name, category
        ORDER BY sales_amount DESC
        LIMIT 20
    """).coalesce(1).write.mode("overwrite").csv(f"{export_base_path}/top_products", header=True)

    # =========================================================
    # 5. 深度指标 & 留存 (混合计算)
    # =========================================================
    print(" -> 计算: 深度与留存...")
    # 5.1 深度
    spark.sql(f"""
        SELECT cast(avg(during_time)/1000 as decimal(16,2)), cast(count(*)/count(distinct uid) as decimal(16,2)), count(distinct uid)
        FROM cached_log_today
    """).coalesce(1).write.mode("overwrite").csv(f"{export_base_path}/traffic_deep", header=True)

    # 5.2 留存 (优化 Join 逻辑)
    yesterday = spark.sql(f"select date_sub('{do_date}', 1)").collect()[0][0]
    
    # 获取昨日活跃用户 (这里可以不做大缓存，因为只用一次)
    df_yesterday_uid = spark.sql(f"SELECT distinct uid FROM gmall.dwd_traffic_page_log WHERE dt='{yesterday}'")
    yesterday_uv = df_yesterday_uid.count()

    if yesterday_uv > 0:
        # 获取今日活跃用户 (从缓存取)
        df_today_uid = spark.sql("SELECT distinct uid FROM cached_log_today")
        
        # 内连接计算留存用户数
        retention_count = df_today_uid.join(df_yesterday_uid, "uid", "inner").count()
        retention_rate = round((retention_count / yesterday_uv) * 100, 2)
    else:
        retention_count = 0
        retention_rate = 0.00

    # 创建 DataFrame 输出
    spark.createDataFrame([(do_date, retention_count, retention_rate)], ["dt", "retention_cnt", "retention_rate"]) \
        .coalesce(1).write.mode("overwrite").csv(f"{export_base_path}/retention", header=True)

    # =========================================================
    # 6. 订单明细 (基于缓存视图)
    # =========================================================
    print(" -> 导出: 订单明细...")
    spark.sql(f"""
        SELECT sku_name, user_id, total_amount as price, create_time, 'CN' as region
        FROM cached_order_today
    """).coalesce(1).write.mode("overwrite").csv(f"{export_base_path}/details", header=True)

    # =========================================================
    # 7. 生成商品详情JSON (products_detail.json)
    # =========================================================
    print(" -> 生成: 商品详情JSON...")
    import json
    import random
    
    # 7.1 构建分类映射（与dwd_load.py保持一致）
    category_map = {
        "101": "数码3C",
        "102": "服装",
        "103": "家居",
        "104": "美妆",
        "105": "食品",
        "106": "运动",
        "107": "图书",
        "108": "母婴",
        "109": "家电",
        "110": "汽车用品",
        "111": "玩具",
        "112": "宠物用品",
        "113": "办公用品",
        "114": "户外用品"
    }
    
    # 7.2 获取所有商品基本信息（从ODS层），并直接映射分类
    df_all_skus = spark.sql("""
        SELECT 
            CAST(id AS STRING) as sku_id,
            sku_name,
            price,
            CAST(category3_id AS STRING) as category3_id,
            create_time,
            CASE 
                WHEN category3_id = '101' THEN '数码3C'
                WHEN category3_id = '102' THEN '服装'
                WHEN category3_id = '103' THEN '家居'
                WHEN category3_id = '104' THEN '美妆'
                WHEN category3_id = '105' THEN '食品'
                WHEN category3_id = '106' THEN '运动'
                WHEN category3_id = '107' THEN '图书'
                WHEN category3_id = '108' THEN '母婴'
                WHEN category3_id = '109' THEN '家电'
                WHEN category3_id = '110' THEN '汽车用品'
                WHEN category3_id = '111' THEN '玩具'
                WHEN category3_id = '112' THEN '宠物用品'
                WHEN category3_id = '113' THEN '办公用品'
                WHEN category3_id = '114' THEN '户外用品'
                ELSE '其他'
            END as category
        FROM gmall.ods_sku_info
    """)
    
    # 7.3 获取所有商品的销售统计（历史全量数据，按sku_id聚合）
    df_product_stats = spark.sql(f"""
        SELECT 
            CAST(sku_id AS STRING) as sku_id,
            SUM(sku_num) as sales_count,
            CAST(SUM(total_amount) AS DECIMAL(16,2)) as sales_amount,
            COUNT(DISTINCT user_id) as buyer_count
        FROM gmall.dwd_trade_order_detail
        WHERE dt <= '{do_date}'
        GROUP BY sku_id
    """)
    
    # 7.4 关联商品信息和销售统计
    df_products_detail = df_all_skus.join(
        df_product_stats.select("sku_id", "sales_count", "sales_amount", "buyer_count"),
        "sku_id",
        "left"
    )
    
    # 7.5 收集数据并构建JSON
    products_detail = {}
    rows = df_products_detail.collect()
    
    for row in rows:
        sku_id = str(row["sku_id"])
        sku_name = row["sku_name"] or "未知商品"
        price = float(row["price"]) if row["price"] else 0.0
        category3_id = str(row["category3_id"]) if row["category3_id"] else "114"
        create_time = row["create_time"] or "2025-10-01"
        
        # 获取分类名称（优先使用从ods_sku_info映射的分类，否则从category3_id映射）
        if row["category"] and row["category"] != "其他":
            category = row["category"]
        else:
            category = category_map.get(category3_id, "其他")
        
        # 从商品名称中提取品牌（简单逻辑，与Mock数据保持一致）
        brand = "未知品牌"
        sku_name_str = str(sku_name).upper()
        if any(b in sku_name_str for b in ["APPLE", "IPHONE", "MACBOOK", "IPAD", "AIRPODS", "WATCH"]):
            brand = "Apple"
        elif any(b in sku_name for b in ["华为", "Mate", "荣耀"]):
            brand = "华为"
        elif any(b in sku_name for b in ["小米", "红米"]):
            brand = "小米"
        elif any(b in sku_name_str for b in ["OPPO", "FIND"]):
            brand = "OPPO"
        else:
            # 尝试从名称开头提取品牌
            name_parts = str(sku_name).split()
            if name_parts:
                brand = name_parts[0]
        
        # 销售统计（如果没有销售数据，使用默认值）
        sales_count = int(row["sales_count"]) if row["sales_count"] else 0
        sales_amount = float(row["sales_amount"]) if row["sales_amount"] else 0.0
        buyer_count = int(row["buyer_count"]) if row["buyer_count"] else 0
        
        # 构建商品详情对象（与Mock数据格式完全一致）
        products_detail[sku_id] = {
            "sku_id": sku_id,
            "sku_name": sku_name,
            "category": category,
            "price": int(price),
            "original_price": int(price * 1.2) if price > 0 else 0,
            "brand": brand,
            "create_time": create_time.split()[0] if " " in str(create_time) else str(create_time),  # 只取日期部分
            "sales_count": sales_count,
            "sales_amount": round(sales_amount, 2),
            "buyer_count": buyer_count,
            "avg_rating": round(random.uniform(4.0, 5.0), 1)  # 随机评分，与Mock数据保持一致
        }
    
    # 7.6 写入JSON文件
    json_path = f"/opt/module/applog/export_data/{do_date}/products_detail.json"
    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(products_detail, f, ensure_ascii=False, indent=2)
    
    print(f"   ✅ 生成了 {len(products_detail)} 个商品的详情数据")

    # --- 清理缓存 ---
    df_log_today.unpersist()
    df_order_today.unpersist()

    print(f"✅ {do_date} ADS 计算完毕")
    spark.stop()

if __name__ == '__main__':
    main()