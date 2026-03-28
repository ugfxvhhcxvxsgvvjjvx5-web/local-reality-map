"""
扫盘脚本：扫描 D:\AgentTeam-Workspace 一级目录，
结合 _scan_summary.json 和 AGENTTEAM_ROOT_CLASSIFICATION.md 的分类结果，
生成 Node 格式的 scan_result.json。

用法：python scripts/scan_workspace.py
输出：data/scan_result.json
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
WORKSPACE = Path(r"D:\AgentTeam-Workspace")
SCAN_SUMMARY = WORKSPACE / "_scan_summary.json"
SEED_FILE = PROJECT_ROOT / "data" / "seed.json"
OUTPUT_FILE = PROJECT_ROOT / "data" / "scan_result.json"

# 从分类报告里硬编码的分类映射
# 这些是已经通过人工判断确认过的
CLASSIFICATION = {
    # 层级 1：正式项目区 -> active
    "Dev": {"status": "active", "kind": "material", "desc": "正式项目区"},
    "local-memory-governance": {"status": "active", "kind": "project", "desc": "磁盘治理项目"},

    # 层级 2：一次性任务区 -> frozen（默认）
    "2026-03-10_botdrop-part2": {"status": "idle", "kind": "project", "desc": "BotDrop 第二阶段，最近有活动"},
    "2026-03-09_openclaw-feishu-setup": {"status": "frozen", "kind": "project", "desc": "OpenClaw 飞书配置"},
    "2026-03-04_file-clean-up": {"status": "frozen", "kind": "project", "desc": "旧清理残骸"},
    "2026-03-08_multi-project-manager": {"status": "frozen", "kind": "project", "desc": "多项目管理器"},
    "2026-03-06_inspiration-pool-system": {"status": "frozen", "kind": "project", "desc": "灵感池系统"},
    "2026-03-09_clash-update": {"status": "frozen", "kind": "script", "desc": "Clash 更新"},
    "2026-03-09_feishu-bot-permissions": {"status": "frozen", "kind": "project", "desc": "飞书 bot 权限"},
    "2026-03-08_vault-indexing-speedup": {"status": "frozen", "kind": "project", "desc": "Vault 索引加速"},
    "2026-03-09_phone-pc-sync": {"status": "frozen", "kind": "project", "desc": "手机电脑同步"},
    "2026-03-05_elden-ring-mod": {"status": "frozen", "kind": "project", "desc": "艾尔登法环 Mod"},
    "2026-03-04_sort-txt-mess": {"status": "frozen", "kind": "script", "desc": "文本整理"},
    "disk-governance-2026-03-04": {"status": "frozen", "kind": "project", "desc": "旧磁盘整理"},
    "2026-03-08_vault-indexing-optimization": {"status": "frozen", "kind": "project", "desc": "Vault 索引优化"},
    "2026-03-04_batch-ingest-fix": {"status": "frozen", "kind": "script", "desc": "批量摄入修复"},
    "2026-03-06_methodology-extraction": {"status": "frozen", "kind": "material", "desc": "方法论提取"},
    "2026-03-04_baidu-netdisk-organizer": {"status": "frozen", "kind": "script", "desc": "百度网盘整理"},
    "2026-03-04_project-init-system": {"status": "frozen", "kind": "tool", "desc": "项目初始化模板"},
    "2026-03-08_openclaw-android-setup+": {"status": "frozen", "kind": "project", "desc": "OpenClaw Android 配置+"},
    "2026-03-10_botdrop-part2+": {"status": "frozen", "kind": "project", "desc": "BotDrop 第二阶段+"},
    "2026-03-11_codex-cpu-remediation": {"status": "frozen", "kind": "project", "desc": "Codex CPU 修复"},
    "2026-03-08_openclaw-android-setup": {"status": "frozen", "kind": "project", "desc": "OpenClaw Android 配置"},
    "2026-03-09_obsidian-investigation": {"status": "frozen", "kind": "project", "desc": "Obsidian 调查"},

    # 层级 3：独立工具区
    "new idea": {"status": "idle", "kind": "material", "desc": "项目孵化集合，最近有活动"},
    "bilibili-video-absorber": {"status": "frozen", "kind": "tool", "desc": "B站视频采集工具"},
    "bilibili-batch-processor": {"status": "frozen", "kind": "tool", "desc": "B站批处理"},
    "zhihu-scraper": {"status": "frozen", "kind": "tool", "desc": "知乎采集器"},
    "wechat-article-absorber": {"status": "frozen", "kind": "tool", "desc": "微信文章采集器"},
    "chat-screenshot-extractor": {"status": "frozen", "kind": "tool", "desc": "聊天截图提取"},
    "bookmark-is-learned": {"status": "frozen", "kind": "tool", "desc": "书签学习工具"},
    "batch-ingest-v2": {"status": "frozen", "kind": "tool", "desc": "批量摄入 v2"},
    "antigravity-auto-accept-independent": {"status": "frozen", "kind": "tool", "desc": "Antigravity 自动接受插件"},
    "auto-accept-clean": {"status": "frozen", "kind": "tool", "desc": "自动接受插件清理版"},
    "trans-recovery-project": {"status": "frozen", "kind": "project", "desc": "翻译恢复项目"},

    # 层级 4：冻结/归档候选
    "opencode": {"status": "frozen", "kind": "tool", "desc": "OpenCode 框架，29.7GB"},
    "my_projects": {"status": "frozen", "kind": "material", "desc": "含 Whisper 等，需审计"},
    "local-mem-v2": {"status": "frozen", "kind": "project", "desc": "旧记忆系统 v2"},
    "happy-ddz": {"status": "frozen", "kind": "tool", "desc": "斗地主 AI"},
    "doudizhu-ai": {"status": "frozen", "kind": "tool", "desc": "斗地主 AI（可能重叠）"},
    "acceptance-test": {"status": "frozen", "kind": "material", "desc": "验收测试"},
    "agnet_consult": {"status": "frozen", "kind": "project", "desc": "Agent 咨询部署"},
    "local-mem": {"status": "archived", "kind": "project", "desc": "旧记忆系统，归档候选"},

    # 层级 5：基础设施/杂项
    "docs": {"status": "idle", "kind": "material", "desc": "文档集"},
    "logs": {"status": "idle", "kind": "material", "desc": "日志"},
    "playground": {"status": "idle", "kind": "material", "desc": "实验场"},
    "_tmp_vsix_diff": {"status": "archived", "kind": "material", "desc": "VSIX 对比，归档候选"},
    "vsix_extract_1": {"status": "archived", "kind": "material", "desc": "VSIX 解压"},
    "vsix_extract_2": {"status": "archived", "kind": "material", "desc": "VSIX 解压"},
    "new": {"status": "unknown", "kind": "material", "desc": "命名模糊，待判"},
    "After": {"status": "unknown", "kind": "material", "desc": "归档后续，待判"},
    "dev-workspace": {"status": "archived", "kind": "material", "desc": "AgentTeam 旧布局"},
    "release-workspace": {"status": "archived", "kind": "material", "desc": "AgentTeam 旧布局"},
    "obsidian-sync-stabilization-20260304": {"status": "frozen", "kind": "project", "desc": "Obsidian 同步稳定化"},
    "learn-coding": {"status": "unknown", "kind": "material", "desc": "学习编码，待判"},
    "healthcheck-config": {"status": "unknown", "kind": "config", "desc": "健康检查配置，待判"},
    "project-scripts": {"status": "unknown", "kind": "script", "desc": "项目脚本，待判"},
    "my-product-txt": {"status": "unknown", "kind": "material", "desc": "产品文本，待判"},
    "maestro": {"status": "unknown", "kind": "tool", "desc": "Maestro，待判"},

    # 隐藏/配置目录 -> 跳过
    ".claude-projects-old": {"skip": True},
    ".vscode-projects-old": {"skip": True},
    ".session-state-template.md": {"skip": True},
    "codex": {"skip": True},
}


def load_scan_summary():
    """加载 _scan_summary.json"""
    if SCAN_SUMMARY.exists():
        with open(SCAN_SUMMARY, "r", encoding="utf-8") as f:
            data = json.load(f)
            return {item["name"]: item for item in data}
    return {}


def load_existing_seed():
    """加载已有的种子数据，避免重复"""
    if SEED_FILE.exists():
        with open(SEED_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # 用 path 做去重
            return {node.get("path", ""): node["id"] for node in data.get("nodes", [])}
    return {}


def get_last_modified(path: Path) -> str:
    """获取目录最后修改时间"""
    try:
        mtime = os.path.getmtime(path)
        return datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
    except Exception:
        return ""


def detect_runnable(scan_info: dict, dir_path: Path) -> tuple[bool, str]:
    """根据扫描信息推断是否可运行"""
    # 有 Python 文件 + pyproject.toml
    if scan_info.get("has_pyproject"):
        return True, "python -m <module>"
    # 有 package.json
    pkg_json = dir_path / "package.json"
    if pkg_json.exists():
        return True, "npm run dev"
    # 有 requirements.txt
    if scan_info.get("has_requirements"):
        return True, "pip install -r requirements.txt && python main.py"
    # 有较多 Python 文件
    if scan_info.get("python_files", 0) > 5:
        return True, "python main.py"
    return False, ""


def generate_id(index: int) -> str:
    """生成节点 ID"""
    return f"node_scan_{index:03d}"


def main():
    scan_data = load_scan_summary()
    existing_paths = load_existing_seed()
    nodes = []
    index = 0

    # 扫描 AgentTeam-Workspace 一级目录
    for entry in sorted(WORKSPACE.iterdir()):
        if not entry.is_dir():
            continue

        name = entry.name

        # 检查是否应该跳过
        cls = CLASSIFICATION.get(name, {})
        if cls.get("skip"):
            continue

        # 检查是否已在种子数据中
        entry_path = str(entry)
        if entry_path in existing_paths:
            continue

        index += 1
        scan_info = scan_data.get(name, {})

        # 从分类映射获取状态和类型
        status = cls.get("status", "unknown")
        kind = cls.get("kind", "material")
        desc = cls.get("desc", "")

        # 推断是否可运行
        runnable, run_cmd = detect_runnable(scan_info, entry)

        # 提取标签
        tags = []
        if scan_info.get("has_git"):
            tags.append("git")
        if scan_info.get("python_files", 0) > 0:
            tags.append("python")
        if scan_info.get("has_tests_dir"):
            tags.append("tested")
        # 日期前缀任务
        if re.match(r"^\d{4}-\d{2}-\d{2}_", name):
            tags.append("one-off-task")

        node = {
            "id": generate_id(index),
            "name": name,
            "kind": kind,
            "path": entry_path,
            "status": status,
            "runnable": runnable,
            "run_cmd": run_cmd,
            "description": desc,
            "tags": tags,
            "links": [],
            "last_active": get_last_modified(entry),
            "source": "scan",
            "notes": f"completeness_score={scan_info.get('completeness_score', 'N/A')}"
        }
        nodes.append(node)

    # 统计
    stats = {}
    for n in nodes:
        s = n["status"]
        stats[s] = stats.get(s, 0) + 1

    output = {
        "version": "0.1.0",
        "generated_at": datetime.now().isoformat(),
        "source": "scan",
        "scan_root": str(WORKSPACE),
        "stats": stats,
        "total": len(nodes),
        "nodes": nodes
    }

    # 写入输出
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"[OK] 扫描完成，生成 {len(nodes)} 个节点")
    print(f"[OK] 状态分布：{stats}")
    print(f"[OK] 输出：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
