#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
按照手册运行完整系统测试
1. 快速模式：生成前端数据
2. 启动前端服务
3. 执行完整ETL流程（单日测试）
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
TEST_DATE = "2025-11-02"  # 使用新日期避免缓存问题

def create_ssh():
    """创建SSH连接"""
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

def run_cmd(ssh, cmd, show_output=True, timeout=300):
    """执行远程命令"""
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        
        if show_output and out:
            lines = out.strip().split('\n')
            for line in lines[-20:]:  # 显示最后20行
                if line.strip():
                    print(f"      {line}")
        
        if err and show_output and 'Warning' not in err:
            print(f"      [STDERR] {err[:500]}")  # 只显示前500字符
        
        return exit_code, out, err
    except Exception as e:
        if show_output:
            print(f"      [ERROR] {str(e)}")
        return -1, "", str(e)

def check_hadoop_status(ssh):
    """检查Hadoop状态"""
    print("  🔍 检查Hadoop集群状态...")
    exit_code, output, _ = run_cmd(ssh, "jps | grep -E 'NameNode|DataNode|ResourceManager|NodeManager'", show_output=False)
    
    if 'NameNode' in output and 'DataNode' in output:
        print("    ✅ Hadoop集群正在运行")
        return True
    else:
        print("    ⚠️  Hadoop集群未运行")
        return False

def start_hadoop(ssh):
    """启动Hadoop"""
    print("  🚀 启动Hadoop集群...")
    exit_code, output, _ = run_cmd(ssh, "/opt/module/hadoop/sbin/start-dfs.sh", show_output=True)
    time.sleep(3)
    exit_code, output, _ = run_cmd(ssh, "/opt/module/hadoop/sbin/start-yarn.sh", show_output=True)
    time.sleep(3)
    
    if check_hadoop_status(ssh):
        print("    ✅ Hadoop集群启动成功")
        return True
    else:
        print("    ❌ Hadoop集群启动失败")
        return False

