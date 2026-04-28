# AEMF - Architecture Evolution Management Framework

系统架构演进管理框架

## 项目目标

创建一个文件驱动、Git版本控制、可随时重构的系统架构管理系统。

## 核心设计原则

1. **文件驱动** - 所有信息存储在文件中，不依赖任何人的记忆
2. **Git版本控制** - 保留完整历史，每步可查询
3. **随时重构** - 模块化设计，支持独立重构
4. **资料完整** - 架构设计、变更记录、决策日志分离管理

## 目录结构

```
AEMF/
├── docs/              # 文档目录
│   ├── ARCHITECTURE.md   # 架构设计
│   ├── CHANGELOG.md      # 变更日志
│   └── DECISIONS.md      # 决策记录
├── modules/           # 模块目录
│   ├── core/             # 核心模块
│   ├── storage/          # 存储模块
│   └── versioning/       # 版本控制模块
├── scripts/           # 脚本目录
└── history/          # 历史记录目录（Git仓库）
```

## 使用方式

1. 查看架构：`cat docs/ARCHITECTURE.md`
2. 查看变更：`cat docs/CHANGELOG.md`
3. 查看决策：`cat docs/DECISIONS.md`
4. 查询历史：`git log --oneline`

## 创建时间

2026-04-28 12:10 (Asia/Shanghai)

## 负责人

QClaw Agent (觉微)
