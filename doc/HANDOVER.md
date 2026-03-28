# 窗口 B：本地现实地图 — 交接文档

> 本文档使用通用 Markdown，不依赖任何 AI 特有记忆格式（无 Claude memory / Antigravity brain / Codex context）。
> 任何 AI Agent 或人类开发者拿到此文档即可接手。

## 一、项目定位

**窗口 B = 本地现实地图**，是一个本地 Web 应用，用于可视化和管理用户电脑上的所有项目/工具/脚本。

**它不是：**
- 不是任务管理器
- 不是知识库
- 不是"窗口 A"（当前资格系统，在 `D:\AgentTeam-Workspace\Dev\Personnal session\` 下的另一个项目）

**它只做一件事：** 让用户一眼看到本地有什么、在哪里、什么状态。

## 二、项目位置

```
D:\AgentTeam-Workspace\Dev\Personnal session\local-reality-map\
```

## 三、目录结构

```
local-reality-map/
├── data/
│   ├── seed.json          # 10 个手工录入的核心节点
│   ├── scan_result.json   # 56 个扫盘自动生成的节点
│   ├── all_nodes.json     # 合并后的 66 个节点（完整数据）
│   └── local_reality_map.db  # SQLite 数据库（运行后自动生成）
├── scripts/
│   ├── scan_workspace.py  # 扫描 D:\AgentTeam-Workspace 一级目录
│   └── merge_nodes.py     # 合并 seed + scan → all_nodes
├── backend/
│   ├── requirements.txt   # fastapi, uvicorn, pydantic, aiosqlite
│   └── app/
│       ├── __init__.py
│       ├── main.py        # FastAPI 主应用（10 个 API 端点）
│       ├── database.py    # SQLite 建表、JSON 导入
│       └── schemas.py     # Pydantic 数据模型
├── frontend/
│   ├── package.json       # react, vite
│   ├── vite.config.js     # 代理到后端 8766 端口
│   ├── index.html
│   └── src/
│       ├── main.jsx
│       ├── App.jsx        # 主组件（3 视图）
│       ├── api.js         # API 客户端
│       └── index.css      # 暗色主题设计系统
└── doc/
    ├── DESIGN.md          # 设计规格
    ├── PROGRESS.md        # 进展记录
    └── HANDOVER.md        # 本文件
```

## 四、核心数据模型（Node）

每个节点表示磁盘上的一个物理实体：

| 字段 | 类型 | 说明 |
|------|------|------|
| id | string | 唯一标识 |
| name | string | 名称 |
| kind | enum | project/tool/script/material/entry/config |
| path | string | 磁盘路径 |
| status | enum | active/idle/frozen/archived/broken/unknown |
| runnable | bool | 是否可运行 |
| run_cmd | string | 启动命令 |
| tags | list | 标签 |
| links | list | 关联节点 |

## 五、启动方式

```bash
# 终端 1：后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8766

# 终端 2：前端
cd frontend
npm install
npx vite --host 0.0.0.0 --port 3000
```

打开 http://localhost:3000/

## 六、API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/health | 健康检查 |
| GET | /api/stats | 统计（按状态/类型） |
| GET | /api/nodes | 节点列表（支持 status/kind/q 筛选） |
| GET | /api/nodes/{id} | 节点详情 |
| POST | /api/nodes | 新建节点 |
| PUT | /api/nodes/{id} | 更新节点 |
| DELETE | /api/nodes/{id} | 删除节点 |
| POST | /api/nodes/batch-status | 批量更新状态 |
| GET | /api/meta | 获取枚举值 |

## 七、当前状态

- **Phase 0** ✅ 项目初始化
- **Phase 0.5** ✅ 扫盘导入（66 节点）
- **Phase 1** ✅ 后端 + 前端代码编写完成
- **Phase 1（验证）** ⚠️ 后端 API 正常运行。前端因端口冲突问题需用 3000 端口启动

## 八、已知问题

1. 9 个 `unknown` 状态节点等待人工确认
2. 前端端口可能与其他 Vite 实例冲突（窗口 A 占用了 5173/5174）
3. 只扫描了 `D:\AgentTeam-Workspace` 一级目录，未覆盖 HOME 目录等

## 九、关联项目

- **窗口 A**（当前资格系统）：`D:\AgentTeam-Workspace\Dev\Personnal session\` 根目录下
- **磁盘治理项目**：`D:\AgentTeam-Workspace\local-memory-governance\`
- **分类报告**：`D:\AgentTeam-Workspace\local-memory-governance\02_reports\`
- **扫描原始数据**：`D:\AgentTeam-Workspace\_scan_summary.json`

## 十、设计文档

详见 [DESIGN.md](./DESIGN.md)
