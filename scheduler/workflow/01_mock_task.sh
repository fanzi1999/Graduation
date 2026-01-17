#!/bin/bash
DT=$1
echo "[Task 01] 正在生成 $DT 的 Mock 数据..."
# 调用你的 Python 脚本
python3 /home/atguigu/graduation/data_generation/mock_full_data.py $DT
# 检查状态
if [ $? -eq 0 ]; then echo "✅ Mock 成功"; else echo "❌ Mock 失败"; exit 1; fi
