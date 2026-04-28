#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 自动化测试脚本
用于 CI/CD 集成或 Git 钩子
"""

import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime
import os

class CIRunner:
    """CI 运行器"""
    
    def __init__(self, project_path=None):
        if project_path:
            self.project_path = Path(project_path)
        else:
            # 自动检测项目路径（脚本所在目录）
            self.project_path = Path(__file__).parent.absolute()
        
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "project": "AEMF",
            "tests": [],
            "status": "unknown"
        }
    
    def run_command(self, command, name):
        """运行命令并记录结果"""
        print(f"运行: {name}")
        print(f"命令: {command}")
        print(f"工作目录: {self.project_path}")
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=str(self.project_path),
                capture_output=True,
                text=True,
                timeout=60
            )
            
            status = "pass" if result.returncode == 0 else "fail"
            test_result = {
                "name": name,
                "command": command,
                "returncode": result.returncode,
                "stdout": result.stdout[-500:] if len(result.stdout) > 500 else result.stdout,
                "stderr": result.stderr[-500:] if len(result.stderr) > 500 else result.stderr,
                "status": status
            }
            
            if result.returncode == 0:
                print(f"  [OK] {name} 通过")
            else:
                print(f"  [FAIL] {name} 失败 (退出码: {result.returncode})")
                if result.stderr:
                    print(f"  错误: {result.stderr[:200]}")
            
            self.results["tests"].append(test_result)
            return result.returncode == 0
            
        except subprocess.TimeoutExpired:
            print(f"  [FAIL] {name} 超时")
            self.results["tests"].append({
                "name": name,
                "command": command,
                "status": "timeout"
            })
            return False
        except Exception as e:
            print(f"  [FAIL] {name} 异常: {e}")
            self.results["tests"].append({
                "name": name,
                "command": command,
                "status": "error",
                "message": str(e)
            })
            return False
    
    def run_core_tests(self):
        """运行核心模块测试"""
        print("\n" + "="*50)
        print("运行核心模块测试 (test_all.py)")
        print("="*50)
        
        return self.run_command(
            "python test_all.py",
            "核心模块测试"
        )
    
    def run_monitor_tests(self):
        """运行监控模块测试"""
        print("\n" + "="*50)
        print("运行监控模块测试 (test_monitor_alert.py)")
        print("="*50)
        
        return self.run_command(
            "python test_monitor_alert.py",
            "监控模块测试"
        )
    
    def run_lint(self):
        """运行代码质量检查（如果可用）"""
        print("\n" + "="*50)
        print("运行代码质量检查")
        print("="*50)
        
        # 检查是否有 pylint 或 flake8
        for linter in ["pylint", "flake8"]:
            try:
                result = subprocess.run(
                    f"python -m {linter} --version",
                    shell=True,
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    print(f"  发现 {linter}，运行检查...")
                    return self.run_command(
                        f"python -m {linter} modules/ --exit-zero",
                        f"{linter} 代码检查"
                    )
            except Exception:
                continue
        
        print("  未安装 linter (pylint/flake8)，跳过代码检查")
        return True
    
    def run_all(self):
        """运行所有 CI 检查"""
        print("\n" + "="*50)
        print("AEMF CI/CD 自动化测试")
        print("="*50)
        print(f"项目路径: {self.project_path}")
        print(f"开始时间: {self.results['timestamp']}")
        
        # 运行所有测试
        core_ok = self.run_core_tests()
        monitor_ok = self.run_monitor_tests()
        lint_ok = self.run_lint()
        
        # 汇总结果
        total_tests = len(self.results["tests"])
        passed = sum(1 for t in self.results["tests"] if t["status"] == "pass")
        failed = total_tests - passed
        
        self.results["status"] = "success" if (core_ok and monitor_ok) else "failure"
        self.results["summary"] = {
            "total": total_tests,
            "passed": passed,
            "failed": failed,
            "core_tests": "pass" if core_ok else "fail",
            "monitor_tests": "pass" if monitor_ok else "fail",
            "lint": "pass" if lint_ok else "fail"
        }
        
        # 输出汇总
        print("\n" + "="*50)
        print("测试汇总")
        print("="*50)
        print(f"总测试数: {total_tests}")
        print(f"通过: {passed}")
        print(f"失败: {failed}")
        print(f"核心测试: {'通过' if core_ok else '失败'}")
        print(f"监控测试: {'通过' if monitor_ok else '失败'}")
        print(f"代码检查: {'通过' if lint_ok else '跳过'}")
        print(f"最终状态: {self.results['status'].upper()}")
        
        # 保存结果
        self.save_results()
        
        return core_ok and monitor_ok
    
    def save_results(self):
        """保存测试结果"""
        try:
            results_file = self.project_path / "history" / "ci_results.json"
            results_file.parent.mkdir(parents=True, exist_ok=True)
            
            # 读取历史结果
            history = []
            if results_file.exists():
                with open(results_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            
            history.append(self.results)
            
            # 只保留最近50次结果
            if len(history) > 50:
                history = history[-50:]
            
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
            
            print(f"\n测试结果已保存到: {results_file}")
            
        except Exception as e:
            print(f"保存结果失败: {e}")

if __name__ == "__main__":
    import sys
    
    # 使用脚本所在目录作为项目路径
    runner = CIRunner()
    
    # 支持命令行参数
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "core":
            success = runner.run_core_tests()
        elif command == "monitor":
            success = runner.run_monitor_tests()
        elif command == "lint":
            success = runner.run_lint()
        elif command == "all":
            success = runner.run_all()
        else:
            print(f"未知命令: {command}")
            print("用法: python ci.py [core|monitor|lint|all]")
            sys.exit(1)
    else:
        # 默认运行所有测试
        success = runner.run_all()
    
    # 退出码（0=成功，1=失败）
    sys.exit(0 if success else 1)
