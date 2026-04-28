#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 查询脚本
快速查询历史、日志、提交记录
"""

import sys
import json
from pathlib import Path

# 添加模块路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.versioning.history import History
from modules.core.indexer import Indexer

def query_commits(max_count=20):
    """查询提交历史"""
    history = History()
    result = history.get_commits(max_count=max_count)
    return result

def query_file_history(file_path, max_count=10):
    """查询文件历史"""
    history = History()
    result = history.get_file_history(file_path, max_count=max_count)
    return result

def query_commit(commit_hash):
    """查询单个提交"""
    history = History()
    result = history.get_commit(commit_hash)
    return result

def search_files(keyword=None, extension=None):
    """搜索文件"""
    indexer = Indexer()
    result = indexer.search(keyword=keyword, extension=extension)
    return result

def query_build_index():
    """构建文件索引"""
    indexer = Indexer()
    result = indexer.build_index()
    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python query.py <command> [参数...]")
        print("命令:")
        print("  commits [max_count]        - 查询提交历史")
        print("  file <file_path> [max]    - 查询文件历史")
        print("  commit <hash>              - 查询单个提交")
        print("  search [keyword] [ext]    - 搜索文件")
        print("  index                      - 构建文件索引")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "commits":
        max_count = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        result = query_commits(max_count=max_count)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "file":
        if len(sys.argv) < 3:
            print("错误: 请提供文件路径")
            sys.exit(1)
        file_path = sys.argv[2]
        max_count = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        result = query_file_history(file_path, max_count=max_count)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "commit":
        if len(sys.argv) < 3:
            print("错误: 请提供提交哈希")
            sys.exit(1)
        commit_hash = sys.argv[2]
        result = query_commit(commit_hash)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "search":
        keyword = sys.argv[2] if len(sys.argv) > 2 else None
        extension = sys.argv[3] if len(sys.argv) > 3 else None
        result = search_files(keyword=keyword, extension=extension)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    elif command == "index":
        result = query_build_index()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    else:
        print(f"未知命令: {command}")
        sys.exit(1)
