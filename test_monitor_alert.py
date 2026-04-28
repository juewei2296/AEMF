#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试 Monitor 和 Alert 模块"""

import sys
import json

# 测试 Monitor
print("=" * 50)
print("测试 Monitor 模块")
print("=" * 50)

try:
    from modules.monitoring.monitor import Monitor
    m = Monitor()
    print("[OK] Monitor 导入成功")
    
    # 测试系统统计
    stats = m.get_system_stats()
    if stats.get('status') == 'ok':
        print("[OK] get_system_stats() 成功")
        print(f"  CPU: {stats.get('cpu', {}).get('percent', 'N/A')}%")
        print(f"  内存: {stats.get('memory', {}).get('percent', 'N/A')}%")
    else:
        print(f"[FAIL] get_system_stats() 失败: {stats.get('message')}")
    
    # 测试进程统计
    proc_stats = m.get_process_stats()
    if proc_stats.get('status') == 'ok':
        print(f"[OK] get_process_stats() 成功，进程数: {proc_stats.get('count')}")
    else:
        print(f"[FAIL] get_process_stats() 失败: {proc_stats.get('message')}")
    
    # 测试文件变更检查
    file_changes = m.check_file_changes()
    if file_changes.get('status') == 'ok':
        print(f"[OK] check_file_changes() 成功，文件数: {file_changes.get('count')}")
    else:
        print(f"[FAIL] check_file_changes() 失败: {file_changes.get('message')}")
    
    # 执行一次完整监控
    result = m.run_once()
    print(f"[OK] run_once() 成功")
    
    # 保存日志测试
    log_result = m.save_log(result)
    if log_result.get('status') == 'ok':
        print(f"[OK] save_log() 成功")
    else:
        print(f"[FAIL] save_log() 失败: {log_result.get('message')}")
    
except Exception as e:
    print(f"[FAIL] Monitor 测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试 Alert
print("\n" + "=" * 50)
print("测试 Alert 模块")
print("=" * 50)

try:
    from modules.monitoring.alert import Alert
    alert = Alert()
    print("[OK] Alert 导入成功")
    
    # 测试规则和配置
    print(f"  告警规则: CPU阈值={alert.rules['cpu_threshold']}%, 内存阈值={alert.rules['memory_threshold']}%")
    
    # 测试检查系统告警（使用模拟数据）
    mock_system = {
        "status": "ok",
        "cpu": {"percent": 90},
        "memory": {"percent": 90},
        "disk": {"percent": 95}
    }
    system_alerts = alert.check_system(mock_system)
    print(f"[OK] check_system() 成功，触发告警数: {len(system_alerts)}")
    
    # 测试检查进程告警（模拟数据）
    mock_processes = {
        "status": "ok",
        "count": 15,
        "processes": [
            {"pid": 1234, "name": "QClaw.exe", "memory_mb": 2500}
        ]
    }
    process_alerts = alert.check_processes(mock_processes)
    print(f"[OK] check_processes() 成功，触发告警数: {len(process_alerts)}")
    
    # 测试完整检查流程
    mock_data = {
        "system": mock_system,
        "processes": mock_processes
    }
    check_result = alert.check_and_alert(mock_data)
    print(f"[OK] check_and_alert() 成功，总告警数: {check_result.get('total_alerts')}")
    
    # 测试获取最近告警
    recent = alert.get_recent_alerts(5)
    if recent.get('status') == 'ok':
        print(f"[OK] get_recent_alerts() 成功，最近告警数: {recent.get('count')}")
    else:
        print(f"[FAIL] get_recent_alerts() 失败: {recent.get('message')}")
    
except Exception as e:
    print(f"[FAIL] Alert 测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 50)
print("测试完成")
print("=" * 50)
