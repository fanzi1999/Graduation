import os
import sys
from pyspark.sql import SparkSession

# 这里的用户名要改成你的 Hadoop 用户名
os.environ['HADOOP_USER_NAME'] = 'atguigu'

def main():
    if len(sys.argv) > 1:
        do_date = sys.argv[1]
    else:
        do_date = '2025-11-30' 

    print(f"=== 正在进行高级业务分析 (RFM & 漏斗) 日期: {do_date} ===")

    spark = SparkSession.builder \
        .appName(f"Gmall_ADS_Advanced_{do_date}") \
        .master("local[*]") \
        .enableHiveSupport() \
        .config("spark.eventLog.enabled", "false") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")

    # =========================================================================
    # 1. 用户价值分析 (RFM模型)
    # =========================================================================
    print("--- 正在计算: RFM 用户价值模型 ---")

    # 【修正1】建表时，dt 必须放在 PARTITIONED BY 里面，不能放在普通列里
    spark.sql("""
        CREATE TABLE IF NOT EXISTS gmall.ads_user_rfm_day (
            user_id STRING COMMENT '用户ID',
            r_score INT COMMENT 'R分值',
            f_score INT COMMENT 'F分值',
            m_score INT COMMENT 'M分值',
            rfm_group STRING COMMENT '客户分类'
        ) COMMENT '用户RFM模型表'
        PARTITIONED BY (dt STRING)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE
    """)

    # 【修正2】SELECT 里面不能包含 dt，因为我们使用的是静态分区写入 PARTITION(dt='...')
    # 使用更精确的RFM评分算法
    sql_rfm = f"""
    INSERT OVERWRITE TABLE gmall.ads_user_rfm_day PARTITION(dt='{do_date}')
    WITH user_stats AS (
        SELECT
            user_id,
            max(create_time) as last_order_time,
            count(distinct order_id) as order_count,
            sum(total_amount) as total_amount,
            datediff('{do_date}', max(create_time)) as recency_days
        FROM gmall.dwd_trade_order_detail
        WHERE dt <= '{do_date}' AND total_amount > 0
        GROUP BY user_id
    ),
    rfm_scores AS (
    SELECT
        user_id,
            recency_days,
            order_count,
            total_amount,
            -- R评分：最近一次购买时间（越小越好，所以用反向评分）
        CASE 
                WHEN recency_days <= 7 THEN 5
                WHEN recency_days <= 15 THEN 4
                WHEN recency_days <= 30 THEN 3
                WHEN recency_days <= 60 THEN 2
            ELSE 1 
        END as r_score,
        
            -- F评分：购买频率
        CASE 
                WHEN order_count >= 10 THEN 5
                WHEN order_count >= 5 THEN 4
                WHEN order_count >= 3 THEN 3
                WHEN order_count >= 2 THEN 2
            ELSE 1 
        END as f_score,
        
            -- M评分：消费金额（使用分位数方法更科学）
        CASE 
                WHEN total_amount >= 5000 THEN 5
                WHEN total_amount >= 2000 THEN 4
                WHEN total_amount >= 1000 THEN 3
                WHEN total_amount >= 500 THEN 2
            ELSE 1 
            END as m_score
        FROM user_stats
    )
    SELECT
        user_id,
        r_score,
        f_score,
        m_score,
        -- 基于RFM组合打标签（8种组合）
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN '重要价值客户'
            WHEN r_score >= 4 AND f_score >= 4 AND m_score < 4 THEN '重要发展客户'
            WHEN r_score >= 4 AND f_score < 4 AND m_score >= 4 THEN '重要保持客户'
            WHEN r_score >= 4 AND f_score < 4 AND m_score < 4 THEN '重要挽留客户'
            WHEN r_score < 4 AND f_score >= 4 AND m_score >= 4 THEN '一般价值客户'
            WHEN r_score < 4 AND f_score >= 4 AND m_score < 4 THEN '一般发展客户'
            WHEN r_score < 4 AND f_score < 4 AND m_score >= 4 THEN '一般保持客户'
            ELSE '一般挽留客户'
        END as rfm_group
    FROM rfm_scores
    """
    spark.sql(sql_rfm)
    print("✅ RFM 模型计算完成")

    # =========================================================================
    # 2. 转化漏斗分析 (Funnel Analysis)
    # =========================================================================
    print("--- 正在计算: 流量转化漏斗 ---")

    # 【修正3】同样，dt 放进分区定义
    spark.sql("""
        CREATE TABLE IF NOT EXISTS gmall.ads_user_funnel_day (
            step_name STRING COMMENT '环节名称',
            uv_count BIGINT COMMENT '独立访客数',
            conversion_rate DECIMAL(16,2) COMMENT '转化率(%)'
        ) COMMENT '漏斗分析表'
        PARTITIONED BY (dt STRING)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE
    """)

    # 【修正4】SELECT 列表中去掉 dt
    sql_funnel = f"""
    INSERT OVERWRITE TABLE gmall.ads_user_funnel_day PARTITION(dt='{do_date}')
    WITH funnel_base AS (
        SELECT 
            count(distinct case when page_id='home' then uid end) as home_uv,
            count(distinct case when page_id='good_detail' then uid end) as detail_uv,
            count(distinct case when page_id='cart' then uid end) as cart_uv,
            count(distinct case when page_id='trade' then uid end) as trade_uv,
            count(distinct case when page_id='payment' then uid end) as pay_uv
        FROM gmall.dwd_traffic_page_log
        WHERE dt = '{do_date}'
    )
    SELECT '1_首页', home_uv, 100.00 FROM funnel_base
    UNION ALL
    SELECT '2_详情页', detail_uv, cast(detail_uv/home_uv*100 as decimal(16,2)) FROM funnel_base
    UNION ALL
    SELECT '3_加购', cart_uv, cast(cart_uv/detail_uv*100 as decimal(16,2)) FROM funnel_base
    UNION ALL
    SELECT '4_下单', trade_uv, cast(trade_uv/cart_uv*100 as decimal(16,2)) FROM funnel_base
    UNION ALL
    SELECT '5_支付', pay_uv, cast(pay_uv/trade_uv*100 as decimal(16,2)) FROM funnel_base
    """
    spark.sql(sql_funnel)
    print("✅ 转化漏斗计算完成")

    print(f"=== {do_date} 高级分析结束 ===")
    spark.stop()

if __name__ == '__main__':
    main()