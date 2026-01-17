package com.gmall.analytics.service.impl;

import com.gmall.analytics.service.AnalyticsService;
import com.gmall.analytics.vo.DashboardVO;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.io.BufferedReader;
import java.io.FileReader;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.*;

/**
 * 数据分析服务实现类
 * 
 * 【毕设答辩说明】
 * 本实现类从CSV文件读取Spark计算的结果数据。
 * 
 * 技术决策说明：
 * 1. 选择读取CSV而非直接查询Hive，是因为：
 *    - 减少对Hive服务的依赖，提升响应速度
 *    - CSV文件可以被前端直接使用，减少数据冗余
 *    - 符合轻量化架构设计理念
 * 
 * 2. 异常处理策略：
 *    - 文件不存在时返回空数据，不抛出异常
 *    - 数据解析失败时跳过该行，继续处理其他数据
 * 
 * @author T先生
 */
@Slf4j
@Service
public class AnalyticsServiceImpl implements AnalyticsService {
    
    @Value("${gmall.frontend-data-path:/home/atguigu/my-big-screen/public/data}")
    private String frontendDataPath;
    
    @Value("${gmall.export-path:/opt/module/applog/export_data}")
    private String exportPath;
    
    @Override
    public DashboardVO getDashboardData(String date) {
        DashboardVO vo = new DashboardVO();
        
        try {
            // 加载各项数据
            vo.setFunnelData(getFunnelAnalysis(date));
            vo.setRfmDistribution(getRfmAnalysis(date));
            vo.setClusterDistribution(getClusterAnalysis(date));
            vo.setTrendData(getTrendAnalysis(null, date));
            vo.setTopProducts(getTopProducts(date, 5));
            
            // 计算核心KPI
            List<Map<String, Object>> trends = vo.getTrendData();
            if (trends != null && !trends.isEmpty()) {
                Map<String, Object> latestTrend = trends.get(trends.size() - 1);
                vo.setTodayGmv(new BigDecimal(String.valueOf(latestTrend.getOrDefault("gmv", "0"))));
                vo.setTodayOrders(Long.parseLong(String.valueOf(latestTrend.getOrDefault("orderCount", "0"))));
                vo.setTodayPaidUsers(Long.parseLong(String.valueOf(latestTrend.getOrDefault("paidUsers", "0"))));
                
                // 计算环比增长率
                if (trends.size() >= 2) {
                    Map<String, Object> prevTrend = trends.get(trends.size() - 2);
                    BigDecimal prevGmv = new BigDecimal(String.valueOf(prevTrend.getOrDefault("gmv", "1")));
                    if (prevGmv.compareTo(BigDecimal.ZERO) > 0) {
                        BigDecimal growthRate = vo.getTodayGmv()
                            .subtract(prevGmv)
                            .divide(prevGmv, 4, RoundingMode.HALF_UP)
                            .multiply(new BigDecimal("100"));
                        vo.setGmvGrowthRate(growthRate);
                    }
                }
            }
            
            // 加载深度指标
            List<Map<String, Object>> deepData = loadCsvData(frontendDataPath + "/deep.csv");
            if (!deepData.isEmpty()) {
                Map<String, Object> deep = deepData.get(0);
                // CSV格式: avg_dur, depth, dau
                String avgDurStr = String.valueOf(deep.values().toArray()[0]);
                vo.setAvgDuration(new BigDecimal(avgDurStr));
                String dauStr = String.valueOf(deep.values().toArray()[2]);
                vo.setTodayDau(Long.parseLong(dauStr));
            }
            
            // 尝试加载AI报告
            vo.setAiReport(generateAiReport(date));
            
        } catch (Exception e) {
            log.error("获取大屏数据失败: {}", e.getMessage(), e);
        }
        
        return vo;
    }
    
    @Override
    public List<Map<String, Object>> getRfmAnalysis(String date) {
        // 读取RFM统计数据
        // CSV格式: rfm_group, user_count
        return loadCsvData(frontendDataPath + "/rfm.csv");
    }
    
    @Override
    public List<Map<String, Object>> getFunnelAnalysis(String date) {
        // 读取漏斗数据
        // CSV格式: step, uv, rate
        List<Map<String, Object>> data = loadCsvData(frontendDataPath + "/funnel.csv");
        
        // 按步骤排序
        data.sort((a, b) -> {
            String stepA = String.valueOf(a.getOrDefault("step", ""));
            String stepB = String.valueOf(b.getOrDefault("step", ""));
            return stepA.compareTo(stepB);
        });
        
        return data;
    }
    
