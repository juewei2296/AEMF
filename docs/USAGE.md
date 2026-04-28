# AEMF 使用文档

**Architecture Evolution Management Framework (AEMF)**  
文件驱动 · Git 管理 · 模块化设计

---

## 🎯 项目简介

AEMF 是一个**系统架构管理框架**，特点是：
- ✅ **随时可重构** — 模块化设计，每个组件独立
- ✅ **完整历史** — 所有变更通过 Git 记录
- ✅ **每步可查询** — `History` 模块提供查询接口
- ✅ **资料完整** — 架构/变更/决策文档分离管理

---

## 📂 目录结构

```
AEMF/
├── docs/                      # 文档目录
│   ├── ARCHITECTURE.md      # 架构设计（含 ADR 决策记录）
│   ├── CHANGELOG.md         # 变更日志
│   ├── DECISIONS.md        # 决策记录
│   └── USAGE.md            # 使用文档（本文件）
├── modules/                 # 核心模块
│   ├── core/               # 核心功能
│   │   ├── lifecycle.py    # 生命周期管理
│   │   ├── validator.py    # 文件验证
│   │   └── indexer.py     # 文件索引
│   ├── storage/            # 存储层
│   │   ├── reader.py      # 文件读取
│   │   └── writer.py      # 文件写入
│   └── versioning/        # 版本控制
│       ├── git_wrapper.py  # Git 操作封装
│       ├── history.py      # 历史查询
│       └── diff.py        # 差异对比
├── scripts/                 # 脚本工具
│   ├── init.py            # 初始化项目
│   ├── query.py           # 查询历史
│   ├── refactor.py        # 重构辅助
│   └── backup.py         # 备份管理
├── history/                # 历史数据
│   └── file_index.json   # 文件索引（自动生成）
├── test_all.py            # 模块功能测试
└── README.md             # 项目说明
```

---

## 🚀 快速开始

### 1. 检查项目状态

```bash
cd C:\Users\ssaa\.qclaw\workspace\AEMF

# 检查生命周期状态
python -m modules.core.lifecycle status

# 验证项目结构
python -m modules.core.validator structure

# 查看 Git 状态
python -m modules.versioning.git_wrapper status
```

### 2. 构建文件索引

```bash
# 扫描并索引所有文件
python -m modules.core.indexer build .

# 搜索特定文件
python -m modules.core.indexer search "lifecycle" ".py"
```

### 3. 查询历史记录

```bash
# 查看最近 5 次提交
python -m modules.versioning.history commits 5

# 查看特定提交的详细信息
python -m modules.versioning.history commit <hash>

# 查看某个文件的变更历史
python -m modules.versioning.history file "README.md" 10
```

### 4. 运行完整测试

```bash
# 运行所有模块测试（7个核心模块）
python test_all.py
```

---

## 📖 模块使用指南

### Lifecycle — 生命周期管理

```python
from modules.core.lifecycle import Lifecycle

lc = Lifecycle()
status = lc.get_status()
print(status)
# 输出: {'project': 'AEMF', 'structure': 'ok', 'git': 'initialized', ...}
```

**主要方法**：
- `get_status()` — 获取项目状态
- `check_structure()` — 检查目录结构
- `init_project(name)` — 初始化新项目

---

### Validator — 文件验证

```python
from modules.core.validator import Validator

val = Validator()

# 验证整个项目
result = val.validate_project('.')
print(result)
# 输出: {'valid': True, 'path': '...', 'modules': [...], 'errors': [...]}

# 验证文件编码
result = val.validate_encoding('README.md')
```

**主要方法**：
- `validate_project(path)` — 验证项目结构
- `validate_structure()` — 验证目录结构
- `validate_encoding(file_path)` — 验证文件编码（UTF-8）
- `validate_all()` — 执行全部验证

---

### Indexer — 文件索引

```python
from modules.core.indexer import Indexer

idx = Indexer()

# 构建索引
result = idx.build_index('.')
print(result)
# 输出: {'status': 'ok', 'count': 106, 'index_path': '...'}

# 搜索文件
result = idx.search(keyword='lifecycle', extension='.py')
```

**主要方法**：
- `build_index(path)` — 构建文件索引
- `search(keyword, extension)` — 搜索文件

---

### History — 历史查询

```python
from modules.versioning.history import History

hist = History('.')

# 获取提交历史
result = hist.get_commits(max_count=5)
print(result)
# 输出: {'status': 'ok', 'commits': [...], 'count': 5}

# 查看单个提交
result = hist.get_commit('abc123')

# 查看文件历史
result = hist.get_file_history('README.md', max_count=10)
```

**主要方法**：
- `get_commits(max_count, since, until, author)` — 获取提交历史
- `get_commit(commit_hash)` — 获取单个提交详情
- `get_file_history(file_path, max_count)` — 获取文件变更历史

---

### GitWrapper — Git 操作封装

```python
from modules.versioning.git_wrapper import GitWrapper

gw = GitWrapper('.')

# 获取状态
status = gw.get_status()
print(status)
# 输出: {'status': 'ok', 'branch': 'master', 'commit_count': 4, ...}

# 查看差异
diff = gw.diff('README.md')

# 添加并提交
gw.add('.')
gw.commit('feat: 添加新功能')
```

**主要方法**：
- `get_status()` — 获取 Git 状态（分支、提交数、工作区状态）
- `init()` — 初始化仓库
- `status()` — 查看工作区状态
- `add(files)` — 添加文件到暂存区
- `commit(message)` — 提交变更
- `log(max_count, oneline)` — 查看提交历史
- `diff(file_path)` — 查看差异

