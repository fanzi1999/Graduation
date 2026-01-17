#!/bin/bash
DT=$1
echo "[Task 05] 同步数据到前端 ($DT)..."

/home/atguigu/graduation/tools/bin/sync_data.sh $DT

if [ $? -eq 0 ]; then echo "✅ 前端同步成功"; else echo "❌ 前端同步失败"; exit 1; fi
