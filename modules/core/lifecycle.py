#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 生命周期管理模块
负责系统的初始化、启动、停止、状态检查
"""

import os
import json
from pathlib import Path

class LifecycleManager:
    """系统生命周期管理器"""
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.docs_path = self.base_path / "docs"
        self.modules_path = self.base_path / "modules"
        self.scripts_path = self.base_path / "scripts"
        self.history_path = self.base_path / "history"
        
    def check_structure(self):
        """检查目录结构是否完整"""
        required = [
            self.docs_path,
            self.modules_path,
            self.scripts_path,
            self.history_path,
            self.docs_path / "ARCHITECTURE.md",
            self.docs_path / "CHANGELOG.md",
            self.docs_path / "DECISIONS.md"
        ]
        
        missing = []
        for path in required:
            if not path.exists():
                missing.append(str(path))
        
        return {
            "status": "ok" if not missing else "incomplete",
            "missing": missing,
            "base_path": str(self.base_path)
        }
    
    def init_project(self, project_name="AEMF"):
        """初始化新项目"""
        try:
            # 创建目录
            for path in [self.docs_path, self.modules_path, 
                        self.scripts_path, self.history_path]:
                path.mkdir(parents=True, exist_ok=True)
            
            # 创建子模块目录
            for sub in ["core", "storage", "versioning"]:
                (self.modules_path / sub).mkdir(exist_ok=True)
            
            return {
                "status": "ok",
                "message": f"项目 {project_name} 初始化成功",
                "base_path": str(self.base_path)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"初始化失败: {str(e)}"
            }
    
    def get_status(self):
        """获取系统状态"""
        structure = self.check_structure()
        
        # 检查 Git 仓库
        git_dir = self.base_path / ".git"
        git_status = "initialized" if git_dir.exists() else "not initialized"
        
        # 统计文件数量
        file_count = sum(1 for _ in self.base_path.rglob("*.md")) if structure["status"] == "ok" else 0
        
        return {
            "project": "AEMF",
            "structure": structure["status"],
            "git": git_status,
            "file_count": file_count,
            "base_path": str(self.base_path)
        }

if __name__ == "__main__":
    import sys
    manager = LifecycleManager()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "check":
            result = manager.check_structure()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "status":
            result = manager.get_status()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"未知命令: {command}")
    else:
        print("用法: python lifecycle.py [check|status]")
