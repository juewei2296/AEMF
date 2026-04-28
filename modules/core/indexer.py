#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 文件索引模块
建立文件索引，支持快速查询
"""

import os
from pathlib import Path
import json
from datetime import datetime

class Indexer:
    """文件索引器"""
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.index_file = self.base_path / "history" / "file_index.json"
        
    def build_index(self, path=None):
        """构建文件索引"""
        scan_path = Path(path) if path else self.base_path
        
        index = {
            "version": "1.0",
            "created_at": datetime.now().isoformat(),
            "base_path": str(scan_path),
            "files": {}
        }
        
        # 扫描所有文件
        for file_path in scan_path.rglob("*"):
            if file_path.is_file() and not file_path.name.startswith('.'):
                rel_path = str(file_path.relative_to(scan_path))
                
                stat = file_path.stat()
                index["files"][rel_path] = {
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "extension": file_path.suffix
                }
        
        # 保存索引
        self.index_file.parent.mkdir(exist_ok=True)
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
            
        return {
            "status": "ok",
            "count": len(index["files"]),
            "index_path": str(self.index_file)
        }
    
    def search(self, keyword=None, extension=None):
        """搜索文件"""
        if not self.index_file.exists():
            return {"status": "error", "message": "索引不存在，请先运行 build_index"}
            
        with open(self.index_file, 'r', encoding='utf-8') as f:
            index = json.load(f)
            
        results = []
        for file_path, meta in index["files"].items():
            # 关键词过滤
            if keyword and keyword.lower() not in file_path.lower():
                continue
                
            # 扩展名过滤
            if extension and meta["extension"] != extension:
                continue
                
            results.append({
                "path": file_path,
                "size": meta["size"],
                "modified": meta["modified"]
            })
        
        return {
            "status": "ok",
            "count": len(results),
            "results": results
        }

if __name__ == "__main__":
    import sys
    indexer = Indexer()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "build":
            path = sys.argv[2] if len(sys.argv) > 2 else None
            result = indexer.build_index(path)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == "search":
            keyword = sys.argv[2] if len(sys.argv) > 2 else None
            extension = sys.argv[3] if len(sys.argv) > 3 else None
            result = indexer.search(keyword=keyword, extension=extension)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"未知命令: {command}")
    else:
        print("用法: python indexer.py [build|search] [path|keyword] [extension]")