---

### Reader — 文件读取

```python
from modules.storage.reader import Reader

reader = Reader()

# 读取文件内容
content = reader.read_file('README.md')
print(len(content))  # 输出: 803

# 读取为文本（带状态信息）
result = reader.read_text('README.md')

# 读取 JSON 文件
result = reader.read_json('history/file_index.json')

# 按行读取
result = reader.read_lines('README.md', max_lines=50)
```

**主要方法**：
- `read_file(file_path)` — 读取文件内容（返回字符串）
- `read_text(file_path)` — 读取文本文件（返回字典，含状态信息）
- `read_json(file_path)` — 读取 JSON 文件
- `read_lines(file_path, max_lines)` — 按行读取文件

---

### Writer — 文件写入

```python
from modules.storage.writer import Writer

writer = Writer()

# 写入文件（自动使用 qclaw-text-file 脚本）
result = writer.write_file('output.txt', 'Hello, AEMF!')

# 写入 JSON
import json
data = {'name': 'AEMF', 'version': '1.0'}
result = writer.write_json('data.json', data)

# 追加内容
result = writer.append_file('log.txt', 'New log entry\n')
```

**主要方法**：
- `write_file(path, content)` — 写入文件（集成 qclaw-text-file）
- `write_json(path, data)` — 写入 JSON 文件
- `append_file(path, content)` — 追加内容到文件
- `copy_file(src, dst)` — 复制文件

---

### Diff — 差异对比

```python
from modules.versioning.diff import Diff

diff = Diff('.')

# 对比两个提交
result = diff.compare_commits('HEAD~1', 'HEAD')

# 对比两个文件
result = diff.diff_files('file1.txt', 'file2.txt')

# 查看文件在某个提交中的内容
result = diff.diff_file_in_commit('README.md', 'abc123')
```

**主要方法**：
- `compare_commits(commit1, commit2)` — 对比两个提交的差异
- `diff_files(file1, file2)` — 对比两个文件
- `diff_file_in_commit(file_path, commit_hash)` — 查看文件在提交中的变更

---

## 🧪 测试与验证

### 运行完整测试

```bash
cd C:\Users\ssaa\.qclaw\workspace\AEMF
python test_all.py
```

**测试覆盖**：
- ✅ Lifecycle 模块
- ✅ Validator 模块
- ✅ Indexer 模块
- ✅ History 模块
- ✅ GitWrapper 模块
- ✅ Reader 模块
- ✅ Diff 模块

### 查看测试详情

测试脚本 `test_all.py` 会自动：
1. 导入所有模块
2. 调用主要方法
3. 验证返回结果
4. 输出 PASS/FAIL 状态

---

## 📝 Git 工作流

### 查看提交历史

```bash
cd C:\Users\ssaa\.qclaw\workspace\AEMF
git log --oneline

# 输出:
# d3fd772 fix: 修复模块接口，使测试全部通过（7/7）
# da8da92 fix: 修复history模块编码问题，强制UTF-8解码Git输出
# 563a471 feat: 添加核心模块和脚本工具
# b927224 chore: 移除临时文件
# 0b57e9c feat: 初始化AEMF项目
```

### 查看文件变更

```bash
# 查看工作区变更
git status

# 查看暂存区差异
git diff --staged

# 查看某个文件的历史
git log --oneline -- README.md
```

---

## 🔧 扩展开发

### 添加新模块

1. 在 `modules/` 对应目录下创建新模块文件
2. 遵循现有模块的接口规范（参考 `Lifecycle` 或 `Validator`）
3. 更新 `test_all.py` 添加对应测试
4. 提交到 Git

### 添加新脚本

1. 在 `scripts/` 目录下创建新脚本
2. 导入需要的模块
3. 添加命令行接口
4. 更新文档

---

## 📚 参考文档

- **架构设计**：`docs/ARCHITECTURE.md`（含 4 个 ADR 决策记录）
- **变更日志**：`docs/CHANGELOG.md`
- **决策记录**：`docs/DECISIONS.md`
- **项目说明**：`README.md`

---

## ❓ 常见问题

### Q: 为什么要用 UTF-8 编码？
**A**: Windows 默认 GBK 编码无法处理多语言字符。AEMF 强制使用 UTF-8，确保跨平台兼容性。

### Q: 如何备份项目？
**A**: 由于使用 Git 管理，可以直接 clone 或 copy 整个目录。也可以运行 `scripts/backup.py`（待实现）。

### Q: 如何回滚到某个版本？
**A**: 使用 Git 命令：
```bash
git log --oneline  # 找到目标提交哈希
git checkout <hash>  # 切换到该提交
git checkout master  # 返回最新版本
```

### Q: 模块接口在哪里定义？
**A**: 每个模块的接口在其类定义中。参考 `test_all.py` 中的测试用例，了解如何调用。

---

## 🎉 总结

AEMF 提供了一个**文件驱动、Git 管理、模块化**的系统架构框架。

**核心优势**：
- ✅ 不依赖 AI 记忆，所有信息存储在文件中
- ✅ 完整的历史追溯能力（Git + History 模块）
- ✅ 随时可重构的模块化设计
- ✅ 清晰的文档和决策记录

**下一步**：
1. 编写更多测试用例
2. 添加监控和告警模块
3. 集成到 OpenClaw 技能系统
4. 实现自动化 CI/CD 流程

---

**项目位置**：`C:\Users\ssaa\.qclaw\workspace\AEMF\`  
**Git 状态**：master 分支，4 次提交  
**测试状态**：7/7 模块通过 ✅
