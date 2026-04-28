#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 告警模块
基于监控数据触发告警
"""

from pathlib import Path
import json
from datetime import datetime

class Alert:
    """告警管理器"""
    
    def __init__(self, base_path=None, config_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.config_path = config_path if config_path else self.base_path / "config" / "alert_rules.json"
        self.alerts_file = self.base_path / "history" / "alerts.json"
        self.alerts_file.parent.mkdir(parents=True, exist_ok=True)
        self.rules = self._load_rules()
        
    def _load_rules(self):
        """加载告警规则"""
        default_rules = {
            "cpu_threshold": 80,  # CPU 使用率超过 80% 告警
            "memory_threshold": 85,  # 内存使用率超过 85% 告警
            "disk_threshold": 90,  # 磁盘使用率超过 90% 告警
            "process_count_threshold": 10,  # 进程数超过 10 告警
            "process_memory_threshold": 2000  # 单个进程内存超过 2000MB 告警
        }
        
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    rules = json.load(f)
                    default_rules.update(rules)
            except Exception:
                pass
        
        return default_rules
    
    def check_system(self, system_stats):
        """检查系统资源告警"""
        alerts = []
        
        if system_stats.get("status") == "ok":
            # CPU 告警
            cpu_percent = system_stats.get("cpu", {}).get("percent", 0)
            if cpu_percent > self.rules["cpu_threshold"]:
                alerts.append({
                    "type": "cpu",
                    "level": "warning",
                    "message": "CPU 使用率过高: " + str(cpu_percent) + "%",
                    "threshold": self.rules["cpu_threshold"],
                    "value": cpu_percent
                })
            
            # 内存告警
            memory_percent = system_stats.get("memory", {}).get("percent", 0)
            if memory_percent > self.rules["memory_threshold"]:
                alerts.append({
                    "type": "memory",
                    "level": "warning",
                    "message": "内存使用率过高: " + str(memory_percent) + "%",
                    "threshold": self.rules["memory_threshold"],
                    "value": memory_percent
                })
            
            # 磁盘告警
            disk_percent = system_stats.get("disk", {}).get("percent", 0)
            if disk_percent > self.rules["disk_threshold"]:
                alerts.append({
                    "type": "disk",
                    "level": "critical",
                    "message": "磁盘使用率过高: " + str(disk_percent) + "%",
                    "threshold": self.rules["disk_threshold"],
                    "value": disk_percent
                })
        
        return alerts
    
    def check_processes(self, process_stats):
        """检查进程告警"""
        alerts = []
        
        if process_stats.get("status") == "ok":
            # 进程数告警
            count = process_stats.get("count", 0)
            if count > self.rules["process_count_threshold"]:
                alerts.append({
                    "type": "process_count",
                    "level": "warning",
                    "message": "进程数过多: " + str(count),
                    "threshold": self.rules["process_count_threshold"],
                    "value": count
                })
            
            # 单个进程内存告警
            for proc in process_stats.get("processes", []):
                if proc.get("memory_mb", 0) > self.rules["process_memory_threshold"]:
                    alerts.append({
                        "type": "process_memory",
                        "level": "warning",
                        "message": "进程 " + proc.get("name", "") + " (PID " + str(proc.get("pid", "")) + ") 内存过高: " + str(proc.get("memory_mb", 0)) + "MB",
                        "threshold": self.rules["process_memory_threshold"],
                        "value": proc.get("memory_mb", 0),
                        "pid": proc.get("pid"),
                        "name": proc.get("name")
                    })
        
        return alerts
    
    def trigger_alert(self, alert_data):
        """触发告警"""
        try:
            alert_data["timestamp"] = datetime.now().isoformat()
            alert_data["alert_id"] = datetime.now().strftime("%Y%m%d%H%M%S")
            
            # 保存告警记录
            alerts = []
            if self.alerts_file.exists():
                with open(self.alerts_file, 'r', encoding='utf-8') as f:
                    alerts = json.load(f)
            
            alerts.append(alert_data)
            
            # 只保留最近 200 条告警
            if len(alerts) > 200:
                alerts = alerts[-200:]
            
            with open(self.alerts_file, 'w', encoding='utf-8') as f:
                json.dump(alerts, f, indent=2, ensure_ascii=False)
            
            return {
                "status": "ok",
                "alert_id": alert_data["alert_id"],
                "message": "告警已触发并保存"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "触发告警失败: " + str(e)
            }
    
    def check_and_alert(self, monitor_data):
        """检查并触发告警（完整流程）"""
        all_alerts = []
        
        # 检查系统资源
        system_alerts = self.check_system(monitor_data.get("system", {}))
        all_alerts.extend(system_alerts)
        
        # 检查进程
        process_alerts = self.check_processes(monitor_data.get("processes", {}))
        all_alerts.extend(process_alerts)
        
        # 触发告警
        triggered = []
        for alert in all_alerts:
            result = self.trigger_alert(alert)
            if result["status"] == "ok":
                triggered.append(result["alert_id"])
        
        return {
            "status": "ok",
            "total_alerts": len(all_alerts),
            "triggered": len(triggered),
            "alert_ids": triggered,
            "alerts": all_alerts
        }
    
    def get_recent_alerts(self, count=20):
        """获取最近的告警"""
        try:
            if not self.alerts_file.exists():
                return {
                    "status": "ok",
                    "count": 0,
                    "alerts": []
                }
            
            with open(self.alerts_file, 'r', encoding='utf-8') as f:
                alerts = json.load(f)
            
            recent = alerts[-count:] if len(alerts) > count else alerts
            recent.reverse()  # 最新的在前
            
            return {
                "status": "ok",
                "count": len(recent),
                "alerts": recent
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "获取告警失败: " + str(e)
            }

if __name__ == "__main__":
    import sys
    alert = Alert()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "recent":
            count = int(sys.argv[2]) if len(sys.argv) > 2 else 20
            result = alert.get_recent_alerts(count)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "check":
            # 需要传入监控数据文件
            if len(sys.argv) > 2:
                import json
                with open(sys.argv[2], 'r', encoding='utf-8') as f:
                    data = json.load(f)
                result = alert.check_and_alert(data)
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                print("用法: python alert.py check <监控数据文件>")
        else:
            print("未知命令: " + command)
    else:
        print("用法: python alert.py [recent|check] [参数...]")
