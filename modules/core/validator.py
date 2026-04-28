#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 文件验证模块
验证文件格式、编码、结构是否符合规范
"""

import os
from pathlib import Path
import json

class Validator:
    """文件验证器"""
    
    VALID_EXTENSIONS = ['.md', '.py', '.ps1', '.bat', '.json', '.yaml', '.yml']
    REQUIRED_DOCS = ['README.md', 'docs/ARCHITECTURE.md', 'docs/CHANGELOG.md', 'docs/DECISIONS.md']
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        
    def validate_structure(self):
        """验证目录结构"""
        results = {
            "status": "ok",
            "missing_dirs": [],
            "missing_files": [],
            "errors": []
        }
        
        # 检查必需目录
        required_dirs = ['docs', 'modules', 'scripts', 'history']
        for dir_name in required_dirs:
            dir_path = self.base_path / dir_name
            if not dir_path.exists():
                results["missing_dirs"].append(dir_name)
                
        # 检查必需文件
        for file_path in self.REQUIRED_DOCS:
            full_path = self.base_path / file_path
            if not full_path.exists():
                results["missing_files"].append(file_path)
                
        if results["missing_dirs"] or results["missing_files"]:
            results["status"] = "incomplete"
            
        return results
    
    def validate_project(self, path=None):
        """验证整个项目（测试接口）"""
        check_path = Path(path) if path else self.base_path
        
        result = {
            "valid": True,
            "path": str(check_path),
            "modules": [],
            "errors": []
        }
        
        # 检查核心模块是否存在
        core_modules = ['lifecycle', 'validator', 'indexer']
        for module in core_modules:
            module_path = check_path / "modules" / "core" / f"{module}.py"
            if module_path.exists():
                result["modules"].append(module)
            else:
                result["errors"].append(f"缺少模块: {module}")
                result["valid"] = False
        
        # 检查文档
        for doc in self.REQUIRED_DOCS:
            doc_path = check_path / doc
            if not doc_path.exists():
                result["errors"].append(f"缺少文档: {doc}")
                result["valid"] = False
                
        return result
    
    def validate_encoding(self, file_path):
        """验证文件编码（检查是否为UTF-8）"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                f.read()
            return {"status": "ok", "encoding": "utf-8"}
        except UnicodeDecodeError:
            return {"status": "error", "message": f"文件 {file_path} 不是有效的 UTF-8 编码"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def validate_all(self):
        """执行全部验证"""
        results = {
            "structure": self.validate_structure(),
            "files": {}
        }
        
        # 遍历所有文件检查编码
        for file_path in self.base_path.rglob('*'):
            if file_path.is_file() and file_path.suffix in self.VALID_EXTENSIONS:
                rel_path = str(file_path.relative_to(self.base_path))
                results["files"][rel_path] = self.validate_encoding(file_path)
                
        return results

if __name__ == "__main__":
    import sys
    validator = Validator()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "structure":
            result = validator.validate_structure()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "project":
            path = sys.argv[2] if len(sys.argv) > 2 else '.'
            result = validator.validate_project(path)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "all":
            result = validator.validate_all()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"未知命令: {command}")
    else:
        print("用法: python validator.py [structure|project|all]")
