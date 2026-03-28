# 窗口 B：本地现实地图

本地 Web 应用，可视化和管理电脑上的所有项目/工具/脚本。

## 快速启动

```bash
# 终端 1：后端（端口 8766）
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8766

# 终端 2：前端（端口 3000）
cd frontend
npm install
npx vite --host 0.0.0.0 --port 3000
```

打开 http://localhost:3000/

## 当前状态

- 66 个节点已录入（5 active / 6 idle / 40 frozen / 9 unknown / 6 archived）
- 后端 API 正常
- 前端 UI 编写完成，需要验证渲染效果

## 文档

- [设计文档](doc/DESIGN.md)
- [进展记录](doc/PROGRESS.md)
- [交接文档](doc/HANDOVER.md) ← 接手必读
