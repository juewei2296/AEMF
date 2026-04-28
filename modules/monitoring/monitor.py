#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 监控模块
监控系统资源、进程状态、文件变更
"""

import psutil
import time
from pathlib import Path
from datetime import datetime
import json

class Monitor:
    """系统监控器"""
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.history_file = self.base_path / "history" / "monitor_log.json"
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        
    def get_system_stats(self):
        """获取系统资源统计"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                "status": "ok",
                "timestamp": datetime.now().isoformat(),
                "cpu": {
                    "percent": cpu_percent,
                    "count": psutil.cpu_count()
                },
                "memory": {
                    "total_mb": round(memory.total / 1024 / 1024, 1),
                    "used_mb": round(memory.used / 1024 / 1024, 1),
                    "percent": memory.percent
                },
                "disk": {
                    "total_gb": round(disk.total / 1024 / 1024 / 1024, 1),
                    "used_gb": round(disk.used / 1024 / 1024 / 1024, 1),
                    "percent": disk.percent
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "获取系统统计失败: " + str(e)
            }
    
    def get_process_stats(self, process_names=None):
        """获取进程统计"""
        try:
            if process_names is None:
                process_names = ['QClaw', 'node']
            
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent']):
                try:
                    if any(name.lower() in proc.info['name'].lower() for name in process_names):
                        processes.append({
                            "pid": proc.info['pid'],
                            "name": proc.info['name'],
                            "memory_mb": round(proc.info['memory_info'].rss / 1024 / 1024, 1),
                            "cpu_percent": proc.info['cpu_percent']
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            total_memory = sum(p['memory_mb'] for p in processes)
            
            return {
                "status": "ok",
                "timestamp": datetime.now().isoformat(),
                "count": len(processes),
                "total_memory_mb": round(total_memory, 1),
                "processes": processes
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "获取进程统计失败: " + str(e)
            }
    
    def check_file_changes(self, path=None, extensions=None):
        """检查文件变更"""
        try:
            if path is None:
                path = self.base_path
            else:
                path = Path(path)
            
            if extensions is None:
                extensions = ['.py', '.md', '.json']
            
            changed_files = []
            for ext in extensions:
                files = list(path.rglob('*' + ext))
                for file in files:
                    try:
                        stat = file.stat()
                        changed_files.append({
                            "path": str(file.relative_to(self.base_path)),
                            "size": stat.st_size,
                            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
                        })
                    except Exception:
                        continue
            
            return {
                "status": "ok",
                "timestamp": datetime.now().isoformat(),
                "count": len(changed_files),
                "files": changed_files[:20]  # 只返回前20个
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "检查文件变更失败: " + str(e)
            }
    
    def save_log(self, data):
        """保存监控日志"""
        try:
            logs = []
            if self.history_file.exists():
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            
            logs.append(data)
            
            # 只保留最近100条记录
            if len(logs) > 100:
                logs = logs[-100:]
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2, ensure_ascii=False)
            
            return {
                "status": "ok",
                "message": "日志已保存，共 " + str(len(logs)) + " 条记录"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "保存日志失败: " + str(e)
            }
    
    def run_once(self):
        """执行一次完整监控"""
        result = {
            "timestamp": datetime.now().isoformat(),
            "system": self.get_system_stats(),
            "processes": self.get_process_stats(),
            "files": self.check_file_changes()
        }
        return result
    
    def run_continuous(self, interval=60):
        """持续监控（每 interval 秒执行一次）"""
        print("开始持续监控，间隔 " + str(interval) + " 秒...")
        try:
            while True:
                result = self.run_once()
                self.save_log(result)
                cpu_pct = result['system'].get('cpu', {}).get('percent', 'N/A')
                mem_pct = result['system'].get('memory', {}).get('percent', 'N/A')
                proc_cnt = result['processes'].get('count', 'N/A')
                print("[" + result['timestamp'] + "] 系统: CPU " + str(cpu_pct) + "%, " +
                      "内存 " + str(mem_pct) + "%, " +
                      "进程数: " + str(proc_cnt))
                time.sleep(interval)
        except KeyboardInterrupt:
            print("监控已停止")

if __name__ == "__main__":
    import sys
    monitor = Monitor()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "system":
            result = monitor.get_system_stats()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "processes":
            result = monitor.get_process_stats()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "files":
            result = monitor.check_file_changes()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "run":
            interval = int(sys.argv[2]) if len(sys.argv) > 2 else 60
            monitor.run_continuous(interval)
        else:
            print("未知命令: " + command)
    else:
        # 默认执行一次完整监控
        result = monitor.run_once()
        print(json.dumps(result, indent=2, ensure_ascii=False))