    @Override
    public List<Map<String, Object>> getTrendAnalysis(String startDate, String endDate) {
        // 读取趋势数据
        // CSV格式: dt, gmv, paid_users, order_count
        List<Map<String, Object>> data = loadCsvData(frontendDataPath + "/trend.csv");
        
        // 按日期排序
        data.sort((a, b) -> {
            String dateA = String.valueOf(a.getOrDefault("dt", ""));
            String dateB = String.valueOf(b.getOrDefault("dt", ""));
            return dateA.compareTo(dateB);
        });
        
        return data;
    }
    
    @Override
    public List<Map<String, Object>> getClusterAnalysis(String date) {
        // 读取聚类数据
        // CSV格式: cluster_label, user_count, avg_order_count, avg_total_amount, avg_browse_count
        return loadCsvData(frontendDataPath + "/clustering.csv");
    }
    
    @Override
    public List<Map<String, Object>> getTopProducts(String date, int topN) {
        // 读取Top商品数据
        // CSV格式: sku_name, sales_num, sales_amount
        List<Map<String, Object>> data = loadCsvData(frontendDataPath + "/top5.csv");
        
        // 限制返回数量
        if (data.size() > topN) {
            data = data.subList(0, topN);
        }
        
        return data;
    }
    
    @Override
    public String generateAiReport(String date) {
        // 尝试读取已生成的AI报告
        String reportPath = frontendDataPath + "/ai_report.md";
        try (BufferedReader reader = new BufferedReader(new FileReader(reportPath))) {
            StringBuilder content = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                content.append(line).append("\n");
            }
            return content.toString();
        } catch (Exception e) {
            log.warn("AI报告文件不存在或读取失败: {}", reportPath);
            return generateDefaultReport(date);
        }
    }
    
    /**
     * 生成默认报告（当AI报告不可用时）
     */
    private String generateDefaultReport(String date) {
        StringBuilder report = new StringBuilder();
        report.append("# 电商数据分析报告\n\n");
        report.append("**分析日期**: ").append(date).append("\n\n");
        report.append("## 数据概览\n\n");
        report.append("本报告基于轻量化数仓系统自动生成。\n\n");
        report.append("## 分析建议\n\n");
        report.append("1. 持续关注用户转化漏斗各环节的转化率\n");
        report.append("2. 针对RFM模型中的"重要挽留客户"制定激活策略\n");
        report.append("3. 优化热销商品的库存和推荐策略\n");
        return report.toString();
    }
    
    /**
     * 从CSV文件加载数据
     * 
     * 【边缘情况处理】
     * 1. 文件不存在：返回空列表
     * 2. 文件为空：返回空列表
     * 3. 数据行解析失败：跳过该行，继续处理
     */
    private List<Map<String, Object>> loadCsvData(String filePath) {
        List<Map<String, Object>> result = new ArrayList<>();
        
        try (BufferedReader reader = new BufferedReader(new FileReader(filePath))) {
            String headerLine = reader.readLine();
            if (headerLine == null || headerLine.trim().isEmpty()) {
                return result;
            }
            
            String[] headers = headerLine.split(",");
            String line;
            
            while ((line = reader.readLine()) != null) {
                if (line.trim().isEmpty()) continue;
                
                try {
                    String[] values = line.split(",");
                    Map<String, Object> row = new LinkedHashMap<>();
                    
                    for (int i = 0; i < headers.length && i < values.length; i++) {
                        String header = headers[i].trim();
                        String value = values[i].trim();
                        
                        // 尝试转换为数字类型
                        try {
                            if (value.contains(".")) {
                                row.put(header, new BigDecimal(value));
                            } else {
                                row.put(header, Long.parseLong(value));
                            }
                        } catch (NumberFormatException e) {
                            row.put(header, value);
                        }
                    }
                    
                    result.add(row);
                } catch (Exception e) {
                    log.warn("解析CSV行失败: {}", line);
                }
            }
        } catch (Exception e) {
            log.warn("读取CSV文件失败: {} - {}", filePath, e.getMessage());
        }
        
        return result;
    }
}




