#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复ETL问题并重新执行
"""

import paramiko
import sys
import io
import time

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SSH_CONFIG = {
    "host": "192.168.10.102",
    "port": 22,
    "username": "atguigu",
    "password": "000000"
}

REMOTE_PROJECT_ROOT = "/home/atguigu/graduation"
TEST_DATE = "2025-11-01"

def create_ssh():
    """创建SSH连接"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=15)
    return ssh

def run_cmd(ssh, cmd, show_output=True, timeout=300):
    """执行远程命令"""
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            lines = out.strip().split('\n')
            for line in lines[-30:]:  # 显示最后30行
                if line.strip():
                    print(f"      {line}")
        
        return exit_code, out, err
    except Exception as e:
        if show_output:
            print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def check_table_structure(ssh):
    """检查ODS表实际结构"""
    print("\n" + "="*70)
    print("  🔍 [诊断] 检查ODS表实际结构")
    print("="*70)
    
    cmd = f"""cd {REMOTE_PROJECT_ROOT} && spark-sql --master local[*] -e "
DESC gmall.ods_sku_info;
" 2>&1 | head -20"""
    
    exit_code, output, err = run_cmd(ssh, cmd, timeout=60)
    print("\n  ods_sku_info 表结构:")
    if output:
        print(output)
    else:
        print("  ⚠️  无法获取表结构，可能需要先创建表")

def fix_sync_data_script(ssh):
    """修复sync_data.sh脚本"""
    print("\n" + "="*70)
    print("  🔧 [修复] sync_data.sh脚本")
    print("="*70)
    
    script_content = """#!/bin/bash
DATE=$1
if [ -z "$DATE" ]; then
    DATE=$(date +%Y-%m-%d)
fi

# 你的 Spark 输出路径
SRC="/opt/module/applog/export_data/$DATE"
# 你的 Vue 前端数据路径
DEST="/home/atguigu/graduation/frontend/my-big-screen/public/data"

echo "正在从 $SRC 同步数据到前端..."

# 确保目标目录存在
mkdir -p $DEST

# 复制并重命名
# 注意：Spark 输出的是文件夹，里面有 part-xxx.csv，我们需要把它拷出来改名
cp $SRC/funnel/part-*.csv $DEST/funnel.csv 2>/dev/null || echo "⚠️ funnel.csv 不存在"
cp $SRC/rfm_stats/part-*.csv $DEST/rfm.csv 2>/dev/null || echo "⚠️ rfm.csv 不存在"
cp $SRC/trend_stats/part-*.csv $DEST/trend.csv 2>/dev/null || echo "⚠️ trend.csv 不存在"
cp $SRC/top_products/part-*.csv $DEST/top5.csv 2>/dev/null || echo "⚠️ top5.csv 不存在"
cp $SRC/traffic_deep/part-*.csv $DEST/deep.csv 2>/dev/null || echo "⚠️ deep.csv 不存在"
cp $SRC/clustering/part-*.csv $DEST/clustering.csv 2>/dev/null || echo "⚠️ clustering.csv 不存在"

# 同步AI报告和数据摘要
cp $SRC/ai_report.md $DEST/ai_report.md 2>/dev/null || echo "⚠️ ai_report.md 不存在"
cp $SRC/data_summary.json $DEST/data_summary.json 2>/dev/null || echo "⚠️ data_summary.json 不存在"

echo "✅ 数据同步完成！"
"""
    
    # 通过echo写入文件（避免引号转义问题）
    cmd = f"""cat > {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh << 'EOFFILE'
{script_content}
EOFFILE
chmod +x {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh
"""
    
    exit_code, output, err = run_cmd(ssh, cmd, timeout=10)
    
    if exit_code == 0:
        print("  ✅ sync_data.sh 脚本已修复")
    else:
        print(f"  ❌ 修复失败: {err}")

def main():
    print("="*70)
    print("  🔧 修复ETL问题")
    print("="*70)
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # 1. 检查表结构
        check_table_structure(ssh)
        
        # 2. 修复sync_data.sh
        fix_sync_data_script(ssh)
        
        print("\n" + "="*70)
        print("  ✅ 修复完成")
        print("="*70)
        print("\n💡 建议:")
        print("  1. 检查ODS表实际结构是否与定义匹配")
        print("  2. 如果表结构不匹配，需要重新创建表")
        print("  3. 或者修改SQL查询以匹配实际表结构")
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
