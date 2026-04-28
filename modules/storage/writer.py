#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 文件写入模块
负责写入各类文件，集成 qclaw-text-file 技能
"""

from pathlib import Path
import subprocess
import json
import sys

class Writer:
    """文件写入器"""
    
    def __init__(self, base_path=None, skill_dir=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        # qclaw-text-file 技能路径
        self.skill_dir = skill_dir or r"C:\Program Files\QClaw\resources\openclaw\config\skills\qclaw-text-file"
        
    def write_file(self, content, file_path, encoding=None, platform=None):
        """写入文件（通过 qclaw-text-file 脚本）"""
        try:
            # 写临时文件
            temp_file = self.base_path / "_tmp_write.txt"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 构建命令
            script_path = Path(self.skill_dir) / "scripts" / "write_file.py"
            cmd = [
                "python", str(script_path),
                "--path", str(file_path),
                "--content-file", str(temp_file)
            ]
            
            if encoding:
                cmd.extend(["--encoding", encoding])
            if platform:
                cmd.extend(["--platform", platform])
            
            # 执行脚本
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            # 清理临时文件
            if temp_file.exists():
                temp_file.unlink()
            
            if result.returncode == 0:
                return json.loads(result.stdout)
            else:
                return {
                    "status": "error",
                    "message": result.stderr or result.stdout
                }
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"写入失败: {str(e)}"
            }
    
    def append_file(self, content, file_path, encoding=None):
        """追加内容到文件"""
        try:
            # 写临时文件
            temp_file = self.base_path / "_tmp_append.txt"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 构建命令（带 --append 参数）
            script_path = Path(self.skill_dir) / "scripts" / "write_file.py"
            cmd = [
                "python", str(script_path),
                "--path", str(file_path),
                "--content-file", str(temp_file),
                "--append"
            ]
            
            if encoding:
                cmd.extend(["--encoding", encoding])
            
            # 执行脚本
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            # 清理临时文件
            if temp_file.exists():
                temp_file.unlink()
            
            if result.returncode == 0:
                return json.loads(result.stdout)
            else:
                return {
                    "status": "error",
                    "message": result.stderr or result.stdout
                }
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"追加失败: {str(e)}"
            }

if __name__ == "__main__":
    writer = Writer()
    
    if len(sys.argv) > 2:
        command = sys.argv[1]
        file_path = sys.argv[2]
        
        if command == "write":
            content = sys.stdin.read() if not sys.stdin.isatty() else "测试内容"
            result = writer.write_file(content, file_path)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "append":
            content = sys.stdin.read() if not sys.stdin.isatty() else "\n追加的内容"
            result = writer.append_file(content, file_path)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"未知命令: {command}")
    else:
        print("用法: python writer.py [write|append] <文件路径>")
