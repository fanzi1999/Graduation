#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整系统启动脚本
检查并启动Hadoop -> 生成数据 -> 启动前端大屏
"""

import paramiko
import sys
import io
import time
import json
import os
from datetime import datetime

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 导入数据生成函数
# 获取项目根目录（向上两级：tools -> 项目根）
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "data_generation"))
import generate_frontend_data as gfd

# 设置 generate_frontend_data 的输出目录为绝对路径
gfd.OUTPUT_DIR = os.path.join(project_root, "frontend/my-big-screen/public/data")
if not os.path.exists(gfd.OUTPUT_DIR):
    os.makedirs(gfd.OUTPUT_DIR)

SSH_CONFIG = {
    "host": "192.168.10.102",
    "port": 22,
    "username": "atguigu",
    "password": "000000"
}

def create_ssh():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    for attempt in range(3):
        try:
            ssh.connect(hostname=SSH_CONFIG["host"], port=SSH_CONFIG["port"], 
                        username=SSH_CONFIG["username"], password=SSH_CONFIG["password"], timeout=15)
            return ssh
        except Exception as e:
            if attempt < 2:
                print(f"    连接尝试 {attempt+1}/3 失败，重试...")
                time.sleep(2)
            else:
                raise Exception(f"SSH连接失败: {e}")

def run_cmd(ssh, cmd, timeout=60, show_output=True):
    """执行远程命令"""
    if show_output:
        print(f"  >>> {cmd[:70]}...")
    
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            lines = out.strip().split('\n')
            for line in lines[-3:]:
                if line.strip():
                    print(f"      {line}")
        
        return exit_code, out
    except Exception as e:
        print(f"      [ERROR] {str(e)}")
        return -1, ""

def check_hadoop(ssh):
    """检查Hadoop服务状态"""
    print("\n[Step 1] 检查Hadoop服务状态...")
    
    exit_code, output = run_cmd(ssh, "jps", show_output=False)
    
    has_namenode = 'NameNode' in output
    has_datanode = 'DataNode' in output
    has_resourcemanager = 'ResourceManager' in output
    
    if has_namenode and has_datanode and has_resourcemanager:
        print("  ✅ Hadoop服务已在运行")
        return True
    else:
        print("  ⚠️ Hadoop服务未完全启动")
        print(f"    NameNode: {'✅' if has_namenode else '❌'}")
        print(f"    DataNode: {'✅' if has_datanode else '❌'}")
        print(f"    ResourceManager: {'✅' if has_resourcemanager else '❌'}")
        return False

def start_hadoop(ssh):
    """启动Hadoop服务"""
    print("\n[Step 2] 启动Hadoop服务...")
    
    # 启动HDFS
    print("  启动HDFS...")
    run_cmd(ssh, "/opt/module/hadoop/sbin/start-dfs.sh", timeout=30)
    time.sleep(5)
    
    # 启动Yarn
    print("  启动Yarn...")
    run_cmd(ssh, "/opt/module/hadoop/sbin/start-yarn.sh", timeout=30)
    time.sleep(5)
    
    # 验证
    print("  验证服务状态...")
    exit_code, output = run_cmd(ssh, "jps")
    
    if 'NameNode' in output and 'DataNode' in output:
        print("  ✅ Hadoop服务启动成功")
        return True
    else:
        print("  ⚠️ Hadoop服务可能未完全启动，但继续执行...")
        return False

def check_hdfs(ssh):
    """检查HDFS是否可访问"""
    print("\n[Step 3] 检查HDFS可访问性...")
    
    exit_code, output = run_cmd(ssh, "hdfs dfs -ls /", timeout=30, show_output=False)
    
    if exit_code == 0:
        print("  ✅ HDFS可正常访问")
        return True
    else:
        print("  ⚠️ HDFS访问异常，但继续执行...")
        return False

def generate_data(ssh):
    """生成前端数据（使用generate_frontend_data.py的逻辑）"""
    print("\n[Step 4] 生成前端数据...")
    
    # 本地输出目录（已在上方设置为绝对路径）
    local_data_dir = gfd.OUTPUT_DIR  # "frontend/my-big-screen/public/data" (绝对路径)
    remote_data_dir = "/home/atguigu/graduation/frontend/my-big-screen/public/data"
    
    # 确保本地目录存在
    if not os.path.exists(local_data_dir):
        os.makedirs(local_data_dir)
        print(f"  创建本地目录: {local_data_dir}")
    
    print("  -> 在本地生成数据文件...")
    start_date = datetime(2025, 11, 1)
    
    # 调用generate_frontend_data.py的函数生成数据
    print("    生成基础数据...")
    products = gfd.generate_products()
    users = gfd.generate_users()
    orders = gfd.generate_orders(products, users, start_date)
    
    print(f"    ✅ 基础数据生成完成: 商品{len(products)}, 用户{len(users)}, 订单{len(orders)}")
    
    # 生成CSV文件
    print("    生成CSV文件...")
    gfd.generate_trend_csv(orders)
    gfd.generate_funnel_csv()
    gfd.generate_rfm_csv(users, orders)
    gfd.generate_top_products_csv(products, orders)
    gfd.generate_products_detail_json(products, orders)
    gfd.generate_clustering_csv(users)
    gfd.generate_deep_csv()
    gfd.generate_ai_report(orders, users, products)
    
    print("    ✅ 本地数据文件生成完成")
    
    # 通过SFTP上传到虚拟机
    print(f"  -> 上传数据文件到虚拟机 ({remote_data_dir})...")
    
    # 使用SSH命令创建远程目录（支持递归创建）
    run_cmd(ssh, f"mkdir -p {remote_data_dir}", show_output=False)
    
    sftp = ssh.open_sftp()
    
    # 上传所有生成的文件
    uploaded_count = 0
    if os.path.exists(local_data_dir):
        for filename in os.listdir(local_data_dir):
            if filename.endswith(('.csv', '.json', '.md')):
                local_path = os.path.join(local_data_dir, filename)
                remote_path = f"{remote_data_dir}/{filename}"
                
                try:
                    sftp.put(local_path, remote_path)
                    file_size = os.path.getsize(local_path)
                    print(f"      ✅ {filename} ({file_size/1024:.1f} KB)")
                    uploaded_count += 1
                except Exception as e:
                    print(f"      ❌ {filename} 上传失败: {e}")
    else:
        print(f"      ❌ 错误: 本地目录不存在 {local_data_dir}")
    
    sftp.close()
    print(f"  ✅ 数据文件已上传到虚拟机 (共 {uploaded_count} 个文件)")

def start_frontend(ssh):
    """启动前端服务"""
    print("\n[Step 5] 启动前端大屏服务...")
    
    # 检查是否已有进程
    exit_code, output = run_cmd(ssh, "ps aux | grep -E 'vite|node.*dev' | grep -v grep", show_output=False)
    
    if 'vite' in output or 'node' in output:
        print("  ⚠️ 前端服务已在运行，先停止旧进程...")
        run_cmd(ssh, "pkill -9 -f 'vite' || true", show_output=False)
        run_cmd(ssh, "pkill -9 -f 'node.*my-big-screen' || true", show_output=False)
        time.sleep(2)
    
    # 启动前端
    print("  启动Vite开发服务器...")
    ssh.exec_command("cd /home/atguigu/graduation/frontend/my-big-screen && nohup npm run dev > /tmp/vite.log 2>&1 &")
    
    print("  等待服务启动 (8秒)...")
    time.sleep(8)
    
    # 验证
    exit_code, output = run_cmd(ssh, "ps aux | grep -E 'vite' | grep -v grep", show_output=False)
    
    if 'vite' in output:
        print("  ✅ 前端服务已启动")
        
        # 检查端口
        exit_code, port_output = run_cmd(ssh, "netstat -tlnp 2>/dev/null | grep 5173 || ss -tlnp 2>/dev/null | grep 5173", show_output=False)
        if '5173' in port_output:
            print("  ✅ 端口5173正在监听")
        else:
            print("  ⚠️ 端口5173可能未监听，请检查日志")
        
        # 显示日志
        print("\n  查看启动日志:")
        run_cmd(ssh, "tail -10 /tmp/vite.log")
        
        return True
    else:
        print("  ❌ 前端服务启动失败，查看日志:")
        run_cmd(ssh, "tail -20 /tmp/vite.log")
        return False

def verify_system(ssh):
    """验证系统完整性"""
    print("\n[Step 6] 验证系统完整性...")
    
    checks = []
    
    # 检查数据文件
    print("  检查数据文件...")
    exit_code, output = run_cmd(ssh, "ls -lh /home/atguigu/graduation/frontend/my-big-screen/public/data/", show_output=False)
    required_files = ['trend.csv', 'funnel.csv', 'rfm.csv', 'top5.csv', 'clustering.csv', 'deep.csv', 'products_detail.json']
    for f in required_files:
        if f in output:
            checks.append(f"✅ {f}")
        else:
            checks.append(f"❌ {f} 缺失")
    
    for check in checks:
        print(f"    {check}")
    
    # 检查前端服务
    print("\n  检查前端服务...")
    exit_code, output = run_cmd(ssh, "ps aux | grep vite | grep -v grep", show_output=False)
    if 'vite' in output:
        print("    ✅ 前端服务运行中")
    else:
        print("    ❌ 前端服务未运行")
    
    return len([c for c in checks if '✅' in c]) == len(required_files)

def main():
    print("="*70)
    print("  🚀 完整系统启动脚本")
    print("  功能: 检查Hadoop -> 生成数据 -> 启动前端大屏")
    print("="*70)
    
    try:
        ssh = create_ssh()
        print("\n[OK] SSH连接成功\n")
        
        # 1. 检查并启动Hadoop
        if not check_hadoop(ssh):
            start_hadoop(ssh)
        check_hdfs(ssh)
        
        # 2. 生成数据
        generate_data(ssh)
        
        # 3. 启动前端
        start_frontend(ssh)
        
        # 4. 验证
        verify_system(ssh)
        
        print("\n" + "="*70)
        print("  ✅ 系统启动完成!")
        print("  📊 前端大屏地址: http://192.168.10.102:5173")
        print("  📁 数据目录: /home/atguigu/graduation/frontend/my-big-screen/public/data/")
        print("="*70)
        
        ssh.close()
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

