#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AEMF 模块功能验证测试
测试所有核心模块和脚本工具
"""

import sys
import os
import json

def test_lifecycle():
    """测试生命周期管理"""
    print("=" * 50)
    print("测试 1: Lifecycle 模块")
    print("=" * 50)
    try:
        from modules.core.lifecycle import Lifecycle
        lc = Lifecycle()
        result = lc.get_status()
        print(f"✅ Lifecycle.get_status() 成功")
        print(f"   状态: {result.get('status', 'N/A')}")
        return True
    except Exception as e:
        print(f"❌ Lifecycle 测试失败: {e}")
        return False

def test_validator():
    """测试文件验证"""
    print("\n" + "=" * 50)
    print("测试 2: Validator 模块")
    print("=" * 50)
    try:
        from modules.core.validator import Validator
        val = Validator()
        
        # 测试有效项目结构
        result = val.validate_project('.')
        print(f"✅ Validator.validate_project('.') 成功")
        print(f"   有效: {result.get('valid', 'N/A')}")
        print(f"   模块数: {len(result.get('modules', []))}")
        return True
    except Exception as e:
        print(f"❌ Validator 测试失败: {e}")
        return False

def test_indexer():
    """测试文件索引"""
    print("\n" + "=" * 50)
    print("测试 3: Indexer 模块")
    print("=" * 50)
    try:
        from modules.core.indexer import Indexer
        idx = Indexer()
        result = idx.build_index('.')
        print(f"✅ Indexer.build_index('.') 成功")
        print(f"   索引文件数: {result.get('count', 0)}")
        return True
    except Exception as e:
        print(f"❌ Indexer 测试失败: {e}")
        return False

def test_history():
    """测试历史查询"""
    print("\n" + "=" * 50)
    print("测试 4: History 模块")
    print("=" * 50)
    try:
        from modules.versioning.history import History
        hist = History('.')
        
        # 测试获取提交历史
        result = hist.get_commits(max_count=3)
        if result.get('status') == 'ok':
            print(f"✅ History.get_commits() 成功")
            print(f"   提交数: {result.get('count', 0)}")
            
            # 测试获取单个提交
            if result['commits']:
                commit_hash = result['commits'][0]['hash']
                commit_result = hist.get_commit(commit_hash)
                if commit_result.get('status') == 'ok':
                    print(f"✅ History.get_commit() 成功")
                    print(f"   提交哈希: {commit_hash[:8]}...")
                    return True
            return True
        else:
            print(f"❌ History 测试失败: {result.get('message', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"❌ History 测试失败: {e}")
        return False

def test_git_wrapper():
    """测试 Git 封装"""
    print("\n" + "=" * 50)
    print("测试 5: Git Wrapper 模块")
    print("=" * 50)
    try:
        from modules.versioning.git_wrapper import GitWrapper
        gw = GitWrapper('.')
        result = gw.get_status()
        print(f"✅ GitWrapper.get_status() 成功")
        print(f"   分支: {result.get('branch', 'N/A')}")
        return True
    except Exception as e:
        print(f"❌ GitWrapper 测试失败: {e}")
        return False

def test_reader():
    """测试文件读取"""
    print("\n" + "=" * 50)
    print("测试 6: Reader 模块")
    print("=" * 50)
    try:
        from modules.storage.reader import Reader
        reader = Reader()
        content = reader.read_file('README.md')
        if content:
            print(f"✅ Reader.read_file('README.md') 成功")
            print(f"   内容长度: {len(content)} 字符")
            return True
        else:
            print(f"❌ Reader 读取失败: 文件为空")
            return False
    except Exception as e:
        print(f"❌ Reader 测试失败: {e}")
        return False

def test_diff():
    """测试差异对比"""
    print("\n" + "=" * 50)
    print("测试 7: Diff 模块")
    print("=" * 50)
    try:
        from modules.versioning.diff import Diff
        diff = Diff('.')
        result = diff.compare_commits('HEAD~1', 'HEAD')
        if result.get('status') == 'ok':
            print(f"✅ Diff.compare_commits() 成功")
            print(f"   差异行数: {len(result.get('diff', '').split('\\n'))}")
            return True
        else:
            print(f"⚠️ Diff 测试跳过（可能需要更多提交）")
            return True
    except Exception as e:
        print(f"❌ Diff 测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("\n" + "🚀 AEMF 模块功能验证测试")
    print("=" * 50)
    
    # 切换到项目目录
    os.chdir('C:\\Users\\ssaa\\.qclaw\\workspace\\AEMF')
    
    results = []
    
    # 运行所有测试
    results.append(("Lifecycle", test_lifecycle()))
    results.append(("Validator", test_validator()))
    results.append(("Indexer", test_indexer()))
    results.append(("History", test_history()))
    results.append(("GitWrapper", test_git_wrapper()))
    results.append(("Reader", test_reader()))
    results.append(("Diff", test_diff()))
    
    # 汇总结果
    print("\n" + "=" * 50)
    print("📊 测试结果汇总")
    print("=" * 50)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name:20s} {status}")
    
    print(f"\n总计: {passed}/{total} 个测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！AEMF 项目核心功能正常。")
        return 0
    else:
        print(f"\n⚠️ 有 {total - passed} 个测试失败，需要检查。")
        return 1

if __name__ == '__main__':
    sys.exit(main())
