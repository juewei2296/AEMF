#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 文件读取模块
负责读取各类文件内容
"""

from pathlib import Path
import json
import traceback

class Reader:
    """文件读取器"""
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        
    def read_file(self, file_path):
        """读取文件（测试接口）"""
        try:
            full_path = Path(file_path) if Path(file_path).is_absolute() else self.base_path / file_path
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except Exception as e:
            raise e
    
    def read_text(self, file_path):
        """读取文本文件"""
        try:
            full_path = Path(file_path) if Path(file_path).is_absolute() else self.base_path / file_path
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return {
                "status": "ok",
                "content": content,
                "path": str(full_path)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"读取失败: {str(e)}",
                "traceback": traceback.format_exc()
            }
    
    def read_json(self, file_path):
        """读取JSON文件"""
        try:
            full_path = Path(file_path) if Path(file_path).is_absolute() else self.base_path / file_path
            with open(full_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return {
                "status": "ok",
                "data": data,
                "path": str(full_path)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"读取JSON失败: {str(e)}"
            }
    
    def read_lines(self, file_path, max_lines=100):
        """按行读取文件"""
        try:
            full_path = Path(file_path) if Path(file_path).is_absolute() else self.base_path / file_path
            with open(full_path, 'r', encoding='utf-8') as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= max_lines:
                        break
                    lines.append(line.rstrip('\n'))
            return {
                "status": "ok",
                "lines": lines,
                "total_lines": len(lines),
                "path": str(full_path)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"按行读取失败: {str(e)}"
            }

if __name__ == "__main__":
    import sys
    reader = Reader()
    
    if len(sys.argv) > 2:
        command = sys.argv[1]
        file_path = sys.argv[2]
        
        if command == "text":
            result = reader.read_text(file_path)
            if result["status"] == "ok":
                print(result["content"])
            else:
                print(f"错误: {result['message']}")
        elif command == "json":
            result = reader.read_json(file_path)
            if result["status"] == "ok":
                print(json.dumps(result["data"], indent=2, ensure_ascii=False))
            else:
                print(f"错误: {result['message']}")
        elif command == "lines":
            max_lines = int(sys.argv[3]) if len(sys.argv) > 3 else 100
            result = reader.read_lines(file_path, max_lines)
            if result["status"] == "ok":
                for i, line in enumerate(result["lines"]):
                    print(f"{i+1}: {line}")
            else:
                print(f"错误: {result['message']}")
    else:
        print("用法: python reader.py [text|json|lines] <文件路径> [max_lines]")
