#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI报告生成模块 (DeepSeek集成) - 交互式增强版
功能：
1. 数据摘要：自动从ADS层提取关键指标
2. AI洞察：调用DeepSeek API生成专业分析报告
3. 自适应看板：根据数据状态自动生成前端配置(JSON)

【技术亮点】
- Prompt Engineering: 角色扮演+思维链(CoT)
- Adaptive UI: 数据驱动的UI配置生成
- Fault Tolerance: API降级保护
"""

import sys
import os
import json
import requests
from datetime import datetime
from pyspark.sql import SparkSession

# 配置 Hadoop 用户
os.environ['HADOOP_USER_NAME'] = 'atguigu'

# DeepSeek API 配置
API_KEY = "sk-5d8ca29568224ebcb07e344879ad084d" # 请替换为你的真实Key
API_URL = "https://api.deepseek.com/v1/chat/completions"

def get_data_summary(spark, do_date):
    """
    步骤 1: 从 Hive ADS 层提取全量数据摘要
    """
    print(" -> 正在提取 Hive 数据摘要...")
    summary = {"date": do_date}

    # 1. 核心指标 (GMV, 用户, 订单)
    try:
        core_df = spark.sql(f"""
            SELECT sum(total_amount) as gmv, count(distinct user_id) as users, count(order_id) as orders
            FROM gmall.dwd_trade_order_detail WHERE dt='{do_date}'
        """).collect()[0]
        summary['core'] = {
            "gmv": float(core_df['gmv'] or 0),
            "users": int(core_df['users'] or 0),
            "orders": int(core_df['orders'] or 0)
        }
    except: summary['core'] = {}

    # 2. 漏斗转化率 (Funnel)
    try:
        funnel_data = spark.sql(f"SELECT * FROM gmall.ads_user_funnel WHERE dt='{do_date}'").collect()
        summary['funnel'] = {row['step']: row['rate'] for row in funnel_data}
    except: summary['funnel'] = {}

    # 3. 聚类结果分布 (Clustering)
    try:
        cluster_data = spark.sql(f"""
            SELECT cluster_label, count(*) as cnt 
            FROM gmall.ads_user_clustering WHERE dt='{do_date}' GROUP BY cluster_label
        """).collect()
        summary['clusters'] = {row['cluster_label']: row['cnt'] for row in cluster_data}
    except: summary['clusters'] = {}

    return summary

def call_deepseek_api(prompt):
    """
    步骤 2: 调用 DeepSeek API
    """
    if not API_KEY or "your-api-key" in API_KEY:
        return "⚠️ API Key 未配置，无法生成 AI 报告。"
        
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一位拥有10年经验的电商首席数据官(CDO)。你的任务是根据数据摘要，指出业务风险，并给出具体的运营建议。报告风格要犀利、简练。"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content']
        else:
            return f"❌ API 调用失败: {response.text}"
    except Exception as e:
        return f"❌ 网络请求异常: {e}"

def generate_dashboard_config(summary):
    """
    步骤 3: 生成自适应看板配置 (JSON)
    根据数据表现，决定前端页面的颜色、预警级别
    """
    gmv = summary.get('core', {}).get('gmv', 0)
    
    # 规则引擎
    if gmv < 5000:
        theme = "danger"   # 红色主题
        alert = "⚠️ 今日 GMV 严重低于预期，请检查系统或流量！"
    elif gmv < 10000:
        theme = "warning"  # 橙色主题
        alert = "今日 GMV 表现平淡，建议发起促销活动。"
    else:
        theme = "success"  # 绿色主题
        alert = "业务运行良好。"

    config = {
        "theme_color": "#ff4d4f" if theme == "danger" else "#faad14" if theme == "warning" else "#52c41a",
        "alert_message": alert,
        "show_confetti": True if theme == "success" else False, # 是否放烟花特效
        "charts_order": ["gmv", "funnel", "clusters"] # 可根据重要性调整图表顺序
    }
    return config

def main():
    if len(sys.argv) < 2:
        print("Usage: python ads_ai_report.py <YYYY-MM-DD>")
        sys.exit(1)
    
    do_date = sys.argv[1]
    print(f"=== 🤖 启动 AI 分析师: {do_date} ===")

    spark = SparkSession.builder.appName("AI_Report").enableHiveSupport().getOrCreate()
    
    # 1. 获取数据摘要
    data_summary = get_data_summary(spark, do_date)
    print("✅ 数据摘要提取完成")

    # 2. 构建 Prompt (Prompt Engineering)
    # 将 JSON 数据嵌入 Prompt，让 AI 理解
    prompt = f"""
    分析日期: {do_date}
    数据摘要 JSON:
    {json.dumps(data_summary, ensure_ascii=False)}

    请生成一份 Markdown 格式的日报，包含：
    1. **核心表现**: 一句话点评今日 GMV 和用户表现。
    2. **异常预警**: 如果转化率低于 5% 或 GMV 环比下降，请高亮警告。
    3. **策略建议**: 针对 {max(data_summary['clusters'], key=data_summary['clusters'].get) if data_summary['clusters'] else '用户'} 群体，给出一条具体的营销建议。
    """

    # 3. 调用 AI 生成文本报告
    print(" -> 正在思考 (Calling DeepSeek)...")
    ai_report = call_deepseek_api(prompt)
    
    # 4. 生成前端配置
    dashboard_conf = generate_dashboard_config(data_summary)

    # 5. 保存结果
    base_path = f"/opt/module/applog/export_data/{do_date}"
    os.makedirs(base_path, exist_ok=True)
    
    # 保存 Markdown 报告
    with open(f"{base_path}/ai_report.md", "w") as f:
        f.write(ai_report)
        
    # 保存前端配置 (JSON)
    with open(f"{base_path}/dashboard_config.json", "w") as f:
        json.dump(dashboard_conf, f, ensure_ascii=False, indent=2)

    print(f"✅ AI 分析完成！报告已生成: {base_path}/ai_report.md")
    print(f"✅ 看板配置已生成: {base_path}/dashboard_config.json")
    
    spark.stop()

if __name__ == '__main__':
    main()