# 窗口 B 进展文档

> 最后更新：2026-03-28 23:25

## 当前阶段：Phase 0.5 已完成

## 已完成

### Phase 0：项目初始化
- 建立项目目录 `local-reality-map/`
- README.md + doc/DESIGN.md（设计文档）
- seed.json：10 个手工录入的核心节点

### Phase 0.5：扫盘导入
- `scan_workspace.py`：扫描 D:\AgentTeam-Workspace 全部一级目录
- 复用 `local-memory-governance` 的分类报告 + `_scan_summary.json`
- 生成 56 个节点（scan_result.json）
- `merge_nodes.py`：合并 seed + scan → all_nodes.json（66 个节点）

### 数据统计

| 状态 | 数量 | 说明 |
|------|------|------|
| active | 5 | 当前在用 |
| idle | 6 | 暂时没在用 |
| frozen | 40 | 明确暂停 |
| unknown | 9 | 待人工确认 |
| archived | 6 | 已归档 |
| **合计** | **66** | |

## 下一步：Phase 1 可视化入口

- FastAPI 后端 + SQLite
- React 前端（Vite）
- 3 个视图：总览地图、节点详情、待判列表

## 项目文件结构

```
local-reality-map/
├── README.md
├── doc/
│   ├── DESIGN.md
│   └── PROGRESS.md       ← 本文件
├── data/
│   ├── seed.json          # 10 个手工节点
│   ├── scan_result.json   # 56 个扫盘节点
│   └── all_nodes.json     # 66 个合并节点
└── scripts/
    ├── scan_workspace.py  # 扫盘脚本
    └── merge_nodes.py     # 合并脚本
```
