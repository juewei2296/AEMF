#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 差异对比模块
对比文件或提交之间的差异
"""

import subprocess
import json
from pathlib import Path

class Diff:
    """差异对比器"""
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        
    def _run_git(self, args):
        """执行 Git 命令"""
        try:
            result = subprocess.run(
                ['git'] + args,
                cwd=str(self.base_path),
                capture_output=True,
                text=True
            )
            return {
                'returncode': result.returncode,
                'stdout': result.stdout.strip(),
                'stderr': result.stderr.strip()
            }
        except Exception as e:
            return {
                'returncode': -1,
                'stdout': '',
                'stderr': str(e)
            }
    
    def compare_commits(self, commit1, commit2=None):
        """对比两个提交的差异（测试接口）"""
        args = ['diff']
        if commit2:
            args.extend([commit1, commit2])
        else:
            args.append(commit1)
        
        result = self._run_git(args)
        if result['returncode'] == 0:
            return {
                'status': 'ok',
                'commit1': commit1,
                'commit2': commit2 or 'current',
                'diff': result['stdout']
            }
        return {'status': 'error', 'message': result['stderr']}
    
    def diff_files(self, file_path1, file_path2):
        """对比两个文件的差异"""
        try:
            with open(file_path1, 'r', encoding='utf-8') as f:
                content1 = f.readlines()
            with open(file_path2, 'r', encoding='utf-8') as f:
                content2 = f.readlines()
            
            # 简单差异对比（实际应该用 difflib）
            lines1 = set(content1)
            lines2 = set(content2)
            
            added = lines2 - lines1
            removed = lines1 - lines2
            
            return {
                'status': 'ok',
                'file1': file_path1,
                'file2': file_path2,
                'added': len(added),
                'removed': len(removed),
                'added_lines': list(added)[:10],  # 只显示前10行
                'removed_lines': list(removed)[:10]
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f"对比失败: {str(e)}"
            }
    
    def diff_file_in_commit(self, file_path, commit_hash):
        """查看文件在某个提交中的变更"""
        args = ['show', f"{commit_hash}:{file_path}"]
        result = self._run_git(args)
        
        if result['returncode'] == 0:
            return {
                'status': 'ok',
                'file': file_path,
                'commit': commit_hash,
                'content': result['stdout']
            }
        return {'status': 'error', 'message': result['stderr']}

if __name__ == '__main__':
    import sys
    diff = Diff()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == 'files' and len(sys.argv) > 3:
            result = diff.diff_files(sys.argv[2], sys.argv[3])
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == 'commits' and len(sys.argv) > 2:
            commit1 = sys.argv[2]
            commit2 = sys.argv[3] if len(sys.argv) > 3 else None
            result = diff.compare_commits(commit1, commit2)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == 'file' and len(sys.argv) > 3:
            file_path = sys.argv[2]
            commit_hash = sys.argv[3]
            result = diff.diff_file_in_commit(file_path, commit_hash)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"未知命令: {command}")
    else:
        print("用法: python diff.py [files|commits|file] [参数...]")
