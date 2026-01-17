#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调度器DAG可视化工具
功能：可视化工作流的任务依赖关系和执行状态
"""

import json
import os
from typing import Dict, List, Set
from collections import defaultdict, deque

class DAGVisualizer:
    """DAG可视化类"""
    
    def __init__(self, config_path: str = "scheduler_config.json"):
        """初始化可视化器"""
        self.config = self.load_config(config_path)
        self.tasks = self.config.get("tasks", {})
        
    def load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def build_dag(self) -> Dict[str, List[str]]:
        """构建DAG图（邻接表表示）"""
        dag = defaultdict(list)
        in_degree = defaultdict(int)
        
        # 构建图
        for task_name, task_config in self.tasks.items():
            dependencies = task_config.get("dependencies", [])
            in_degree[task_name] = len(dependencies)
            
            for dep in dependencies:
                dag[dep].append(task_name)
        
        return dict(dag), dict(in_degree)
    
    def topological_sort(self) -> List[str]:
        """拓扑排序（Kahn算法）"""
        dag, in_degree = self.build_dag()
        queue = deque()
        result = []
        
        # 找到所有入度为0的节点
        for task_name in self.tasks:
            if in_degree.get(task_name, 0) == 0:
                queue.append(task_name)
        
        # 拓扑排序
        while queue:
            task = queue.popleft()
            result.append(task)
            
            # 更新依赖此任务的其他任务的入度
            for neighbor in dag.get(task, []):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return result
    
    def generate_mermaid_diagram(self) -> str:
        """生成Mermaid格式的DAG图（用于Markdown展示）"""
        lines = ["graph TD"]
        
        # 添加节点和边
        for task_name, task_config in self.tasks.items():
            dependencies = task_config.get("dependencies", [])
            
            # 添加节点样式
            node_style = self.get_node_style(task_name)
            lines.append(f"    {task_name}[{task_name}]{node_style}")
            
            # 添加边
            for dep in dependencies:
                lines.append(f"    {dep} --> {task_name}")
        
        return "\n".join(lines)
    
    def get_node_style(self, task_name: str) -> str:
        """根据任务类型返回节点样式"""
        if "mock" in task_name:
            return ":::mock"
        elif "upload" in task_name:
            return ":::upload"
        elif "dwd" in task_name:
            return ":::dwd"
        elif "ads" in task_name:
            return ":::ads"
        elif "export" in task_name:
            return ":::export"
        return ""
    
    def generate_text_diagram(self) -> str:
        """生成文本格式的DAG图"""
        lines = []
        lines.append("=" * 60)
        lines.append("工作流DAG图 (任务依赖关系)")
        lines.append("=" * 60)
        lines.append("")
        
        # 按拓扑排序显示
        sorted_tasks = self.topological_sort()
        
        lines.append("执行顺序 (拓扑排序):")
        for i, task in enumerate(sorted_tasks, 1):
            deps = self.tasks[task].get("dependencies", [])
            deps_str = ", ".join(deps) if deps else "无"
            lines.append(f"  {i}. {task:20s} (依赖: {deps_str})")
        
        lines.append("")
        lines.append("依赖关系图:")
        lines.append("")
        
        # 显示依赖树
        for task_name, task_config in self.tasks.items():
            dependencies = task_config.get("dependencies", [])
            if dependencies:
                for dep in dependencies:
                    lines.append(f"  {dep} --> {task_name}")
            else:
                lines.append(f"  [起点] --> {task_name}")
        
        return "\n".join(lines)
    
    def analyze_critical_path(self) -> List[str]:
        """分析关键路径（最长路径）"""
        # 简化版：返回拓扑排序结果（实际应该计算最长路径）
        return self.topological_sort()
    
    def generate_report(self) -> str:
        """生成完整的DAG分析报告"""
        report = []
        report.append("=" * 60)
        report.append("轻量化数仓调度系统 - DAG分析报告")
        report.append("=" * 60)
        report.append("")
        
        # 1. 任务概览
        report.append("## 1. 任务概览")
        report.append("")
        report.append(f"总任务数: {len(self.tasks)}")
        report.append("")
        
        for task_name, task_config in self.tasks.items():
            report.append(f"### {task_name}")
            report.append(f"- 脚本路径: {task_config.get('script', 'N/A')}")
            report.append(f"- 超时时间: {task_config.get('timeout', 'N/A')} 秒")
            report.append(f"- 重试次数: {task_config.get('retry_count', 'N/A')}")
            report.append(f"- 依赖任务: {', '.join(task_config.get('dependencies', [])) or '无'}")
            report.append("")
        
        # 2. 执行顺序
        report.append("## 2. 执行顺序 (拓扑排序)")
        report.append("")
        sorted_tasks = self.topological_sort()
        for i, task in enumerate(sorted_tasks, 1):
            report.append(f"{i}. {task}")
        report.append("")
        
        # 3. 依赖关系图
        report.append("## 3. 依赖关系图")
        report.append("")
        report.append("```")
        report.append(self.generate_text_diagram())
        report.append("```")
        report.append("")
        
        # 4. Mermaid图（用于Markdown渲染）
        report.append("## 4. Mermaid流程图")
        report.append("")
        report.append("```mermaid")
        report.append(self.generate_mermaid_diagram())
        report.append("```")
        report.append("")
        
        # 5. 关键路径分析
        report.append("## 5. 关键路径分析")
        report.append("")
        critical_path = self.analyze_critical_path()
        report.append(f"关键路径长度: {len(critical_path)} 个任务")
        report.append(f"关键路径: {' -> '.join(critical_path)}")
        report.append("")
        
        return "\n".join(report)

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="调度器DAG可视化工具")
    parser.add_argument("--config", default="scheduler_config.json", help="配置文件路径")
    parser.add_argument("--output", help="输出文件路径（可选）")
    parser.add_argument("--format", choices=["text", "mermaid", "report"], default="report", 
                       help="输出格式")
    
    args = parser.parse_args()
    
    # 创建可视化器
    visualizer = DAGVisualizer(args.config)
    
    # 生成输出
    if args.format == "text":
        output = visualizer.generate_text_diagram()
    elif args.format == "mermaid":
        output = visualizer.generate_mermaid_diagram()
    else:
        output = visualizer.generate_report()
    
    # 输出结果
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"✅ 报告已保存到: {args.output}")
    else:
        print(output)

if __name__ == '__main__':
    main()