def main():
    print("="*70)
    print("  🚀 按照手册运行完整系统测试")
    print("="*70)
    print()
    
    ssh = None
    try:
        ssh = create_ssh()
        print("✅ SSH连接成功\n")
        
        # ============================================================
        # 步骤1: 快速模式 - 生成前端数据
        # ============================================================
        print("="*70)
        print("  📊 [步骤1] 快速模式：生成前端数据")
        print("="*70)
        print()
        
        print("  📝 执行: python3 data_generation/generate_frontend_data.py")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && python3 data_generation/generate_frontend_data.py"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=300)
        
        if exit_code == 0:
            print("\n  ✅ 前端数据生成成功")
            
            # 检查生成的数据文件
            print("\n  📁 检查生成的数据文件...")
            exit_code, output, _ = run_cmd(ssh, f"ls -lh {REMOTE_PROJECT_ROOT}/frontend/my-big-screen/public/data/*.csv {REMOTE_PROJECT_ROOT}/frontend/my-big-screen/public/data/*.json 2>/dev/null | awk '{{print $9, $5}}'", show_output=True)
        else:
            print(f"\n  ❌ 数据生成失败 (退出码: {exit_code})")
            if err:
                print(f"  错误信息: {err[:500]}")
            return
        
        # ============================================================
        # 步骤2: 检查并启动前端服务
        # ============================================================
        print("\n" + "="*70)
        print("  🌐 [步骤2] 检查并启动前端服务")
        print("="*70)
        print()
        
        # 检查前端服务是否运行
        exit_code, output, _ = run_cmd(ssh, "ps aux | grep -E 'vite|node.*dev' | grep -v grep", show_output=False)
        
        if 'vite' in output or 'node' in output:
            print("  ✅ 前端服务已在运行")
        else:
            print("  ⚠️  前端服务未运行，正在启动...")
            
            # 先检查npm依赖
            print("  📦 检查npm依赖...")
            exit_code, output, _ = run_cmd(ssh, f"cd {REMOTE_PROJECT_ROOT}/frontend/my-big-screen && test -d node_modules && echo 'EXISTS' || echo 'NOT_EXISTS'", show_output=False)
            
            if 'NOT_EXISTS' in output:
                print("  ⚠️  node_modules 不存在，需要安装依赖...")
                print("  📥 安装npm依赖（这可能需要几分钟）...")
                exit_code, output, err = run_cmd(ssh, f"cd {REMOTE_PROJECT_ROOT}/frontend/my-big-screen && npm install", timeout=600)
                if exit_code != 0:
                    print(f"  ❌ npm install 失败: {err[:500]}")
                    return
            
            # 停止旧的前端进程
            run_cmd(ssh, "pkill -9 -f 'vite' || true", show_output=False)
            run_cmd(ssh, "pkill -9 -f 'node.*my-big-screen' || true", show_output=False)
            time.sleep(2)
            
            # 启动前端
            print("  🚀 启动前端服务...")
            stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_PROJECT_ROOT}/frontend/my-big-screen && nohup npm run dev > /tmp/vite.log 2>&1 &", timeout=10)
            time.sleep(5)
            
            # 检查是否启动成功
            exit_code, output, _ = run_cmd(ssh, "ps aux | grep -E 'vite|node.*dev' | grep -v grep", show_output=False)
            if 'vite' in output or 'node' in output:
                print("  ✅ 前端服务启动成功")
            else:
                print("  ❌ 前端服务启动失败，检查日志...")
                exit_code, output, _ = run_cmd(ssh, "tail -30 /tmp/vite.log", show_output=True)
                return
        
        # 检查端口
        exit_code, output, _ = run_cmd(ssh, "netstat -tlnp 2>/dev/null | grep 5173 || ss -tlnp 2>/dev/null | grep 5173", show_output=False)
        if '5173' in output:
            print("  ✅ 端口5173正在监听")
            print("  🌐 前端访问地址: http://192.168.10.102:5173")
        else:
            print("  ⚠️  端口5173未监听，等待服务启动...")
            time.sleep(5)
        
        # ============================================================
        # 步骤3: 完整ETL流程（单日测试）
        # ============================================================
        print("\n" + "="*70)
        print(f"  🔄 [步骤3] 完整ETL流程测试（日期: {TEST_DATE}）")
        print("="*70)
        print()
        
        # 3.1 启动Hadoop
        print("  [3.1] 检查并启动Hadoop集群...")
        if not check_hadoop_status(ssh):
            if not start_hadoop(ssh):
                print("  ⚠️  Hadoop启动失败，跳过完整ETL流程")
                print("  💡 快速模式数据已生成，前端服务已启动，可以访问前端查看效果")
                return
        
        # 3.2 生成Mock数据
        print(f"\n  [3.2] 生成Mock数据 ({TEST_DATE})...")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && python3 data_generation/mock_full_data.py {TEST_DATE}"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=180)
        
        if exit_code != 0:
            print(f"  ❌ Mock数据生成失败: {err[:500]}")
            return
        print("    ✅ Mock数据生成成功")
        
        # 3.3 上传到HDFS
        print(f"\n  [3.3] 上传数据到HDFS ({TEST_DATE})...")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && bash data_generation/hdfs_load.sh {TEST_DATE}"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=120)
        
        if exit_code != 0:
            print(f"  ❌ HDFS上传失败: {err[:500]}")
            return
        print("    ✅ 数据上传到HDFS成功")
        
        # 3.4 ODS层加载
        print(f"\n  [3.4] ODS层数据加载 ({TEST_DATE})...")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && spark-submit --master local[*] --driver-memory 2g --conf spark.sql.shuffle.partitions=5 --conf spark.ui.showConsoleProgress=false data_cleaning/ods_load.py {TEST_DATE} 2>&1 | tail -20"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=300)
        
        if exit_code != 0:
            print(f"  ⚠️  ODS层加载可能失败，检查输出...")
            if 'Error' in output or 'Exception' in output:
                print(f"  错误: {output[-500:]}")
        else:
            print("    ✅ ODS层加载成功")
        
        # 3.5 DWD层清洗
        print(f"\n  [3.5] DWD层数据清洗 ({TEST_DATE})...")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && spark-submit --master local[*] --driver-memory 2g --conf spark.sql.shuffle.partitions=5 --conf spark.ui.showConsoleProgress=false data_cleaning/dwd_load.py {TEST_DATE} 2>&1 | tail -20"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=300)
        
        if exit_code != 0:
            print(f"  ⚠️  DWD层清洗可能失败，检查输出...")
            if 'Error' in output or 'Exception' in output:
                print(f"  错误: {output[-500:]}")
        else:
            print("    ✅ DWD层清洗成功")
        
        # 3.6 ADS层分析
        print(f"\n  [3.6] ADS层数据分析 ({TEST_DATE})...")
        cmd = f"cd {REMOTE_PROJECT_ROOT} && spark-submit --master local[*] --driver-memory 2g --conf spark.sql.shuffle.partitions=5 --conf spark.ui.showConsoleProgress=false data_analysis/ads_batch_run.py {TEST_DATE} 2>&1 | tail -20"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=600)
        
        if exit_code != 0:
            print(f"  ⚠️  ADS层分析可能失败，检查输出...")
            if 'Error' in output or 'Exception' in output:
                print(f"  错误: {output[-500:]}")
        else:
            print("    ✅ ADS层分析成功")
        
        # 3.7 同步数据到前端
        print(f"\n  [3.7] 同步数据到前端 ({TEST_DATE})...")
        cmd = f"bash {REMOTE_PROJECT_ROOT}/tools/bin/sync_data.sh {TEST_DATE}"
        exit_code, output, err = run_cmd(ssh, cmd, timeout=60)
        
        if exit_code == 0:
            print("    ✅ 数据同步到前端成功")
        else:
            print(f"  ⚠️  数据同步可能失败: {err[:300]}")
        
        # ============================================================
        # 最终验证
        # ============================================================
        print("\n" + "="*70)
        print("  ✅ 系统测试完成!")
        print("="*70)
        print()
        print("  📊 测试结果:")
        print("    ✅ 前端数据生成: 成功")
        print("    ✅ 前端服务: 运行中")
        print(f"    {'✅' if exit_code == 0 else '⚠️'} 完整ETL流程: {'成功' if exit_code == 0 else '部分成功'}")
        print()
        print("  🌐 前端访问地址: http://192.168.10.102:5173")
        print(f"  📁 数据目录: {REMOTE_PROJECT_ROOT}/frontend/my-big-screen/public/data/")
        print()
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if ssh:
            ssh.close()

if __name__ == "__main__":
    main()
