package com.gmall.analytics.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;

/**
 * 趋势分析实体类
 * 
 * 【毕设答辩说明】
 * 趋势分析展示了核心业务指标的时间变化，是运营决策的重要依据。
 * 本系统支持7日、30日等多维度趋势分析。
 * 
 * @author T先生
 */
@Data
@TableName("ads_trend_stats")
public class TrendAnalysis implements Serializable {
    
    private static final long serialVersionUID = 1L;
    
    /** 日期 */
    private String dt;
    
    /** GMV (总交易额) */
    private BigDecimal gmv;
    
    /** 付费用户数 */
    private Long paidUsers;
    
    /** 订单数 */
    private Long orderCount;
    
    /** 平均订单金额 */
    private BigDecimal avgOrderAmount;
    
    /** DAU (日活跃用户) */
    private Long dau;
    
    /** 新增用户数 */
    private Long newUsers;
}




