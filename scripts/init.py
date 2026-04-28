#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 初始化脚本
快速初始化 AEMF 项目
"""

import os
import sys
from pathlib import Path

def init_project(project_name="AEMF", base_path=None):
    """初始化项目"""
    base = Path(base_path) if base_path else Path.cwd() / project_name
    
    # 创建目录结构
    dirs = [
        base / "docs",
        base / "modules" / "core",
        base / "modules" / "storage",
        base / "modules" / "versioning",
        base / "scripts",
        base / "history"
    ]
    
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f"✓ 创建目录: {d}")
    
    # 创建 .gitignore
    gitignore = base / ".gitignore"
    gitignore_content = """# 临时文件
_tmp_*.txt
*.tmp
*.temp

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/

# 日志文件
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
Thumbs.db
Desktop.ini
.DS_Store
"""
    with open(gitignore, 'w', encoding='utf-8') as f:
        f.write(gitignore_content)
    print(f"✓ 创建文件: {gitignore}")
    
    # 初始化 Git 仓库
    try:
        import subprocess
        subprocess.run(['git', 'init'], cwd=str(base), check=True)
        subprocess.run(['git', 'config', 'user.name', 'JueWei'], cwd=str(base), check=True)
        subprocess.run(['git', 'config', 'user.email', 'juewei@localhost'], cwd=str(base), check=True)
        print(f"✓ 初始化 Git 仓库")
    except Exception as e:
        print(f"⚠ Git 初始化失败: {e}")
    
    print(f"\n✅ 项目 {project_name} 初始化完成")
    print(f"路径: {base}")
    return str(base)

if __name__ == "__main__":
    project_name = sys.argv[1] if len(sys.argv) > 1 else "AEMF"
    base_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    init_project(project_name, base_path)
