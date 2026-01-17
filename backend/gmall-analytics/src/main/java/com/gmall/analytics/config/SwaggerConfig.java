package com.gmall.analytics.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import springfox.documentation.builders.ApiInfoBuilder;
import springfox.documentation.builders.PathSelectors;
import springfox.documentation.builders.RequestHandlerSelectors;
import springfox.documentation.service.ApiInfo;
import springfox.documentation.service.Contact;
import springfox.documentation.spi.DocumentationType;
import springfox.documentation.spring.web.plugins.Docket;

/**
 * Swagger API文档配置
 * 
 * 【毕设答辩说明】
 * 配置Swagger自动生成API文档，便于：
 * 1. 前端开发人员查看接口定义
 * 2. 测试人员进行接口测试
 * 3. 答辩时展示系统API设计
 * 
 * 访问地址: http://localhost:8080/api/swagger-ui/
 * 
 * @author T先生
 */
@Configuration
public class SwaggerConfig {
    
    @Bean
    public Docket createRestApi() {
        return new Docket(DocumentationType.OAS_30)
                .apiInfo(apiInfo())
                .select()
                .apis(RequestHandlerSelectors.basePackage("com.gmall.analytics.controller"))
                .paths(PathSelectors.any())
                .build();
    }
    
    private ApiInfo apiInfo() {
        return new ApiInfoBuilder()
                .title("Gmall Analytics API")
                .description("轻量化电商数据分析系统 - 后端API文档")
                .contact(new Contact("T先生", "", ""))
                .version("1.0.0")
                .build();
    }
}




