package com.gmall.analytics;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

/**
 * Gmall电商数据分析系统 - 后端API服务
 * 
 * 【毕设答辩说明】
 * 本系统是轻量化电商数据分析平台的后端服务，提供RESTful API接口。
 * 主要功能：
 * 1. 提供数据查询接口（RFM分析、漏斗分析、趋势分析等）
 * 2. 与Hive/Spark计算结果对接
 * 3. 为前端可视化大屏提供数据支持
 * 
 * @author T先生
 * @version 1.0.0
 */
@SpringBootApplication
@EnableScheduling
public class GmallAnalyticsApplication {
    
    public static void main(String[] args) {
        SpringApplication.run(GmallAnalyticsApplication.class, args);
        System.out.println("====================================");
        System.out.println("  Gmall Analytics API 启动成功！");
        System.out.println("  访问地址: http://localhost:8080");
        System.out.println("  API文档: http://localhost:8080/swagger-ui/");
        System.out.println("====================================");
    }
}




