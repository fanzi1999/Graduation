package com.gmall.analytics.service;

import com.gmall.analytics.vo.DashboardVO;

import java.util.List;
import java.util.Map;

/**
 * 数据分析服务接口
 * 
 * 【毕设答辩说明】
 * 定义数据分析相关的业务方法，由实现类从CSV文件或Hive表读取数据。
 * 
 * @author T先生
 */
public interface AnalyticsService {
    
    /**
     * 获取大屏数据
     * @param date 日期 (YYYY-MM-DD)
     * @return 大屏数据VO
     */
    DashboardVO getDashboardData(String date);
    
    /**
     * 获取RFM分析数据
     * @param date 日期
     * @return RFM分布列表
     */
    List<Map<String, Object>> getRfmAnalysis(String date);
    
    /**
     * 获取漏斗分析数据
     * @param date 日期
     * @return 漏斗数据列表
     */
    List<Map<String, Object>> getFunnelAnalysis(String date);
    
    /**
     * 获取趋势分析数据
     * @param startDate 开始日期
     * @param endDate 结束日期
     * @return 趋势数据列表
     */
    List<Map<String, Object>> getTrendAnalysis(String startDate, String endDate);
    
    /**
     * 获取聚类分析数据
     * @param date 日期
     * @return 聚类分布列表
     */
    List<Map<String, Object>> getClusterAnalysis(String date);
    
    /**
     * 获取热销商品排行
     * @param date 日期
     * @param topN 前N名
     * @return 商品排行列表
     */
    List<Map<String, Object>> getTopProducts(String date, int topN);
    
    /**
     * 生成AI分析报告
     * @param date 日期
     * @return AI报告内容(Markdown格式)
     */
    String generateAiReport(String date);
}




