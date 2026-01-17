#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通过SSH在虚拟机上安装npm依赖
功能：在Windows上执行此脚本，自动在虚拟机上前端目录安装npm依赖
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

REMOTE_DIR = "/home/atguigu/graduation/frontend/my-big-screen"

def create_ssh():
    """创建SSH连接"""
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(
        hostname=SSH_CONFIG["host"],
        port=SSH_CONFIG["port"],
        username=SSH_CONFIG["username"],
        password=SSH_CONFIG["password"],
        timeout=30
    )
    return ssh

def run_cmd(ssh, cmd, timeout=300):
    """执行远程命令"""
    print(f"  >>> {cmd}")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        
        # 实时输出
        for line in iter(stdout.readline, ""):
            if line:
                print(f"      {line.rstrip()}")
        
        err = stderr.read().decode('utf-8', errors='ignore')
        if err and exit_code != 0:
            print(f"  ❌ 错误: {err}")
        
        return exit_code == 0
    except Exception as e:
        print(f"  ❌ 执行失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 70)
    print("  在虚拟机上安装npm依赖")
    print(f"  目标: {SSH_CONFIG['username']}@{SSH_CONFIG['host']}:{REMOTE_DIR}")
    print("=" * 70)
    
    try:
        # 创建SSH连接
        print("\n🔗 正在连接SSH服务器...")
        ssh = create_ssh()
        print("  ✅ SSH连接成功")
        
        # 检查Node.js是否安装
        print("\n📦 检查Node.js环境...")
        if not run_cmd(ssh, "node --version"):
            print("  ⚠️  Node.js未安装，请先安装Node.js")
            ssh.close()
            return
        
        # 检查npm是否安装
        if not run_cmd(ssh, "npm --version"):
            print("  ⚠️  npm未安装，请先安装npm")
            ssh.close()
            return
        
        # 进入前端目录
        print(f"\n📁 进入前端目录: {REMOTE_DIR}")
        if not run_cmd(ssh, f"cd {REMOTE_DIR} && pwd"):
            print(f"  ❌ 目录不存在: {REMOTE_DIR}")
            ssh.close()
            return
        
        # 检查package.json是否存在
        print("\n📄 检查package.json...")
        if not run_cmd(ssh, f"test -f {REMOTE_DIR}/package.json && echo '存在' || echo '不存在'"):
            print("  ❌ package.json不存在")
            ssh.close()
            return
        
        # 安装npm依赖
        print("\n📦 正在安装npm依赖...")
        print("  （这可能需要几分钟，请耐心等待）")
        
        cmd = f"cd {REMOTE_DIR} && npm install"
        success = run_cmd(ssh, cmd, timeout=600)
        
        if success:
            print("\n✅ npm依赖安装完成！")
        else:
            print("\n❌ npm依赖安装失败，请检查错误信息")
        
        ssh.close()
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
