#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF Git 操作封装模块
提供 Git 命令的 Python 封装
"""

import subprocess
import json
from pathlib import Path
from datetime import datetime

class GitWrapper:
    """Git 命令封装器"""
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path) if base_path else Path.cwd()
        
    def _run_git(self, args, capture=True):
        """执行 Git 命令"""
        try:
            result = subprocess.run(
                ['git'] + args,
                cwd=str(self.base_path),
                capture_output=capture,
                text=True
            )
            return {
                'returncode': result.returncode,
                'stdout': result.stdout.strip() if capture else '',
                'stderr': result.stderr.strip() if capture else ''
            }
        except Exception as e:
            return {
                'returncode': -1,
                'stdout': '',
                'stderr': str(e)
            }
    
    def get_status(self):
        """获取 Git 状态（测试接口）"""
        # 检查是否在 Git 仓库中
        result = self._run_git(['rev-parse', '--is-inside-work-tree'])
        if result['returncode'] != 0:
            return {
                'status': 'not_a_repo',
                'branch': None,
                'commit_count': 0
            }
        
        # 获取当前分支
        branch_result = self._run_git(['branch', '--show-current'])
        branch = branch_result['stdout'] if branch_result['returncode'] == 0 else 'unknown'
        
        # 获取提交数量
        count_result = self._run_git(['rev-list', '--count', 'HEAD'])
        commit_count = 0
        if count_result['returncode'] == 0:
            try:
                commit_count = int(count_result['stdout'])
            except:
                pass
        
        # 检查工作区状态
        status_result = self._run_git(['status', '--porcelain'])
        is_clean = status_result['returncode'] == 0 and len(status_result['stdout']) == 0
        
        return {
            'status': 'ok',
            'branch': branch,
            'commit_count': commit_count,
            'is_clean': is_clean
        }
    
    def init(self):
        """初始化仓库"""
        return self._run_git(['init'])
    
    def status(self):
        """查看状态"""
        result = self._run_git(['status', '--porcelain'])
        if result['returncode'] == 0:
            files = [line.strip() for line in result['stdout'].split('\n') if line.strip()]
            return {
                'status': 'ok',
                'clean': len(files) == 0,
                'modified_files': files
            }
        return {'status': 'error', 'message': result['stderr']}
    
    def add(self, files=None):
        """添加文件到暂存区"""
        args = ['add']
        if files:
            if isinstance(files, str):
                files = [files]
            args.extend(files)
        else:
            args.append('.')
        return self._run_git(args)
    
    def commit(self, message):
        """提交变更"""
        return self._run_git(['commit', '-m', message])
    
    def log(self, max_count=10, oneline=True):
        """查看提交历史"""
        args = ['log']
        if oneline:
            args.append('--oneline')
        if max_count:
            args.extend(['-n', str(max_count)])
        
        result = self._run_git(args)
        if result['returncode'] == 0:
            commits = []
            if oneline:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        parts = line.strip().split(' ', 1)
                        if len(parts) == 2:
                            commits.append({
                                'hash': parts[0],
                                'message': parts[1]
                            })
            return {
                'status': 'ok',
                'commits': commits,
                'count': len(commits)
            }
        return {'status': 'error', 'message': result['stderr']}
    
    def diff(self, file_path=None):
        """查看差异"""
        args = ['diff']
        if file_path:
            args.append(file_path)
        result = self._run_git(args)
        if result['returncode'] == 0:
            return {
                'status': 'ok',
                'diff': result['stdout']
            }
        return {'status': 'error', 'message': result['stderr']}
    
    def tag(self, tag_name, message=None):
        """打标签"""
        args = ['tag']
        if message:
            args.extend(['-a', tag_name, '-m', message])
        else:
            args.append(tag_name)
        return self._run_git(args)
    
    def branch(self, branch_name=None, create=False):
        """分支操作"""
        args = ['branch']
        if branch_name:
            if create:
                args = ['checkout', '-b', branch_name]
            else:
                args.append(branch_name)
        result = self._run_git(args)
        if result['returncode'] == 0:
            return {'status': 'ok', 'output': result['stdout']}
        return {'status': 'error', 'message': result['stderr']}

if __name__ == '__main__':
    import sys
    wrapper = GitWrapper()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == 'status':
            print(json.dumps(wrapper.status(), indent=2, ensure_ascii=False))
        elif command == 'get_status':
            print(json.dumps(wrapper.get_status(), indent=2, ensure_ascii=False))
        elif command == 'log':
            max_count = int(sys.argv[2]) if len(sys.argv) > 2 else 10
            print(json.dumps(wrapper.log(max_count=max_count), indent=2, ensure_ascii=False))
        elif command == 'diff':
            file_path = sys.argv[2] if len(sys.argv) > 2 else None
            print(json.dumps(wrapper.diff(file_path), indent=2, ensure_ascii=False))
        else:
            print(f"未知命令: {command}")
    else:
        print("用法: python git_wrapper.py [status|get_status|log|diff]")
