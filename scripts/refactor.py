#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 重构辅助脚本
帮助系统进行模块化重构
"""

import sys
import json
from pathlib import Path
import shutil

def backup_file(file_path, backup_dir=None):
    """备份文件"""
    try:
        src = Path(file_path)
        if not src.exists():
            return {"status": "error", "message": f"文件不存在: {file_path}"}
        
        # 确定备份目录
        if backup_dir:
            backup_path = Path(backup_dir)
        else:
            backup_path = src.parent / "backup"
        backup_path.mkdir(exist_ok=True)
        
        # 备份文件名
        backup_file = backup_path / f"{src.stem}_{src.suffix.lstrip('.')}.bak"
        counter = 1
        while backup_file.exists():
            backup_file = backup_path / f"{src.stem}_{counter}.{src.suffix.lstrip('.')}.bak"
            counter += 1
        
        # 复制文件
        shutil.copy2(src, backup_file)
        
        return {
            "status": "ok",
            "original": str(src),
            "backup": str(backup_file)
        }
    except Exception as e:
        return {"status": "error", "message": f"备份失败: {str(e)}"}

def create_refactor_branch(branch_name):
    """创建重构分支"""
    try:
        import subprocess
        result = subprocess.run(
            ['git', 'checkout', '-b', branch_name],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            return {"status": "ok", "branch": branch_name}
        else:
            return {"status": "error", "message": result.stderr}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def merge_refactor(branch_name, delete_branch=True):
    """合并重构分支"""
    try:
        import subprocess
        # 切换到主分支
        subprocess.run(['git', 'checkout', 'main'], check=True, capture_output=True)
        
        # 合并
        result = subprocess.run(
            ['git', 'merge', branch_name],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # 删除分支（可选）
            if delete_branch:
                subprocess.run(['git', 'branch', '-d', branch_name], capture_output=True)
            return {"status": "ok", "message": f"分支 {branch_name} 已合并"}
        else:
            return {"status": "error", "message": result.stderr}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def validate_before_refactor(file_path):
    """重构前验证"""
    try:
        src = Path(file_path)
        if not src.exists():
            return {"status": "error", "message": "文件不存在"}
        
        # 检查语法（Python文件）
        if src.suffix == '.py':
            import py_compile
            try:
                py_compile.compile(str(src), doraise=True)
                return {"status": "ok", "message": "语法检查通过"}
            except py_compile.PyCompileError as e:
                return {"status": "error", "message": f"语法错误: {str(e)}"}
        
        return {"status": "ok", "message": "无需语法检查"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python refactor.py <command> [参数...]")
        print("命令:")
        print("  backup <file> [backup_dir]  - 备份文件")
        print("  branch <name>              - 创建重构分支")
        print("  merge <branch> [--keep]    - 合并重构分支")
        print("  validate <file>            - 重构前验证")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "backup" and len(sys.argv) > 2:
        file_path = sys.argv[2]
        backup_dir = sys.argv[3] if len(sys.argv) > 3 else None
        result = backup_file(file_path, backup_dir)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "branch" and len(sys.argv) > 2:
        branch_name = sys.argv[2]
        result = create_refactor_branch(branch_name)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "merge" and len(sys.argv) > 2:
        branch_name = sys.argv[2]
        delete = "--keep" not in sys.argv
        result = merge_refactor(branch_name, delete_branch=delete)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "validate" and len(sys.argv) > 2:
        file_path = sys.argv[2]
        result = validate_before_refactor(file_path)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    else:
        print(f"未知命令: {command}")
        sys.exit(1)
