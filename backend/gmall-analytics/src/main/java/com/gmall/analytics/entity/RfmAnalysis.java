package com.gmall.analytics.entity;

import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;

/**
 * RFM用户价值分析实体类
 * 
 * 【毕设答辩说明】
 * RFM模型是客户价值分析的经典方法：
 * - R (Recency): 最近一次消费时间，越近得分越高
 * - F (Frequency): 消费频率，越高得分越高
 * - M (Monetary): 消费金额，越高得分越高
 * 
 * 本系统基于Spark SQL计算RFM得分，并进行用户分层标签化。
 * 
 * @author T先生
 */
@Data
@TableName("ads_user_rfm")
public class RfmAnalysis implements Serializable {
    
    private static final long serialVersionUID = 1L;
    
    @TableId
    private String userId;
    
    /** R评分 (1-5分) */
    private Integer rScore;
    
    /** F评分 (1-5分) */
    private Integer fScore;
    
    /** M评分 (1-5分) */
    private Integer mScore;
    
    /** RFM总分 */
    private Integer rfmTotal;
    
    /** 用户分类标签 */
    private String rfmGroup;
    
    /** 最近购买天数 */
    private Integer recencyDays;
    
    /** 订单数 */
    private Integer orderCount;
    
    /** 总消费金额 */
    private BigDecimal totalAmount;
    
    /** 分析日期 */
    private String dt;
}




