#!/bin/bash
DATE=$1
if [ -z "$DATE" ]; then
    DATE=$(date +%Y-%m-%d)
fi

SRC="/opt/module/applog/export_data/$DATE"
DEST="/home/atguigu/graduation/frontend/my-big-screen/public/data"

echo "=== 🚀 开始同步 $DATE 数据到前端 ==="
echo "📂 源目录: $SRC"
echo "📂 目标目录: $DEST"

mkdir -p $DEST

# 1. 同步 CSV 图表数据
echo " -> 同步图表数据..."
cp $SRC/funnel/part-*.csv $DEST/funnel.csv 2>/dev/null || echo "   ⚠️ funnel.csv 不存在"
cp $SRC/rfm_stats/part-*.csv $DEST/rfm.csv 2>/dev/null || echo "   ⚠️ rfm.csv 不存在"
cp $SRC/trend_stats/part-*.csv $DEST/trend.csv 2>/dev/null || echo "   ⚠️ trend.csv 不存在"
cp $SRC/top_products/part-*.csv $DEST/top5.csv 2>/dev/null || echo "   ⚠️ top5.csv 不存在"
cp $SRC/traffic_deep/part-*.csv $DEST/deep.csv 2>/dev/null || echo "   ⚠️ deep.csv 不存在"
cp $SRC/clustering/part-*.csv $DEST/clustering.csv 2>/dev/null || echo "   ⚠️ clustering.csv 不存在"
cp $SRC/retention/part-*.csv $DEST/retention.csv 2>/dev/null || echo "   ⚠️ retention.csv 不存在"
cp $SRC/details/part-*.csv $DEST/details.csv 2>/dev/null || echo "   ⚠️ details.csv 不存在"

# 2. 同步商品详情JSON文件
echo " -> 同步商品详情数据..."
cp $SRC/products_detail.json $DEST/products_detail.json 2>/dev/null || echo "   ⚠️ products_detail.json 不存在"

# 3. 同步 AI 报告相关文件
echo " -> 同步 AI 智能分析数据..."
cp $SRC/ai_report.md $DEST/ai_report.md 2>/dev/null || echo "   ⚠️ ai_report.md 不存在"

# 4. 同步看板配置 (替代了旧的 data_summary)
cp $SRC/dashboard_config.json $DEST/dashboard_config.json 2>/dev/null || echo "   ⚠️ dashboard_config.json 不存在 (前端变色需要此文件)"

# 4. 删除不再需要的旧文件同步指令
# cp $SRC/data_summary.json $DEST/data_summary.json ... (这一行已删除)

echo "✅ 数据同步完成！请刷新前端页面查看效果。"