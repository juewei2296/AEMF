#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 历史查询模块
查询 Git 历史记录
"""

import subprocess
import json
from pathlib import Path
from datetime import datetime

class History:
    """历史查询器"""
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        
    def _run_git(self, args):
        """执行 Git 命令（强制UTF-8解码）"""
        try:
            result = subprocess.run(
                ['git'] + args,
                cwd=str(self.base_path),
                capture_output=True,
                encoding='utf-8'  # 强制使用UTF-8解码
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
    
    def get_commits(self, max_count=20, since=None, until=None, author=None):
        """获取提交历史"""
        args = ['log', '--pretty=format:%H|%an|%ae|%ad|%s', '--date=iso']
        
        if max_count:
            args.extend(['-n', str(max_count)])
        if since:
            args.extend(['--since', since])
        if until:
            args.extend(['--until', until])
        if author:
            args.extend(['--author', author])
        
        result = self._run_git(args)
        if result['returncode'] == 0:
            commits = []
            for line in result['stdout'].split('\n'):
                if not line.strip():
                    continue
                parts = line.split('|', 4)
                if len(parts) == 5:
                    commits.append({
                        'hash': parts[0],
                        'author': parts[1],
                        'email': parts[2],
                        'date': parts[3],
                        'message': parts[4]
                    })
            return {
                'status': 'ok',
                'commits': commits,
                'count': len(commits)
            }
        return {'status': 'error', 'message': result['stderr']}
    
    def get_commit(self, commit_hash):
        """获取单个提交的详细信息"""
        args = ['show', '--pretty=format:%H|%an|%ae|%ad|%s', '--date=iso', commit_hash]
        result = self._run_git(args)
        if result['returncode'] == 0:
            lines = result['stdout'].split('\n')
            if lines:
                parts = lines[0].split('|', 4)
                if len(parts) == 5:
                    return {
                        'status': 'ok',
                        'commit': {
                            'hash': parts[0],
                            'author': parts[1],
                            'email': parts[2],
                            'date': parts[3],
                            'message': parts[4]
                        },
                        'diff': '\n'.join(lines[1:]) if len(lines) > 1 else ''
                    }
        return {'status': 'error', 'message': result['stderr']}
    
    def get_file_history(self, file_path, max_count=10):
        """获取文件的变更历史"""
        args = ['log', '--pretty=format:%H|%an|%ad|%s', '--date=iso', '-n', str(max_count), '--', file_path]
        result = self._run_git(args)
        if result['returncode'] == 0:
            commits = []
            for line in result['stdout'].split('\n'):
                if not line.strip():
                    continue
                parts = line.split('|', 3)
                if len(parts) == 4:
                    commits.append({
                        'hash': parts[0],
                        'author': parts[1],
                        'date': parts[2],
                        'message': parts[3]
                    })
            return {
                'status': 'ok',
                'file': file_path,
                'commits': commits,
                'count': len(commits)
            }
        return {'status': 'error', 'message': result['stderr']}

if __name__ == '__main__':
    import sys
    history = History()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == 'commits':
            max_count = int(sys.argv[2]) if len(sys.argv) > 2 else 20
            result = history.get_commits(max_count=max_count)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        elif command == 'commit':
            if len(sys.argv) > 2:
                commit_hash = sys.argv[2]
                result = history.get_commit(commit_hash)
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                print("请提供提交哈希")
        elif command == 'file':
            if len(sys.argv) > 2:
                file_path = sys.argv[2]
                max_count = int(sys.argv[3]) if len(sys.argv) > 3 else 10
                result = history.get_file_history(file_path, max_count=max_count)
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                print("请提供文件路径")
        else:
            print(f"未知命令: {command}")
    else:
        print("用法: python history.py [commits|commit|file] [参数...]")
