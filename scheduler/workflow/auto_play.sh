#!/bin/bash
# 设定播放范围
START="2025-11-10"
END="2025-11-18"

echo "🎬 开始循环播放演示 ($START ~ $END)"

while true; do
    current="$START"
    end_ts=$(date -d "$END" +%s)

    while [ $(date -d "$current" +%s) -le $end_ts ]; do
        echo "📺 正在展示: $current"

        # 🔥 只做搬运，不重新计算 (秒级切换)
        /home/atguigu/graduation/tools/bin/sync_data.sh $current

        # 停留 5 秒给老师看
        sleep 5

        current=$(date -d "$current + 1 day" +%Y-%m-%d)
    done
    echo "🔄 一轮结束，重新开始..."
done
