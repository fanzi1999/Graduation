#!/bin/bash

# ================= 配置区域 =================
# 设定生成数据的起止日期
start_date="2025-11-01"
end_date="2025-11-30"

# 定义数据生成的临时目录 (必须和 Python 里的 OUTPUT_DIR 一致)
MOCK_CACHE="/opt/module/applog/mock_cache"

# 定义数据最终归档的仓库目录
WAREHOUSE_DIR="/opt/module/applog/data_warehouse"
# ===========================================

current_date="$start_date"

# 1. 确保目录存在
mkdir -p "$WAREHOUSE_DIR"

echo "=== 开始生成 11月全月数据 ==="
echo "代码位置: $(pwd)"
echo "数据存储: $WAREHOUSE_DIR"

while [ "$current_date" != $(date -d "$end_date + 1 day" +%Y-%m-%d) ]; do
    echo "--------------------------------"
    echo "正在生成 $current_date 的数据..."
    
    # 2. 运行 Python 脚本
    # Python 会自动把 csv 生成到 /opt/module/applog/mock_cache 下
    python3 data_generation/mock_full_data.py "$current_date"
    
    # 3. 检查是否生成成功
    if [ ! -d "$MOCK_CACHE" ]; then
        echo "❌ 错误：找不到临时目录 $MOCK_CACHE，请检查 Python 脚本配置。"
        exit 1
    fi

    # 4. 准备当天的归档目录
    day_dir="$WAREHOUSE_DIR/$current_date"
    mkdir -p "$day_dir"
    
    # 5. 搬运数据 (从 Cache 搬到 Warehouse)
    # 为什么不直接生成到 Warehouse？为了防止 Python 脚本如果报错产生脏数据，搬运过程更可控
    
    if [ -f "$MOCK_CACHE/order_info.csv" ]; then
        mv "$MOCK_CACHE/order_info.csv" "$day_dir/"
    fi
    
    if [ -f "$MOCK_CACHE/order_detail.csv" ]; then
        mv "$MOCK_CACHE/order_detail.csv" "$day_dir/"
    fi
    
    # 移动日志
    mv "$MOCK_CACHE"/app-*.log "$day_dir/" 2>/dev/null
    
    echo "✅ $current_date 数据已归档至: $day_dir"

    # 日期 +1
    current_date=$(date -d "$current_date + 1 day" +%Y-%m-%d)
    sleep 0.5
done

# 6. 处理维度表 (只保留最新的一份)
echo "正在归档维度表..."
if [ -f "$MOCK_CACHE/user_info.csv" ]; then
    mv "$MOCK_CACHE/user_info.csv" "$WAREHOUSE_DIR/"
fi

if [ -f "$MOCK_CACHE/sku_info.csv" ]; then
    mv "$MOCK_CACHE/sku_info.csv" "$WAREHOUSE_DIR/"
fi

# 7. 清理临时目录 (打扫战场)
rm -rf "$MOCK_CACHE"

echo "=== 🎉 所有数据生成完毕！请去这里查看: $WAREHOUSE_DIR ==="