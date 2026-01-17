package com.gmall.analytics.controller;

import com.gmall.analytics.common.Result;
import com.gmall.analytics.service.AnalyticsService;
import com.gmall.analytics.vo.DashboardVO;
import io.swagger.annotations.Api;
import io.swagger.annotations.ApiOperation;
import io.swagger.annotations.ApiParam;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Map;

/**
 * 数据分析API控制器
 * 
 * 【毕设答辩说明】
 * 提供RESTful风格的数据查询接口，支持：
 * 1. 大屏数据一站式查询
 * 2. RFM用户分析查询
 * 3. 转化漏斗分析查询
 * 4. 趋势分析查询
 * 5. 聚类分析查询
 * 6. AI报告生成
 * 
 * 所有接口支持跨域访问，便于前端调用。
 * 
 * @author T先生
 */
@Slf4j
@RestController
@RequestMapping("/analytics")
@RequiredArgsConstructor
@CrossOrigin(origins = "*")  // 允许跨域访问
@Api(tags = "数据分析接口")
public class AnalyticsController {
    
    private final AnalyticsService analyticsService;
    
    /**
     * 获取大屏数据（一站式接口）
     * 
     * 【接口说明】
     * 整合所有大屏需要的数据，减少前端请求次数。
     * 包含：GMV、订单数、漏斗、RFM、趋势、热销商品等。
     */
    @GetMapping("/dashboard")
    @ApiOperation("获取大屏数据")
    public Result<DashboardVO> getDashboard(
            @ApiParam("日期(YYYY-MM-DD)，默认今天") 
            @RequestParam(required = false) String date) {
        
        // 默认使用今天的日期
        if (date == null || date.isEmpty()) {
            date = LocalDate.now().format(DateTimeFormatter.ISO_DATE);
        }
        
        log.info("获取大屏数据, 日期: {}", date);
        
        try {
            DashboardVO data = analyticsService.getDashboardData(date);
            return Result.success(data);
        } catch (Exception e) {
            log.error("获取大屏数据失败", e);
            return Result.error("获取数据失败: " + e.getMessage());
        }
    }
    
    /**
     * 获取RFM用户分析
     * 
     * 【接口说明】
     * 返回RFM模型的用户分布数据，用于用户价值分析。
     */
    @GetMapping("/rfm")
    @ApiOperation("获取RFM用户分析")
    public Result<List<Map<String, Object>>> getRfmAnalysis(
            @ApiParam("日期(YYYY-MM-DD)") 
            @RequestParam(required = false) String date) {
        
        if (date == null || date.isEmpty()) {
            date = LocalDate.now().format(DateTimeFormatter.ISO_DATE);
        }
        
        log.info("获取RFM分析, 日期: {}", date);
        
        try {
            List<Map<String, Object>> data = analyticsService.getRfmAnalysis(date);
            return Result.success(data);
        } catch (Exception e) {
            log.error("获取RFM分析失败", e);
            return Result.error("获取数据失败: " + e.getMessage());
        }
    }
    
    /**
     * 获取转化漏斗分析
     * 
     * 【接口说明】
     * 返回用户转化路径的各环节数据。
     * 路径：首页 -> 详情页 -> 加购 -> 下单 -> 支付
     */
    @GetMapping("/funnel")
    @ApiOperation("获取转化漏斗分析")
    public Result<List<Map<String, Object>>> getFunnelAnalysis(
            @ApiParam("日期(YYYY-MM-DD)") 
            @RequestParam(required = false) String date) {
        
        if (date == null || date.isEmpty()) {
            date = LocalDate.now().format(DateTimeFormatter.ISO_DATE);
        }
        
        log.info("获取漏斗分析, 日期: {}", date);
        
        try {
            List<Map<String, Object>> data = analyticsService.getFunnelAnalysis(date);
            return Result.success(data);
        } catch (Exception e) {
            log.error("获取漏斗分析失败", e);
            return Result.error("获取数据失败: " + e.getMessage());
        }
    }
    
