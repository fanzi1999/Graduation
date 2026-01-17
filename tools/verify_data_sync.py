#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据同步验证脚本
功能：验证虚拟机上的CSV和JSON文件格式是否正确
"""

import paramiko
import csv
import json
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

# 文件路径配置
REMOTE_BASE = "/home/atguigu/graduation/frontend/my-big-screen/public/data"
CSV_FILE = f"{REMOTE_BASE}/top5.csv"
JSON_FILE = f"{REMOTE_BASE}/products_detail.json"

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

def verify_csv_format(ssh, file_path):
    """验证CSV文件格式"""
    print(f"\n📋 检查CSV文件: {file_path}")
    
    try:
        # 读取文件内容
        stdin, stdout, stderr = ssh.exec_command(f"cat {file_path}")
        csv_content = stdout.read().decode('utf-8', errors='ignore')
        
        if not csv_content.strip():
            print("  ❌ 文件为空")
            return False, "文件为空"
        
        # 解析CSV
        lines = csv_content.strip().split('\n')
        if len(lines) < 2:
            print("  ❌ CSV文件格式错误: 至少需要表头和数据行")
            return False, "文件行数不足"
        
        # 检查表头
        reader = csv.DictReader(io.StringIO(csv_content))
        required_fields = ['sku_id', 'sku_name', 'category', 'sales_num', 'sales_amount']
        actual_fields = reader.fieldnames or []
        
        missing_fields = set(required_fields) - set(actual_fields)
        if missing_fields:
            print(f"  ❌ 缺少必需字段: {missing_fields}")
            print(f"  当前字段: {actual_fields}")
            return False, f"缺少字段: {missing_fields}"
        
        print(f"  ✅ 表头格式正确: {actual_fields}")
        
        # 检查数据行
        data_rows = list(reader)
        if len(data_rows) == 0:
            print("  ⚠️  没有数据行")
            return True, "格式正确但无数据"
        
        print(f"  ✅ 数据行数: {len(data_rows)}")
        
        # 检查第一行数据的category字段
        first_row = data_rows[0]
        category = first_row.get('category', '').strip()
        
        if not category:
            print(f"  ⚠️  第一行的category字段为空")
        elif category.isdigit():
            print(f"  ❌ category字段是数字 '{category}', 应该是类别名称（如'数码3C'）")
            print(f"  这说明CSV文件可能是旧版本，需要重新生成")
            return False, f"category字段格式错误: {category}"
        else:
            print(f"  ✅ category字段格式正确: '{category}'")
        
        # 显示前3行数据示例
        print(f"\n  前3行数据示例:")
        for i, row in enumerate(data_rows[:3], 1):
            print(f"    {i}. sku_id={row.get('sku_id')}, name={row.get('sku_name')[:20]}..., "
                  f"category={row.get('category')}, sales_num={row.get('sales_num')}")
        
        return True, "格式正确"
        
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        return False, str(e)

def verify_json_format(ssh, file_path):
    """验证JSON文件格式"""
    print(f"\n📋 检查JSON文件: {file_path}")
    
    try:
        # 读取文件内容
        stdin, stdout, stderr = ssh.exec_command(f"cat {file_path}")
        json_content = stdout.read().decode('utf-8', errors='ignore')
        
        if not json_content.strip():
            print("  ❌ 文件为空")
            return False, "文件为空"
        
        # 解析JSON
        try:
            data = json.loads(json_content)
        except json.JSONDecodeError as e:
            print(f"  ❌ JSON格式错误: {e}")
            return False, f"JSON格式错误: {e}"
        
        if not isinstance(data, dict):
            print(f"  ❌ JSON根对象应该是字典，当前是: {type(data)}")
            return False, "JSON格式错误"
        
        print(f"  ✅ JSON格式正确")
        print(f"  ✅ 商品总数: {len(data)}")
        
        # 检查第一个商品的字段
        if len(data) > 0:
            first_sku_id = list(data.keys())[0]
            first_product = data[first_sku_id]
            required_fields = ['sku_id', 'sku_name', 'category', 'price', 'sales_count', 'sales_amount']
            missing_fields = set(required_fields) - set(first_product.keys())
            
            if missing_fields:
                print(f"  ⚠️  商品对象缺少字段: {missing_fields}")
            else:
                print(f"  ✅ 商品对象字段完整")
            
            # 检查category字段
            category = first_product.get('category', '')
            if category and not category.isdigit():
                print(f"  ✅ category字段格式正确: '{category}'")
            elif category.isdigit():
                print(f"  ⚠️  category字段是数字: '{category}'")
            else:
                print(f"  ⚠️  category字段为空")
        
        return True, "格式正确"
        
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        return False, str(e)

def check_file_exists(ssh, file_path):
    """检查文件是否存在"""
    stdin, stdout, stderr = ssh.exec_command(f"test -f {file_path} && echo 'exists' || echo 'not_exists'")
    result = stdout.read().decode('utf-8', errors='ignore').strip()
    return result == 'exists'

def main():
    """主函数"""
    print("=" * 70)
    print("  数据同步验证脚本")
    print(f"  目标服务器: {SSH_CONFIG['username']}@{SSH_CONFIG['host']}")
    print("=" * 70)
    
    try:
        # 创建SSH连接
        print("\n🔗 正在连接SSH服务器...")
        ssh = create_ssh()
        print("  ✅ SSH连接成功")
        
        # 检查文件是否存在
        print(f"\n📁 检查文件是否存在...")
        csv_exists = check_file_exists(ssh, CSV_FILE)
        json_exists = check_file_exists(ssh, JSON_FILE)
        
        if not csv_exists:
            print(f"  ❌ CSV文件不存在: {CSV_FILE}")
            print("  💡 提示: 需要运行 python data_generation/generate_frontend_data.py 生成数据")
        else:
            print(f"  ✅ CSV文件存在: {CSV_FILE}")
            csv_ok, csv_msg = verify_csv_format(ssh, CSV_FILE)
        
        if not json_exists:
            print(f"  ❌ JSON文件不存在: {JSON_FILE}")
            print("  💡 提示: 需要运行 python data_generation/generate_frontend_data.py 生成数据")
        else:
            print(f"  ✅ JSON文件存在: {JSON_FILE}")
            json_ok, json_msg = verify_json_format(ssh, JSON_FILE)
        
        # 总结
        print("\n" + "=" * 70)
        print("  验证总结")
        print("=" * 70)
        
        if csv_exists:
            status = "✅ 通过" if csv_ok else "❌ 失败"
            print(f"  CSV文件: {status} - {csv_msg}")
        
        if json_exists:
            status = "✅ 通过" if json_ok else "❌ 失败"
            print(f"  JSON文件: {status} - {json_msg}")
        
        if not csv_exists or not json_exists:
            print("\n  💡 建议:")
            print("    1. 在Windows本地运行: python data_generation/generate_frontend_data.py")
            if csv_ok and json_ok:
                print("    2. 使用SFTP同步文件到虚拟机")
            else:
                print("    2. 使用SFTP同步文件到虚拟机")
                print("    3. 重新运行此脚本验证")
        
        ssh.close()
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
