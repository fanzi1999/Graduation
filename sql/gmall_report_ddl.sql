-- ============================================================
-- Gmall 电商数据分析系统 - MySQL 建表脚本
-- ============================================================
-- 【毕设答辩说明】
-- 本脚本创建MySQL数据库和表结构，用于存储Spark计算的分析结果。
-- 设计原则：
-- 1. 按日期分区，支持历史数据查询
-- 2. 使用合适的字段类型，提高查询效率
-- 3. 创建必要索引，优化查询性能
-- ============================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS gmall_report 
    DEFAULT CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

USE gmall_report;

-- ============================================================
-- 1. RFM用户价值分析表
-- ============================================================
DROP TABLE IF EXISTS ads_user_rfm;
CREATE TABLE ads_user_rfm (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    user_id VARCHAR(50) NOT NULL COMMENT '用户ID',
    r_score TINYINT NOT NULL COMMENT 'R评分(1-5)',
    f_score TINYINT NOT NULL COMMENT 'F评分(1-5)',
    m_score TINYINT NOT NULL COMMENT 'M评分(1-5)',
    rfm_total TINYINT COMMENT 'RFM总分',
    rfm_group VARCHAR(50) NOT NULL COMMENT '用户分类标签',
    recency_days INT COMMENT '最近购买天数',
    order_count INT COMMENT '订单数',
    total_amount DECIMAL(16,2) COMMENT '总消费金额',
    dt DATE NOT NULL COMMENT '分析日期',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_user_dt (user_id, dt),
    INDEX idx_rfm_group (rfm_group, dt),
    INDEX idx_dt (dt)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='RFM用户价值分析表';

-- ============================================================
-- 2. 转化漏斗分析表
-- ============================================================
DROP TABLE IF EXISTS ads_user_funnel;
CREATE TABLE ads_user_funnel (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    step_name VARCHAR(50) NOT NULL COMMENT '步骤名称',
    step_order TINYINT NOT NULL COMMENT '步骤顺序',
    uv_count BIGINT NOT NULL COMMENT '独立访客数',
    conversion_rate DECIMAL(10,2) COMMENT '转化率(%)',
    overall_rate DECIMAL(10,2) COMMENT '整体转化率(%)',
    dt DATE NOT NULL COMMENT '分析日期',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_dt (dt),
    INDEX idx_step_dt (step_order, dt)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='转化漏斗分析表';

-- ============================================================
-- 3. 趋势分析表
-- ============================================================
DROP TABLE IF EXISTS ads_trend_stats;
CREATE TABLE ads_trend_stats (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    dt DATE NOT NULL COMMENT '日期',
    gmv DECIMAL(16,2) NOT NULL COMMENT 'GMV(总交易额)',
    paid_users BIGINT COMMENT '付费用户数',
    order_count BIGINT COMMENT '订单数',
    avg_order_amount DECIMAL(10,2) COMMENT '平均订单金额',
    dau BIGINT COMMENT 'DAU(日活跃用户)',
    new_users BIGINT COMMENT '新增用户数',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE INDEX idx_dt (dt)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='趋势分析表';

-- ============================================================
-- 4. 用户聚类分析表
-- ============================================================
DROP TABLE IF EXISTS ads_user_clustering;
CREATE TABLE ads_user_clustering (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    cluster_id TINYINT NOT NULL COMMENT '聚类ID',
    cluster_label VARCHAR(50) NOT NULL COMMENT '聚类标签',
    user_count BIGINT NOT NULL COMMENT '用户数',
    avg_order_count DECIMAL(10,2) COMMENT '平均订单数',
    avg_total_amount DECIMAL(16,2) COMMENT '平均消费金额',
    avg_browse_count DECIMAL(10,2) COMMENT '平均浏览次数',
    avg_active_days DECIMAL(10,2) COMMENT '平均活跃天数',
    dt DATE NOT NULL COMMENT '分析日期',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_dt (dt),
    INDEX idx_cluster_dt (cluster_id, dt)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户聚类分析表';

-- ============================================================
-- 5. 热销商品排行表
-- ============================================================
DROP TABLE IF EXISTS ads_top_products;
CREATE TABLE ads_top_products (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    sku_id VARCHAR(50) COMMENT '商品ID',
    sku_name VARCHAR(200) NOT NULL COMMENT '商品名称',
    sales_num BIGINT NOT NULL COMMENT '销售数量',
    sales_amount DECIMAL(16,2) NOT NULL COMMENT '销售金额',
    rank_num INT COMMENT '排名',
    dt DATE NOT NULL COMMENT '分析日期',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_dt (dt),
    INDEX idx_rank_dt (rank_num, dt)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='热销商品排行表';

-- ============================================================
-- 6. 流量深度指标表
-- ============================================================
DROP TABLE IF EXISTS ads_traffic_stats;
CREATE TABLE ads_traffic_stats (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    dt DATE NOT NULL COMMENT '日期',
    dau BIGINT COMMENT 'DAU(日活跃用户)',
    pv BIGINT COMMENT '页面浏览量',
    avg_duration DECIMAL(10,2) COMMENT '平均停留时长(秒)',
    avg_depth DECIMAL(10,2) COMMENT '平均访问深度',
    bounce_rate DECIMAL(10,2) COMMENT '跳出率(%)',
    retention_rate DECIMAL(10,2) COMMENT '次日留存率(%)',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE INDEX idx_dt (dt)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='流量深度指标表';

-- ============================================================
-- 7. AI分析报告表
-- ============================================================
DROP TABLE IF EXISTS ads_ai_report;
CREATE TABLE ads_ai_report (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    dt DATE NOT NULL COMMENT '分析日期',
    report_content TEXT NOT NULL COMMENT '报告内容(Markdown)',
    data_summary JSON COMMENT '数据摘要(JSON)',
    generate_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间',
    UNIQUE INDEX idx_dt (dt)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI分析报告表';

-- ============================================================
-- 初始化测试数据
-- ============================================================
INSERT INTO ads_trend_stats (dt, gmv, paid_users, order_count, avg_order_amount, dau, new_users) VALUES
('2025-11-09', 1962704.00, 85, 408, 4810.00, 500, 50),
('2025-11-10', 1969013.00, 80, 405, 4861.00, 520, 45),
('2025-11-11', 2389695.00, 88, 409, 5842.00, 600, 60),
('2025-11-12', 2162107.00, 84, 398, 5432.00, 550, 55),
('2025-11-13', 2583539.00, 89, 374, 6907.00, 580, 48),
('2025-11-14', 1998803.00, 88, 394, 5073.00, 540, 52),
('2025-11-15', 1645166.00, 85, 389, 4229.00, 510, 47);

-- 显示创建结果
SELECT TABLE_NAME, TABLE_COMMENT 
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'gmall_report';




