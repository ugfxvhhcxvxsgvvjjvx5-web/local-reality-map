"""
数据库初始化和操作。
使用 SQLite，单文件存储在 data/local_reality_map.db
"""

import sqlite3
import json
from pathlib import Path

DB_DIR = Path(__file__).parent.parent.parent / "data"
DB_PATH = DB_DIR / "local_reality_map.db"

# 节点类型枚举
VALID_KINDS = ["project", "tool", "script", "material", "entry", "config"]
# 节点状态枚举
VALID_STATUSES = ["active", "idle", "frozen", "archived", "broken", "unknown"]


def get_db():
    """获取数据库连接"""
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """初始化数据库表"""
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS nodes (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            kind TEXT NOT NULL CHECK(kind IN ('project','tool','script','material','entry','config')),
            path TEXT,
            status TEXT NOT NULL DEFAULT 'unknown' CHECK(status IN ('active','idle','frozen','archived','broken','unknown')),
            runnable INTEGER NOT NULL DEFAULT 0,
            run_cmd TEXT DEFAULT '',
            description TEXT DEFAULT '',
            tags TEXT DEFAULT '[]',
            links TEXT DEFAULT '[]',
            last_active TEXT DEFAULT '',
            source TEXT DEFAULT 'manual' CHECK(source IN ('scan','manual','import')),
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            updated_at TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE INDEX IF NOT EXISTS idx_nodes_status ON nodes(status);
        CREATE INDEX IF NOT EXISTS idx_nodes_kind ON nodes(kind);
    """)
    conn.commit()
    conn.close()


def import_from_json(json_path: str):
    """从 JSON 文件导入节点数据"""
    path = Path(json_path)
    if not path.exists():
        return 0

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    nodes = data.get("nodes", [])
    conn = get_db()
    imported = 0

    for node in nodes:
        try:
            conn.execute("""
                INSERT OR REPLACE INTO nodes
                (id, name, kind, path, status, runnable, run_cmd, description, tags, links, last_active, source, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                node["id"],
                node["name"],
                node.get("kind", "material"),
                node.get("path", ""),
                node.get("status", "unknown"),
                1 if node.get("runnable") else 0,
                node.get("run_cmd", ""),
                node.get("description", ""),
                json.dumps(node.get("tags", []), ensure_ascii=False),
                json.dumps(node.get("links", []), ensure_ascii=False),
                node.get("last_active", ""),
                node.get("source", "import"),
                node.get("notes", ""),
            ))
            imported += 1
        except Exception as e:
            print(f"[WARN] 跳过节点 {node.get('id')}: {e}")

    conn.commit()
    conn.close()
    return imported