    /**
     * 获取趋势分析
     * 
     * 【接口说明】
     * 返回指定日期范围内的GMV、订单数等核心指标趋势。
     */
    @GetMapping("/trend")
    @ApiOperation("获取趋势分析")
    public Result<List<Map<String, Object>>> getTrendAnalysis(
            @ApiParam("开始日期") @RequestParam(required = false) String startDate,
            @ApiParam("结束日期") @RequestParam(required = false) String endDate) {
        
        if (endDate == null || endDate.isEmpty()) {
            endDate = LocalDate.now().format(DateTimeFormatter.ISO_DATE);
        }
        if (startDate == null || startDate.isEmpty()) {
            startDate = LocalDate.now().minusDays(6).format(DateTimeFormatter.ISO_DATE);
        }
        
        log.info("获取趋势分析, 范围: {} ~ {}", startDate, endDate);
        
        try {
            List<Map<String, Object>> data = analyticsService.getTrendAnalysis(startDate, endDate);
            return Result.success(data);
        } catch (Exception e) {
            log.error("获取趋势分析失败", e);
            return Result.error("获取数据失败: " + e.getMessage());
        }
    }
    
    /**
     * 获取用户聚类分析
     * 
     * 【接口说明】
     * 返回K-Means聚类的结果，展示用户群体分布。
     */
    @GetMapping("/cluster")
    @ApiOperation("获取用户聚类分析")
    public Result<List<Map<String, Object>>> getClusterAnalysis(
            @ApiParam("日期(YYYY-MM-DD)") 
            @RequestParam(required = false) String date) {
        
        if (date == null || date.isEmpty()) {
            date = LocalDate.now().format(DateTimeFormatter.ISO_DATE);
        }
        
        log.info("获取聚类分析, 日期: {}", date);
        
        try {
            List<Map<String, Object>> data = analyticsService.getClusterAnalysis(date);
            return Result.success(data);
        } catch (Exception e) {
            log.error("获取聚类分析失败", e);
            return Result.error("获取数据失败: " + e.getMessage());
        }
    }
    
    /**
     * 获取热销商品排行
     * 
     * 【接口说明】
     * 返回销售额最高的商品列表。
     */
    @GetMapping("/top-products")
    @ApiOperation("获取热销商品排行")
    public Result<List<Map<String, Object>>> getTopProducts(
            @ApiParam("日期(YYYY-MM-DD)") @RequestParam(required = false) String date,
            @ApiParam("返回数量，默认5") @RequestParam(defaultValue = "5") int topN) {
        
        if (date == null || date.isEmpty()) {
            date = LocalDate.now().format(DateTimeFormatter.ISO_DATE);
        }
        
        log.info("获取热销商品, 日期: {}, TopN: {}", date, topN);
        
        try {
            List<Map<String, Object>> data = analyticsService.getTopProducts(date, topN);
            return Result.success(data);
        } catch (Exception e) {
            log.error("获取热销商品失败", e);
            return Result.error("获取数据失败: " + e.getMessage());
        }
    }
    
    /**
     * 获取AI分析报告
     * 
     * 【接口说明】
     * 返回基于DeepSeek生成的业务洞察报告。
     * 报告为Markdown格式，前端可直接渲染。
     */
    @GetMapping("/ai-report")
    @ApiOperation("获取AI分析报告")
    public Result<String> getAiReport(
            @ApiParam("日期(YYYY-MM-DD)") 
            @RequestParam(required = false) String date) {
        
        if (date == null || date.isEmpty()) {
            date = LocalDate.now().format(DateTimeFormatter.ISO_DATE);
        }
        
        log.info("获取AI报告, 日期: {}", date);
        
        try {
            String report = analyticsService.generateAiReport(date);
            return Result.success(report);
        } catch (Exception e) {
            log.error("获取AI报告失败", e);
            return Result.error("获取报告失败: " + e.getMessage());
        }
    }
    
    /**
     * 健康检查接口
     */
    @GetMapping("/health")
    @ApiOperation("健康检查")
    public Result<String> health() {
        return Result.success("Gmall Analytics API is running!");
    }
}




