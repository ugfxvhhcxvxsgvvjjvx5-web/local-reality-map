"""
本地现实地图 - FastAPI 后端
"""

import json
import uuid
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .database import get_db, init_db, import_from_json
from .schemas import (
    NodeCreate, NodeUpdate, NodeResponse, StatsResponse,
    NodeKind, NodeStatus,
)

app = FastAPI(title="本地现实地图", version="0.1.0")

# CORS - 允许前端开发服务器
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5180", "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = Path(__file__).parent.parent.parent / "data"


@app.on_event("startup")
def startup():
    """启动时初始化数据库，如果为空则导入 all_nodes.json"""
    init_db()
    conn = get_db()
    count = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    conn.close()
    if count == 0:
        all_nodes = DATA_DIR / "all_nodes.json"
        if all_nodes.exists():
            imported = import_from_json(str(all_nodes))
            print(f"[startup] 导入 {imported} 个节点")


# ============ API 端点 ============

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "local-reality-map"}


@app.get("/api/stats", response_model=StatsResponse)
def get_stats():
    """获取统计数据"""
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]

    status_rows = conn.execute(
        "SELECT status, COUNT(*) as cnt FROM nodes GROUP BY status"
    ).fetchall()
    by_status = {row["status"]: row["cnt"] for row in status_rows}

    kind_rows = conn.execute(
        "SELECT kind, COUNT(*) as cnt FROM nodes GROUP BY kind"
    ).fetchall()
    by_kind = {row["kind"]: row["cnt"] for row in kind_rows}

    conn.close()
    return StatsResponse(total=total, by_status=by_status, by_kind=by_kind)


@app.get("/api/nodes", response_model=list[NodeResponse])
def list_nodes(
    status: str | None = Query(None, description="按状态筛选"),
    kind: str | None = Query(None, description="按类型筛选"),
    q: str | None = Query(None, description="搜索名称/描述"),
):
    """查询节点列表"""
    conn = get_db()
    sql = "SELECT * FROM nodes WHERE 1=1"
    params = []

    if status:
        sql += " AND status = ?"
        params.append(status)
    if kind:
        sql += " AND kind = ?"
        params.append(kind)
    if q:
        sql += " AND (name LIKE ? OR description LIKE ?)"
        params.extend([f"%{q}%", f"%{q}%"])

    sql += " ORDER BY CASE status WHEN 'active' THEN 0 WHEN 'unknown' THEN 1 WHEN 'idle' THEN 2 WHEN 'broken' THEN 3 WHEN 'frozen' THEN 4 WHEN 'archived' THEN 5 END, name"

    rows = conn.execute(sql, params).fetchall()
    conn.close()

    return [_row_to_response(row) for row in rows]


@app.get("/api/nodes/{node_id}", response_model=NodeResponse)
def get_node(node_id: str):
    """获取单个节点"""
    conn = get_db()
    row = conn.execute("SELECT * FROM nodes WHERE id = ?", (node_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, f"节点不存在: {node_id}")
    return _row_to_response(row)


@app.post("/api/nodes", response_model=NodeResponse)
def create_node(body: NodeCreate):
    """新建节点"""
    node_id = f"node_{uuid.uuid4().hex[:8]}"
    conn = get_db()
    conn.execute("""
        INSERT INTO nodes (id, name, kind, path, status, runnable, run_cmd, description, tags, links, last_active, source, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'manual', ?)
    """, (
        node_id, body.name, body.kind.value, body.path or "",
        body.status.value, 1 if body.runnable else 0,
        body.run_cmd or "", body.description or "",
        json.dumps(body.tags, ensure_ascii=False),
        json.dumps(body.links, ensure_ascii=False),
        body.last_active or "", body.notes or "",
    ))
    conn.commit()
    row = conn.execute("SELECT * FROM nodes WHERE id = ?", (node_id,)).fetchone()
    conn.close()
    return _row_to_response(row)


@app.put("/api/nodes/{node_id}", response_model=NodeResponse)
def update_node(node_id: str, body: NodeUpdate):
    """更新节点"""
    conn = get_db()
    existing = conn.execute("SELECT * FROM nodes WHERE id = ?", (node_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(404, f"节点不存在: {node_id}")

    updates = []
    params = []
    if body.name is not None:
        updates.append("name = ?"); params.append(body.name)
    if body.kind is not None:
        updates.append("kind = ?"); params.append(body.kind.value)
    if body.path is not None:
        updates.append("path = ?"); params.append(body.path)
    if body.status is not None:
        updates.append("status = ?"); params.append(body.status.value)
    if body.runnable is not None:
        updates.append("runnable = ?"); params.append(1 if body.runnable else 0)
    if body.run_cmd is not None:
        updates.append("run_cmd = ?"); params.append(body.run_cmd)
    if body.description is not None:
        updates.append("description = ?"); params.append(body.description)
    if body.tags is not None:
        updates.append("tags = ?"); params.append(json.dumps(body.tags, ensure_ascii=False))
    if body.links is not None:
        updates.append("links = ?"); params.append(json.dumps(body.links, ensure_ascii=False))
    if body.last_active is not None:
        updates.append("last_active = ?"); params.append(body.last_active)
    if body.notes is not None:
        updates.append("notes = ?"); params.append(body.notes)

    if updates:
        updates.append("updated_at = datetime('now','localtime')")
        sql = f"UPDATE nodes SET {', '.join(updates)} WHERE id = ?"
        params.append(node_id)
        conn.execute(sql, params)
        conn.commit()

    row = conn.execute("SELECT * FROM nodes WHERE id = ?", (node_id,)).fetchone()
    conn.close()
    return _row_to_response(row)


@app.delete("/api/nodes/{node_id}")
def delete_node(node_id: str):
    """删除节点"""
    conn = get_db()
    existing = conn.execute("SELECT id FROM nodes WHERE id = ?", (node_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(404, f"节点不存在: {node_id}")
    conn.execute("DELETE FROM nodes WHERE id = ?", (node_id,))
    conn.commit()
    conn.close()
    return {"deleted": node_id}


@app.post("/api/nodes/batch-status")
def batch_update_status(node_ids: list[str], status: NodeStatus):
    """批量更新状态（用于待判列表）"""
    conn = get_db()
    for nid in node_ids:
        conn.execute(
            "UPDATE nodes SET status = ?, updated_at = datetime('now','localtime') WHERE id = ?",
            (status.value, nid)
        )
    conn.commit()
    conn.close()
    return {"updated": len(node_ids), "new_status": status.value}


@app.get("/api/meta")
def get_meta():
    """返回所有枚举值"""
    return {
        "kinds": [k.value for k in NodeKind],
        "statuses": [s.value for s in NodeStatus],
    }


def _row_to_response(row) -> NodeResponse:
    """数据库行转响应模型"""
    return NodeResponse(
        id=row["id"],
        name=row["name"],
        kind=row["kind"],
        path=row["path"] or "",
        status=row["status"],
        runnable=bool(row["runnable"]),
        run_cmd=row["run_cmd"] or "",
        description=row["description"] or "",
        tags=json.loads(row["tags"]) if row["tags"] else [],
        links=json.loads(row["links"]) if row["links"] else [],
        last_active=row["last_active"] or "",
        source=row["source"] or "manual",
        notes=row["notes"] or "",
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
