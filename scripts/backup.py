#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 备份管理脚本
负责系统备份和恢复
"""

import sys
import json
import shutil
from pathlib import Path
from datetime import datetime

def backup_project(base_path=None, backup_root=None):
    """备份整个项目"""
    try:
        base = Path(base_path) if base_path else Path.cwd()
        
        # 确定备份根目录
        if backup_root:
            backup_base = Path(backup_root)
        else:
            backup_base = base.parent / "backups"
        
        backup_base.mkdir(exist_ok=True)
        
        # 备份文件名（带时间戳）
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{base.name}_backup_{timestamp}"
        backup_path = backup_base / backup_name
        
        # 执行备份
        shutil.copytree(base, backup_path, ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc'))
        
        return {
            "status": "ok",
            "message": f"备份完成",
            "backup_path": str(backup_path),
            "original_path": str(base)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"备份失败: {str(e)}"
        }

def restore_backup(backup_path, restore_path=None):
    """从备份恢复"""
    try:
        backup = Path(backup_path)
        if not backup.exists():
            return {"status": "error", "message": f"备份不存在: {backup_path}"}
        
        # 确定恢复路径
        if restore_path:
            target = Path(restore_path)
        else:
            target = backup.parent.parent / backup.name.replace("_backup_" + backup.name.split("_backup_")[1], "")
        
        # 执行恢复
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(backup, target)
        
        return {
            "status": "ok",
            "message": f"恢复完成",
            "restored_to": str(target),
            "from_backup": str(backup)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"恢复失败: {str(e)}"
        }

def list_backups(backup_root=None):
    """列出所有备份"""
    try:
        if backup_root:
            backup_base = Path(backup_root)
        else:
            backup_base = Path.cwd().parent / "backups"
        
        if not backup_base.exists():
            return {"status": "ok", "count": 0, "backups": []}
        
        backups = []
        for item in backup_base.iterdir():
            if item.is_dir() and "_backup_" in item.name:
                stat = item.stat()
                backups.append({
                    "name": item.name,
                    "path": str(item),
                    "size": sum(f.stat().st_size for f in item.rglob('*') if f.is_file()),
                    "created": datetime.fromtimestamp(stat.st_ctime).isoformat()
                })
        
        # 按创建时间排序
        backups.sort(key=lambda x: x['created'], reverse=True)
        
        return {
            "status": "ok",
            "count": len(backups),
            "backups": backups
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"列出备份失败: {str(e)}"
        }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python backup.py <command> [参数...]")
        print("命令:")
        print("  backup [base_path] [backup_root]  - 备份项目")
        print("  restore <backup_path> [restore_path] - 恢复项目")
        print("  list [backup_root]                - 列出备份")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "backup":
        base_path = sys.argv[2] if len(sys.argv) > 2 else None
        backup_root = sys.argv[3] if len(sys.argv) > 3 else None
        result = backup_project(base_path, backup_root)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "restore":
        if len(sys.argv) < 3:
            print("错误: 请提供备份路径")
            sys.exit(1)
        backup_path = sys.argv[2]
        restore_path = sys.argv[3] if len(sys.argv) > 3 else None
        result = restore_backup(backup_path, restore_path)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "list":
        backup_root = sys.argv[2] if len(sys.argv) > 2 else None
        result = list_backups(backup_root)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    else:
        print(f"未知命令: {command}")
        sys.exit(1)
