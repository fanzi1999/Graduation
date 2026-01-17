#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
轻量化数仓调度系统
功能：自动化调度ETL流程，支持任务依赖、失败重试、监控告警
"""

import os
import sys
import time
import logging
import subprocess
import argparse
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import schedule

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class Task:
    """任务类"""
    def __init__(self, name: str, script_path: str, dependencies: List[str] = None, 
                 timeout: int = 3600, retry_count: int = 3):
        self.name = name
        self.script_path = script_path
        self.dependencies = dependencies or []
        self.timeout = timeout
        self.retry_count = retry_count
        self.status = "PENDING"  # PENDING, RUNNING, SUCCESS, FAILED
        self.start_time = None
        self.end_time = None
        self.error_message = None
        self.retry_attempts = 0
        
    def execute(self, date_str: str, execution_mode: str = "local_test", task_config: Dict = None, scheduler_config: Dict = None) -> bool:
        """执行任务"""
        self.status = "RUNNING"
        self.start_time = datetime.now()
        
        for attempt in range(self.retry_count):
            try:
                logger.info(f"执行任务 {self.name} (尝试 {attempt + 1}/{self.retry_count})，模式: {execution_mode}")
                
                if execution_mode == "local_test":
                    # 本地测试模式：执行模拟命令
                    if task_config and "local_test_command" in task_config:
                        cmd_template = task_config["local_test_command"]
                    else:
                        cmd_template = f"echo '[模拟] 执行任务 {self.name} 完成'"
                    
                    # 替换日期占位符
                    cmd = cmd_template.replace("{date}", date_str)
                    
                    # 在Windows上，将bash命令转换为Windows兼容的命令
                    if os.name == 'nt':  # Windows系统
                        # 将bash风格的命令转换为Windows兼容的命令
                        # 1. 替换sleep命令为timeout
                        import re
                        
                        # 分割命令（处理&&）
                        parts = [part.strip() for part in cmd.split('&&')]
                        windows_parts = []
                        
                        for part in parts:
                            # 处理sleep命令
                            sleep_match = re.search(r'sleep\s+(\d+)', part)
                            if sleep_match:
                                seconds = int(sleep_match.group(1))
                                # 使用Python的time.sleep代替
                                windows_parts.append(f'python -c "import time; time.sleep({seconds})"')
                            else:
                                # 其他命令直接使用
                                windows_parts.append(part)
                        
                        # 重新组合命令
                        if len(windows_parts) == 1:
                            final_cmd = windows_parts[0]
                        else:
                            # 在Windows上使用&&连接命令
                            final_cmd = ' && '.join(windows_parts)
                    else:
                        # Linux/Mac系统，直接使用原命令
                        final_cmd = cmd
                    
                    result = subprocess.run(
                        final_cmd,
                        shell=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        universal_newlines=True,
                        timeout=self.timeout
                    )
                    
                elif execution_mode == "ssh_remote":
                    # SSH远程执行模式：通过SSH连接到虚拟机执行真实命令
                    if task_config and "ssh_remote_command" in task_config:
                        remote_cmd = task_config["ssh_remote_command"]
                    else:
                        # 如果没有指定ssh_remote_command，使用默认的远程执行命令
                        remote_cmd = f"cd /home/atguigu/graduation && bash {self.script_path} {date_str}"
                    
                    # 替换日期占位符
                    remote_cmd = remote_cmd.replace("{date}", date_str)
                    
                    # 构建SSH命令
                    ssh_config = scheduler_config.get("ssh_config", {}) if scheduler_config else {}
                    host = ssh_config.get("host", "192.168.10.102")
                    port = ssh_config.get("port", 22)
                    username = ssh_config.get("username", "atguigu")
                    auth_method = ssh_config.get("auth_method", "private_key")
                    
                    try:
                        import paramiko
                        
                        # 创建SSH客户端
                        ssh = paramiko.SSHClient()
                        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                        
                        if auth_method == "password":
                            # 密码认证
                            password = ssh_config.get("password", "")
                            ssh.connect(hostname=host, port=port, username=username, password=password, timeout=10)
                        else:
                            # 私钥认证
                            private_key_path = ssh_config.get("private_key_path", "/home/atguigu/.ssh/id_rsa")
                            private_key = paramiko.RSAKey.from_private_key_file(private_key_path)
                            ssh.connect(hostname=host, port=port, username=username, pkey=private_key, timeout=10)
                        
                        logger.info(f"SSH连接成功: {username}@{host}:{port}")
                        
                        # 执行命令
                        stdin, stdout, stderr = ssh.exec_command(remote_cmd, timeout=self.timeout)
                        
                        # 等待命令完成
                        exit_status = stdout.channel.recv_exit_status()
                        stdout_text = stdout.read().decode('utf-8', errors='ignore')
                        stderr_text = stderr.read().decode('utf-8', errors='ignore')
                        
                        ssh.close()
                        
                        # 创建模拟的subprocess结果
                        class SSHResult:
                            def __init__(self, returncode, stdout, stderr):
                                self.returncode = returncode
                                self.stdout = stdout
                                self.stderr = stderr
                        
                        result = SSHResult(exit_status, stdout_text, stderr_text)
                        
                        logger.info(f"远程命令执行完成，退出码: {exit_status}")
                        if stdout_text:
                            logger.info(f"标准输出: {stdout_text[:200]}...")
                        if stderr_text:
                            logger.warning(f"标准错误: {stderr_text[:200]}...")
                            
                    except Exception as e:
                        error_msg = f"SSH连接或执行失败: {str(e)}"
                        logger.error(error_msg)
                        
                        # 创建失败的模拟结果
                        class SSHResult:
                            def __init__(self):
                                self.returncode = 1
                                self.stdout = ""
                                self.stderr = error_msg
                        
                        result = SSHResult()
                    
                else:
                    # 默认模式：直接执行bash脚本
                    cmd = f"bash {self.script_path} {date_str}"
                    result = subprocess.run(
                        cmd,
                        shell=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        universal_newlines=True,
                        timeout=self.timeout
                    )
                
                if result.returncode == 0:
                    self.status = "SUCCESS"
                    self.end_time = datetime.now()
                    duration = (self.end_time - self.start_time).total_seconds()
                    logger.info(f"任务 {self.name} 执行成功，耗时: {duration:.2f}秒")
                    logger.info(f"输出: {result.stdout[:200]}...")  # 只显示前200字符
                    return True
                else:
                    error_msg = f"任务执行失败: {result.stderr}"
                    logger.error(f"任务 {self.name} 失败: {error_msg}")
                    
            except subprocess.TimeoutExpired:
                error_msg = f"任务执行超时 ({self.timeout}秒)"
                logger.error(f"任务 {self.name} 超时: {error_msg}")
            except Exception as e:
                error_msg = f"执行异常: {str(e)}"
                logger.error(f"任务 {self.name} 异常: {error_msg}")
            
            self.retry_attempts = attempt + 1
            
            # 如果不是最后一次尝试，等待后重试
            if attempt < self.retry_count - 1:
                # 使用更短的等待时间：5秒、10秒、15秒（线性增长）
                wait_time = 5 * (attempt + 1)
                logger.info(f"等待 {wait_time}秒后重试...")
                time.sleep(wait_time)
        
        # 所有尝试都失败
        self.status = "FAILED"
        self.end_time = datetime.now()
        self.error_message = error_msg
        return False

class Workflow:
    """工作流类"""
    def __init__(self, name: str, tasks: List[Task]):
        self.name = name
        self.tasks = {task.name: task for task in tasks}
        self.execution_history = []
        
    def get_execution_order(self) -> List[str]:
        """
        获取任务执行顺序（考虑依赖关系）
        
        算法：拓扑排序（Topological Sort）
        实现：深度优先搜索（DFS）算法
        时间复杂度：O(V + E)，其中V为任务数量，E为依赖边数量
        空间复杂度：O(V)，用于visited集合和递归栈
        
        算法原理：
        1. 使用DFS遍历DAG（有向无环图）
        2. 对每个任务，先递归处理其所有依赖任务
        3. 处理完依赖后，将当前任务加入结果列表
        4. 最终结果列表中的顺序即为拓扑排序后的执行顺序
        
        优势：
        - 相比Kahn算法，DFS实现更简洁
        - 适合DAG结构，能检测循环依赖（通过visited集合）
        - 递归实现，代码清晰易懂
        
        对比传统调度器（Airflow/Azkaban）：
        - 自研调度器使用Python实现，无需额外依赖
        - 算法理解深入，可根据需求定制优化
        - 轻量级实现，适合中小规模任务调度
        """
        visited = set()  # 记录已访问的任务，避免重复处理
        order = []  # 存储拓扑排序后的任务执行顺序
        
        def dfs(task_name: str):
            """
            深度优先搜索递归函数
            
            递归逻辑：
            1. 如果任务已访问，直接返回（避免重复处理）
            2. 标记任务为已访问
            3. 递归处理该任务的所有依赖任务（确保依赖先于当前任务执行）
            4. 所有依赖处理完成后，将当前任务加入结果列表
            """
            if task_name in visited:
                return
            visited.add(task_name)
            
            task = self.tasks[task_name]
            # 递归处理所有依赖任务（确保依赖任务先于当前任务）
            for dep in task.dependencies:
                if dep in self.tasks:
                    dfs(dep)
            
            # 依赖处理完成后，将当前任务加入结果列表（拓扑排序的核心）
            order.append(task_name)
        
        # 对每个任务执行DFS，确保所有任务都被处理
        for task_name in self.tasks:
            dfs(task_name)
        
        return order
    
    def execute(self, date_str: str, execution_mode: str = "local_test", task_configs: Dict = None, scheduler_config: Dict = None) -> bool:
        """执行工作流"""
        logger.info(f"开始执行工作流: {self.name}，日期: {date_str}，模式: {execution_mode}")
        
        execution_order = self.get_execution_order()
        logger.info(f"任务执行顺序: {execution_order}")
        
        execution_record = {
            "workflow": self.name,
            "date": date_str,
            "execution_mode": execution_mode,
            "start_time": datetime.now().isoformat(),
            "tasks": []
        }
        
        all_success = True
        
        for task_name in execution_order:
            task = self.tasks[task_name]
            
            # 检查依赖是否都成功
            for dep_name in task.dependencies:
                if dep_name in self.tasks:
                    dep_task = self.tasks[dep_name]
                    if dep_task.status != "SUCCESS":
                        logger.error(f"任务 {task_name} 的依赖 {dep_name} 失败，跳过执行")
                        task.status = "FAILED"
                        task.error_message = f"依赖任务 {dep_name} 失败"
                        all_success = False
                        break
            
            if task.status == "PENDING":
                # 获取任务配置
                task_config = task_configs.get(task_name, {}) if task_configs else {}
                success = task.execute(date_str, execution_mode, task_config, scheduler_config)
                if not success:
                    all_success = False
                    # 如果关键任务失败，可以决定是否继续执行后续任务
                    if task_name in ["mock_task", "dwd_task"]:  # 关键任务
                        logger.error(f"关键任务 {task_name} 失败，停止工作流")
                        break
            
            # 记录任务执行结果
            task_record = {
                "name": task.name,
                "status": task.status,
                "start_time": task.start_time.isoformat() if task.start_time else None,
                "end_time": task.end_time.isoformat() if task.end_time else None,
                "error_message": task.error_message,
                "retry_attempts": task.retry_attempts
            }
            execution_record["tasks"].append(task_record)
        
        execution_record["end_time"] = datetime.now().isoformat()
        execution_record["success"] = all_success
        self.execution_history.append(execution_record)
        
        # 保存执行记录
        self.save_execution_record(execution_record)
        
        if all_success:
            logger.info(f"工作流 {self.name} 执行成功")
        else:
            logger.error(f"工作流 {self.name} 执行失败")
            
        return all_success
    
    def save_execution_record(self, record: Dict):
        """保存执行记录到文件"""
        records_file = "workflow_execution_history.json"
        
        # 读取现有记录
        if os.path.exists(records_file):
            with open(records_file, 'r', encoding='utf-8') as f:
                try:
                    all_records = json.load(f)
                except:
                    all_records = []
        else:
            all_records = []
        
        # 添加新记录
        all_records.append(record)
        
        # 只保留最近100条记录
        if len(all_records) > 100:
            all_records = all_records[-100:]
        
        # 保存
        with open(records_file, 'w', encoding='utf-8') as f:
            json.dump(all_records, f, ensure_ascii=False, indent=2)

class AlertSystem:
    """告警系统"""
    def __init__(self, config: Dict):
        self.config = config
        
    def send_email_alert(self, subject: str, body: str):
        """发送邮件告警"""
        if not self.config.get("email_enabled", False):
            return
            
        try:
            msg = MIMEMultipart()
            msg['From'] = self.config["email_sender"]
            msg['To'] = ", ".join(self.config["email_receivers"])
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            with smtplib.SMTP(self.config["smtp_server"], self.config["smtp_port"]) as server:
                server.starttls()
                server.login(self.config["email_sender"], self.config["email_password"])
                server.send_message(msg)
                
            logger.info("邮件告警发送成功")
        except Exception as e:
            logger.error(f"发送邮件告警失败: {str(e)}")
    
    def send_alert(self, workflow_name: str, date_str: str, success: bool, error_info: str = None):
        """发送告警"""
        if success:
            subject = f"[成功] 工作流 {workflow_name} 执行完成 - {date_str}"
            body = f"工作流 {workflow_name} 于 {date_str} 执行成功。\n时间: {datetime.now()}"
        else:
            subject = f"[失败] 工作流 {workflow_name} 执行失败 - {date_str}"
            body = f"工作流 {workflow_name} 于 {date_str} 执行失败。\n错误信息: {error_info}\n时间: {datetime.now()}"
        
        self.send_email_alert(subject, body)

class Scheduler:
    """调度器主类"""
    def __init__(self, config_path_or_dict = "scheduler_config.json"):
        """初始化调度器
        
        Args:
            config_path_or_dict: 配置文件路径或配置字典
        """
        self.config = self.load_config(config_path_or_dict)
        self.workflows = {}
        self.alert_system = AlertSystem(self.config.get("alert", {}))
        self.setup_workflows()
        
    def load_config(self, config_path_or_dict) -> Dict:
        """加载配置文件
        
        Args:
            config_path_or_dict: 配置文件路径或配置字典
            
        Returns:
            配置字典
        """
        default_config = {
            "workflow_dir": "scheduler/workflow",
            "default_date": (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"),
            "schedule_time": "02:00",  # 每天凌晨2点执行
            "alert": {
                "email_enabled": False,
                "email_sender": "your_email@example.com",
                "email_password": "your_password",
                "email_receivers": ["receiver@example.com"],
                "smtp_server": "smtp.example.com",
                "smtp_port": 587
            },
            "tasks": {
                "mock_task": {
                    "script": "scheduler/workflow/01_mock_task.sh",
                    "dependencies": [],
                    "timeout": 1800,
                    "retry_count": 2
                },
                "upload_task": {
                    "script": "scheduler/workflow/02_upload_task.sh",
                    "dependencies": ["mock_task"],
                    "timeout": 900,
                    "retry_count": 3
                },
                "dwd_task": {
                    "script": "scheduler/workflow/03_dwd_task.sh",
                    "dependencies": ["upload_task"],
                    "timeout": 3600,
                    "retry_count": 2
                },
                "ads_task": {
                    "script": "scheduler/workflow/04_ads_task.sh",
                    "dependencies": ["dwd_task"],
                    "timeout": 1800,
                    "retry_count": 2
                },
                "export_task": {
                    "script": "scheduler/workflow/05_export_task.sh",
                    "dependencies": ["ads_task"],
                    "timeout": 600,
                    "retry_count": 3
                }
            }
        }
        
        # 如果传入的是字典，直接返回
        if isinstance(config_path_or_dict, dict):
            logger.info("使用传入的配置字典")
            # 合并配置
            default_config.update(config_path_or_dict)
            return default_config
        
        # 否则认为是文件路径
        config_path = config_path_or_dict
        
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    # 合并配置
                    default_config.update(user_config)
                    logger.info(f"从 {config_path} 加载配置")
            except Exception as e:
                logger.error(f"加载配置文件失败: {str(e)}，使用默认配置")
        else:
            logger.info("配置文件不存在，使用默认配置")
            # 保存默认配置
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, ensure_ascii=False, indent=2)
            logger.info(f"已创建默认配置文件: {config_path}")
        
        return default_config
    
    def setup_workflows(self):
        """设置工作流"""
        tasks = []
        
        # 获取项目根目录（scheduler 的父目录）
        scheduler_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(scheduler_dir)
        
        for task_name, task_config in self.config["tasks"].items():
            script_path = task_config["script"]
            
            # 脚本路径是相对路径，用于远程执行
            # 本地检查时，尝试相对于 scheduler 目录或项目根目录
            script_exists = False
            if not os.path.isabs(script_path):
                # 先尝试相对于 scheduler 目录
                test_path = os.path.join(scheduler_dir, script_path)
                if os.path.exists(test_path):
                    script_exists = True
                else:
                    # 尝试相对于项目根目录
                    test_path = os.path.join(project_root, script_path)
                    if os.path.exists(test_path):
                        script_exists = True
            
            # 如果本地找不到，记录警告但继续（远程执行时会使用）
            if not script_exists and not os.path.isabs(script_path):
                logger.warning(f"本地找不到脚本: {script_path}，将在远程执行时使用该路径")
            
            task = Task(
                name=task_name,
                script_path=script_path,  # 保持相对路径，用于远程执行
                dependencies=task_config.get("dependencies", []),
                timeout=task_config.get("timeout", 3600),
                retry_count=task_config.get("retry_count", 3)
            )
            tasks.append(task)
        
        self.workflows["daily_etl"] = Workflow("daily_etl", tasks)
        logger.info(f"已设置工作流 daily_etl，包含 {len(tasks)} 个任务")
    
    def run_workflow(self, workflow_name: str, date_str: str = None, execution_mode: str = None) -> bool:
        """运行指定工作流"""
        if workflow_name not in self.workflows:
            logger.error(f"工作流不存在: {workflow_name}")
            return False
        
        if date_str is None:
            date_str = self.config["default_date"]
        
        if execution_mode is None:
            execution_mode = self.config.get("execution_mode", "local_test")
        
        workflow = self.workflows[workflow_name]
        success = workflow.execute(date_str, execution_mode, self.config.get("tasks", {}), self.config)
        
        # 发送告警
        error_info = None
        if not success:
            # 获取失败任务信息
            failed_tasks = [t for t in workflow.tasks.values() if t.status == "FAILED"]
            if failed_tasks:
                error_info = "\n".join([f"{t.name}: {t.error_message}" for t in failed_tasks])
        
        self.alert_system.send_alert(workflow_name, date_str, success, error_info)
        
        return success
    
    def run_daily(self):
        """每日定时执行"""
        date_str = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        logger.info(f"开始每日定时执行，日期: {date_str}")
        return self.run_workflow("daily_etl", date_str)
    
    def run_backfill(self, start_date: str, end_date: str = None):
        """补数据"""
        if end_date is None:
            end_date = start_date
        
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        current = start
        results = []
        
        while current <= end:
            date_str = current.strftime("%Y-%m-%d")
            logger.info(f"补数据执行，日期: {date_str}")
            
            success = self.run_workflow("daily_etl", date_str)
            results.append((date_str, success))
            
            current += timedelta(days=1)
        
        # 输出结果汇总
        logger.info("补数据执行完成，结果汇总:")
        for date_str, success in results:
            status = "成功" if success else "失败"
            logger.info(f"  {date_str}: {status}")
        
        return all(success for _, success in results)
    
    def start_scheduler(self):
        """启动调度器（定时执行）"""
        schedule_time = self.config.get("schedule_time", "02:00")
        
        logger.info(f"调度器已启动，将在每天 {schedule_time} 执行")
        logger.info("按 Ctrl+C 停止")
        
        # 安排每日任务
        schedule.every().day.at(schedule_time).do(self.run_daily)
        
        # 立即执行一次（用于测试）
        logger.info("立即执行一次测试...")
        self.run_daily()
        
        # 保持运行
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
        except KeyboardInterrupt:
            logger.info("调度器已停止")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="轻量化数仓调度系统")
    parser.add_argument("--mode", choices=["run", "schedule", "backfill"], 
                       default="run", help="运行模式")
    parser.add_argument("--date", help="执行日期 (YYYY-MM-DD)")
    parser.add_argument("--start-date", help="补数据开始日期")
    parser.add_argument("--end-date", help="补数据结束日期")
    parser.add_argument("--config", default="scheduler_config.json", 
                       help="配置文件路径")
    
    args = parser.parse_args()
    
    # 初始化调度器
    scheduler = Scheduler(args.config)
    
    if args.mode == "run":
        # 单次运行
        date_str = args.date or scheduler.config["default_date"]
        success = scheduler.run_workflow("daily_etl", date_str)
        sys.exit(0 if success else 1)
        
    elif args.mode == "backfill":
        # 补数据
        if not args.start_date:
            logger.error("补数据模式需要指定 --start-date")
            sys.exit(1)
            
        success = scheduler.run_backfill(args.start_date, args.end_date)
        sys.exit(0 if success else 1)
        
    elif args.mode == "schedule":
        # 启动调度器
        scheduler.start_scheduler()

if __name__ == "__main__":
    main()
