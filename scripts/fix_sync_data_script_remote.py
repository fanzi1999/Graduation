#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
远程修复sync_data.sh脚本
"""

import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SSH_CONFIG = {
    "host": "192.168.10.102",
    "port": 22,
    "username": "atguigu",
    "password": "000000"
}

REMOTE_PROJECT_ROOT = "/home/atguigu/graduation"

def create_ssh():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=15)
    return ssh

def main():
    print("🔧 远程修复sync_data.sh脚本...")
    
    ssh = None
    try:
        ssh = create_ssh()
        
        script_content = """#!/bin/bash
DATE=$1
if [ -z "$DATE" ]; then
    DATE=$(date +%Y-%m-%d)
fi

SRC="/opt/module/applog/export_data/$DATE"
DEST="/home/atguigu/graduation/frontend/my-big-screen/public/data"

echo "正在从 $SRC 同步数据到前端..."

mkdir -p $DEST

cp $SRC/funnel/part-*.csv $DEST/funnel.csv 2>/dev/null || echo "⚠️ funnel.csv 不存在"
cp $SRC/rfm_stats/part-*.csv $DEST/rfm.csv 2>/dev/null || echo "⚠️ rfm.csv 不存在"
cp $SRC/trend_stats/part-*.csv $DEST/trend.csv 2>/dev/null || echo "⚠️ trend.csv 不存在"
cp $SRC/top_products/part-*.csv $DEST/top5.csv 2>/dev/null || echo "⚠️ top5.csv 不存在"
cp $SRC/traffic_deep/part-*.csv $DEST/deep.csv 2>/dev/null || echo "⚠️ deep.csv 不存在"
cp $SRC/clustering/part-*.csv $DEST/clustering.csv 2>/dev/null || echo "⚠️ clustering.csv 不存在"

cp $SRC/ai_report.md $DEST/ai_report.md 2>/dev/null || echo "⚠️ ai_report.md 不存在"
cp $SRC/data_summary.json $DEST/data_summary.json 2>/dev/null || echo "⚠️ data_summary.json 不存在"

echo "✅ 数据同步完成！"
"""
        
        # 使用cat和heredoc写入文件
        cmd = f"""cat > {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh << 'EOFMARKER'
{script_content}
EOFMARKER
chmod +x {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh
bash -n {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh && echo 'SYNTAX_OK' || echo 'SYNTAX_ERROR'
"""
        
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=10)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        print(f"输出: {out}")
        if err:
            print(f"错误: {err}")
        
        if 'SYNTAX_OK' in out:
            print("✅ sync_data.sh 脚本已修复，语法正确")
        else:
            print("❌ 仍有语法错误")
            # 检查文件内容
            stdin, stdout, stderr = ssh.exec_command(f"cat -A {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh | tail -5", timeout=5)
            content = stdout.read().decode('utf-8', errors='ignore')
            print(f"文件末尾内容: {repr(content)}")
        
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
