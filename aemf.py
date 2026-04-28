#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 命令行工具
OpenClaw Skill 封装
"""

import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime

PROJECT_PATH = Path(__file__).parent.absolute()

class AEMFCLI:
    """AEMF 命令行工具"""
    
    def __init__(self):
        self.project_path = PROJECT_PATH
    
    def run_command(self, command):
        """运行命令"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=str(self.project_path),
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='ignore'
            )
            return result
        except Exception as e:
            print(f"命令执行失败: {e}")
            return None
    
    def cmd_status(self):
        """查看项目状态"""
        print("\n=== AEMF 项目状态 ===")
        print(f"项目路径: {self.project_path}")
        
        # Git 状态
        result = self.run_command("git log --oneline -10")
        if result and result.stdout:
            commits = result.stdout.strip().split('\n')
            print(f"\n最近提交 ({len(commits)} 条):")
            for commit in commits[:5]:
                print(f"  {commit}")
        
        # 测试状态
        print("\n运行测试...")
        result = self.run_command("python test_all.py")
        if result and result.returncode == 0:
            print("  [OK] 核心模块测试通过")
        else:
            print("  [FAIL] 核心模块测试失败")
        
        result = self.run_command("python test_monitor_alert.py")
        if result and result.returncode == 0:
            print("  [OK] 监控模块测试通过")
        else:
            print("  [FAIL] 监控模块测试失败")
        
        print("\n项目状态: 正常")
    
    def cmd_test(self):
        """运行测试"""
        print("\n=== 运行 AEMF 测试 ===")
        
        result = self.run_command("python ci.py all")
        if result and result.returncode == 0:
            print("\n[OK] 所有测试通过")
        else:
            print("\n[FAIL] 测试失败")
    
    def cmd_modules(self):
        """查看模块列表"""
        print("\n=== AEMF 模块列表 ===")
        
        modules_dir = self.project_path / "modules"
        total = 0
        
        for category in modules_dir.iterdir():
            if category.is_dir():
                print(f"\n[{category.name}]")
                count = len(list(category.glob("*.py")))
                total += count
                for module_file in category.glob("*.py"):
                    if module_file.stem != "__init__":
                        print(f"  - {module_file.stem}")
        
        print(f"\n总计: {total} 个模块")
    
    def cmd_commits(self):
        """查看最近提交"""
        print("\n=== AEMF Git 提交历史 ===")
        
        result = self.run_command("git log --oneline -10")
        if result and result.stdout:
            print(result.stdout)
    
    def cmd_web(self):
        """打开 Web UI"""
        import webbrowser
        web_path = self.project_path / "web" / "index.html"
        if web_path.exists():
            print(f"\n打开 Web UI: {web_path}")
            webbrowser.open(f"file:///{web_path}")
        else:
            print(f"\n[FAIL] Web UI 不存在: {web_path}")
    
    def cmd_help(self):
        """显示帮助"""
        print("""
AEMF 命令行工具

用法: python aemf.py [命令]

命令:
  status   - 查看项目状态
  test     - 运行测试
  modules  - 查看模块列表
  commits  - 查看最近提交
  web      - 打开 Web UI
  help     - 显示帮助

示例:
  python aemf.py status
  python aemf.py test
  python aemf.py modules
""")

def main():
    cli = AEMFCLI()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "status":
            cli.cmd_status()
        elif command == "test":
            cli.cmd_test()
        elif command == "modules":
            cli.cmd_modules()
        elif command == "commits":
            cli.cmd_commits()
        elif command == "web":
            cli.cmd_web()
        else:
            cli.cmd_help()
    else:
        cli.cmd_help()

if __name__ == "__main__":
    main()
