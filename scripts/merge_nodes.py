"""
合并脚本：将 seed.json 和 scan_result.json 合并为 all_nodes.json。
用 path 做去重，seed 数据优先（手工确认 > 扫盘推断）。

用法：python scripts/merge_nodes.py
输出：data/all_nodes.json
"""

import json
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
SEED_FILE = PROJECT_ROOT / "data" / "seed.json"
SCAN_FILE = PROJECT_ROOT / "data" / "scan_result.json"
OUTPUT_FILE = PROJECT_ROOT / "data" / "all_nodes.json"


def main():
    # 加载种子数据
    with open(SEED_FILE, "r", encoding="utf-8") as f:
        seed_data = json.load(f)
    seed_nodes = seed_data.get("nodes", [])

    # 加载扫盘数据
    with open(SCAN_FILE, "r", encoding="utf-8") as f:
        scan_data = json.load(f)
    scan_nodes = scan_data.get("nodes", [])

    # 用 path 做去重，seed 优先
    seen_paths = set()
    merged = []

    for node in seed_nodes:
        path = node.get("path", "")
        if path:
            seen_paths.add(path)
        merged.append(node)

    for node in scan_nodes:
        path = node.get("path", "")
        if path and path not in seen_paths:
            seen_paths.add(path)
            merged.append(node)

    # 统计
    stats = {}
    kind_stats = {}
    for n in merged:
        s = n["status"]
        k = n["kind"]
        stats[s] = stats.get(s, 0) + 1
        kind_stats[k] = kind_stats.get(k, 0) + 1

    output = {
        "version": "0.1.0",
        "generated_at": datetime.now().isoformat(),
        "total": len(merged),
        "status_distribution": stats,
        "kind_distribution": kind_stats,
        "nodes": merged
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"[OK] 合并完成：{len(merged)} 个节点")
    print(f"[OK] 状态分布：{stats}")
    print(f"[OK] 类型分布：{kind_stats}")
    print(f"[OK] 输出：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
