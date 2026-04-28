# AEMF 架构设计文档

## 版本信息

- **版本**: v0.1.0 (初始化)
- **创建时间**: 2026-04-28 12:10
- **负责人**: QClaw Agent (觉微)

## 系统概述

AEMF (Architecture Evolution Management Framework) 是一个文件驱动的系统架构管理系统，支持版本控制、历史追溯和模块化重构。

## 核心架构

### 1. 文件存储层 (Storage Layer)

所有系统信息以文件形式存储，不依赖内存或数据库。

**文件类型**:
- Markdown文档 (.md) - 文档、日志、决策记录
- 脚本文件 (.py, .ps1, .bat) - 自动化脚本
- 配置文件 (.json, .yaml) - 系统配置

**编码规范**:
- Markdown/文本: UTF-8 (无 BOM)
- 脚本 (Windows): GBK (含中文时) / UTF-8 (无中文)
- 脚本 (跨平台): UTF-8

### 2. 版本控制层 (Versioning Layer)

使用 Git 进行版本控制，保留完整历史。

**分支策略**:
- `main` - 稳定版本
- `dev` - 开发版本
- `feature/*` - 功能分支

**提交规范**:
```
<type>(<scope>): <subject>

<body>

<footer>
```

类型 (type):
- `feat` - 新功能
- `fix` - 修复
- `docs` - 文档变更
- `refactor` - 重构
- `chore` - 构建/工具变更

### 3. 模块层 (Module Layer)

#### 3.1 核心模块 (core/)
负责系统核心功能。

**子模块**:
- `lifecycle.py` - 生命周期管理
- `validator.py` - 文件验证
- `indexer.py` - 文件索引

#### 3.2 存储模块 (storage/)
负责文件读写和编码处理。

**子模块**:
- `reader.py` - 文件读取
- `writer.py` - 文件写入 (集成 qclaw-text-file)
- `encoder.py` - 编码检测与转换

#### 3.3 版本控制模块 (versioning/)
负责 Git 操作和版本管理。

**子模块**:
- `git_wrapper.py` - Git 命令封装
- `history.py` - 历史查询
- `diff.py` - 差异对比

### 4. 脚本层 (scripts/)

提供命令行工具，方便操作。

**脚本列表**:
- `init.py` - 初始化项目
- `query.py` - 查询历史/日志
- `refactor.py` - 重构辅助
- `backup.py` - 备份管理

## 数据流

```
用户输入
    ↓
scripts/ (命令行工具)
    ↓
modules/ (业务逻辑)
    ↓
docs/ + history/ (文件存储 + Git)
    ↓
输出结果
```

## 重构策略

### 原则
1. **向后兼容** - 重构不影响已有功能
2. **小步快跑** - 每次只改一个模块
3. **测试先行** - 重构前先验证
4. **文档同步** - 代码和文档一起更新

### 流程
1. 创建 feature 分支
2. 修改代码 + 更新文档
3. 本地测试验证
4. 提交到 Git
5. 合并到 main
6. 打标签 (tag)

## 查询能力

### 支持的查询
- 按时间查询: `git log --since="2026-04-01" --until="2026-04-28"`
- 按文件查询: `git log -- docs/ARCHITECTURE.md`
- 按关键词查询: `git log -S "重构"`
- 按作者查询: `git log --author="觉微"`

### 快速查询脚本
```bash
# 查询某文件的变更历史
python scripts/query.py --file docs/ARCHITECTURE.md

# 查询某段时间的所有变更
python scripts/query.py --since 2026-04-01 --until 2026-04-28

# 查询某关键词相关的所有提交
python scripts/query.py --keyword "重构"
```

## 扩展性设计

### 插件机制 (未来)
- 支持自定义模块
- 支持自定义脚本
- 支持自定义存储后端 (当前仅本地文件)

### API 接口 (未来)
- RESTful API 供外部调用
- WebSocket 实时推送变更

## 技术栈

- **语言**: Python 3.8+
- **版本控制**: Git
- **文档格式**: Markdown
- **编码处理**: qclaw-text-file 技能

## 下一步

1. ✅ 创建目录结构
2. ✅ 编写核心文档
3. ⏳ 初始化 Git 仓库
4. ⏳ 实现核心模块
5. ⏳ 编写脚本工具
6. ⏳ 测试验证
