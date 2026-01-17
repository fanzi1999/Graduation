package com.gmall.analytics.vo;

import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;
import java.util.List;
import java.util.Map;

/**
 * 数据大屏VO
 * 
 * 【毕设答辩说明】
 * 整合多个数据源，为前端大屏提供一站式数据接口。
 * 减少前端多次请求，提升加载速度。
 * 
 * @author T先生
 */
@Data
public class DashboardVO implements Serializable {
    
    private static final long serialVersionUID = 1L;
    
    /** 今日GMV */
    private BigDecimal todayGmv;
    
    /** 今日订单数 */
    private Long todayOrders;
    
    /** 今日付费用户数 */
    private Long todayPaidUsers;
    
    /** 今日DAU */
    private Long todayDau;
    
    /** GMV环比增长率 */
    private BigDecimal gmvGrowthRate;
    
    /** 漏斗数据 */
    private List<Map<String, Object>> funnelData;
    
    /** RFM分布数据 */
    private List<Map<String, Object>> rfmDistribution;
    
    /** 聚类分布数据 */
    private List<Map<String, Object>> clusterDistribution;
    
    /** 7日趋势数据 */
    private List<Map<String, Object>> trendData;
    
    /** Top5热销商品 */
    private List<Map<String, Object>> topProducts;
    
    /** 平均停留时长(秒) */
    private BigDecimal avgDuration;
    
    /** AI分析报告 */
    private String aiReport;
}




