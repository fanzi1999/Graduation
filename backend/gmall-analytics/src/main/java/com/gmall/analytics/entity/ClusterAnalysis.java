package com.gmall.analytics.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;

/**
 * 用户聚类分析实体类
 * 
 * 【毕设答辩说明】
 * 本模块使用Spark MLlib的K-Means算法进行用户聚类。
 * 
 * 特征维度：
 * 1. 订单数 (order_count)
 * 2. 总消费金额 (total_amount)
 * 3. 平均订单金额 (avg_amount)
 * 4. 浏览次数 (browse_count)
 * 5. 活跃天数 (active_days)
 * 6. 最近购买天数 (recency_days)
 * 
 * 聚类结果用于精准营销和个性化推荐。
 * 
 * @author T先生
 */
@Data
@TableName("ads_user_clustering")
public class ClusterAnalysis implements Serializable {
    
    private static final long serialVersionUID = 1L;
    
    /** 聚类ID */
    private Integer clusterId;
    
    /** 聚类标签 */
    private String clusterLabel;
    
    /** 用户数 */
    private Long userCount;
    
    /** 平均订单数 */
    private BigDecimal avgOrderCount;
    
    /** 平均消费金额 */
    private BigDecimal avgTotalAmount;
    
    /** 平均浏览次数 */
    private BigDecimal avgBrowseCount;
    
    /** 分析日期 */
    private String dt;
}




