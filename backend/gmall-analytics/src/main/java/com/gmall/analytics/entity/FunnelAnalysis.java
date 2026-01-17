package com.gmall.analytics.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;

/**
 * 转化漏斗分析实体类
 * 
 * 【毕设答辩说明】
 * 转化漏斗分析是电商运营的核心指标，用于分析用户从进入到最终转化的全流程。
 * 本系统分析的转化路径：
 * 首页访问 -> 商品详情页 -> 加入购物车 -> 下单 -> 支付
 * 
 * 通过分析各环节的转化率，可以发现用户流失点，优化产品体验。
 * 
 * @author T先生
 */
@Data
@TableName("ads_user_funnel")
public class FunnelAnalysis implements Serializable {
    
    private static final long serialVersionUID = 1L;
    
    /** 步骤名称 */
    private String stepName;
    
    /** 步骤编号 */
    private Integer stepOrder;
    
    /** 独立访客数 */
    private Long uvCount;
    
    /** 相对于上一步的转化率 */
    private BigDecimal conversionRate;
    
    /** 相对于第一步的整体转化率 */
    private BigDecimal overallRate;
    
    /** 分析日期 */
    private String dt;
}




