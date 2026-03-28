import { useState, useEffect, useCallback } from 'react'
import { fetchStats, fetchNodes, updateNode, batchUpdateStatus } from './api'

// 状态中文映射
const STATUS_LABELS = {
  active: '活跃', idle: '闲置', frozen: '冻结',
  archived: '归档', broken: '损坏', unknown: '待判'
}
const KIND_LABELS = {
  project: '项目', tool: '工具', script: '脚本',
  material: '资料', entry: '入口', config: '配置'
}

export default function App() {
  const [view, setView] = useState('overview') // overview | pending | detail
  const [stats, setStats] = useState(null)
  const [nodes, setNodes] = useState([])
  const [filter, setFilter] = useState({ status: '', kind: '', q: '' })
  const [selectedNode, setSelectedNode] = useState(null)
  const [editing, setEditing] = useState(false)
  const [editData, setEditData] = useState({})
  const [pendingSelected, setPendingSelected] = useState(new Set())
  const [loading, setLoading] = useState(true)

  // 加载数据
  const loadData = useCallback(async () => {
    setLoading(true)
    try {
      const [s, n] = await Promise.all([
        fetchStats(),
        view === 'pending'
          ? fetchNodes({ status: 'unknown' })
          : fetchNodes(filter)
      ])
      setStats(s)
      setNodes(n)
    } catch (e) {
      console.error('加载失败:', e)
    }
    setLoading(false)
  }, [view, filter])

  useEffect(() => { loadData() }, [loadData])

  // 打开详情
  const openDetail = (node) => {
    setSelectedNode(node)
    setEditing(false)
    setEditData({})
  }

  // 保存编辑
  const saveEdit = async () => {
    if (!selectedNode) return
    const cleaned = {}
    for (const [k, v] of Object.entries(editData)) {
      if (v !== undefined && v !== '') cleaned[k] = v
    }
    if (cleaned.runnable !== undefined) cleaned.runnable = cleaned.runnable === 'true' || cleaned.runnable === true
    await updateNode(selectedNode.id, cleaned)
    setEditing(false)
    setSelectedNode(null)
    loadData()
  }

  // 批量操作
  const batchAction = async (status) => {
    if (pendingSelected.size === 0) return
    await batchUpdateStatus([...pendingSelected], status)
    setPendingSelected(new Set())
    loadData()
  }

  return (
    <div className="app">
      {/* Header */}
      <div className="header">
        <div>
          <h1>本地现实地图</h1>
          <div className="header-sub">本地项目/工具/脚本的可视化入口层</div>
        </div>
        {stats && <div className="header-sub">{stats.total} 个节点</div>}
      </div>

      {/* 导航 */}
      <div className="nav-tabs">
        <button className={`nav-tab ${view === 'overview' ? 'active' : ''}`} onClick={() => setView('overview')}>
          总览地图
        </button>
        <button className={`nav-tab ${view === 'pending' ? 'active' : ''}`} onClick={() => setView('pending')}>
          待判列表 {stats?.by_status?.unknown > 0 && `(${stats.by_status.unknown})`}
        </button>
      </div>

      {/* 统计 */}
      {stats && (
        <div className="stats-row">
          {Object.entries(STATUS_LABELS).map(([key, label]) => (
            <div key={key} className="stat-card" onClick={() => { setFilter(f => ({ ...f, status: f.status === key ? '' : key })); setView('overview') }}>
              <div className="stat-number" style={{ color: `var(--status-${key})` }}>
                {stats.by_status?.[key] || 0}
              </div>
              <div className="stat-label">{label}</div>
            </div>
          ))}
        </div>
      )}

      {/* 总览视图 */}
      {view === 'overview' && (
        <>
          <div className="filter-bar">
            <input
              className="search-input"
              placeholder="搜索节点名称或描述..."
              value={filter.q}
              onChange={e => setFilter(f => ({ ...f, q: e.target.value }))}
            />
            <select className="filter-select" value={filter.status} onChange={e => setFilter(f => ({ ...f, status: e.target.value }))}>
              <option value="">所有状态</option>
              {Object.entries(STATUS_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
            <select className="filter-select" value={filter.kind} onChange={e => setFilter(f => ({ ...f, kind: e.target.value }))}>
              <option value="">所有类型</option>
              {Object.entries(KIND_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </div>
          <NodeGrid nodes={nodes} onSelect={openDetail} />
        </>
      )}

      {/* 待判视图 */}
      {view === 'pending' && (
        <>
          {nodes.length > 0 && (
            <div className="batch-bar">
              <input type="checkbox" className="checkbox-cell"
                checked={pendingSelected.size === nodes.length && nodes.length > 0}
                onChange={e => setPendingSelected(e.target.checked ? new Set(nodes.map(n => n.id)) : new Set())}
              />
              <span>已选 {pendingSelected.size} / {nodes.length}</span>
              <button className="btn btn-primary" onClick={() => batchAction('active')} disabled={!pendingSelected.size}>标为活跃</button>
              <button className="btn btn-ghost" onClick={() => batchAction('idle')} disabled={!pendingSelected.size}>标为闲置</button>
              <button className="btn btn-ghost" onClick={() => batchAction('frozen')} disabled={!pendingSelected.size}>标为冻结</button>
              <button className="btn btn-ghost" onClick={() => batchAction('archived')} disabled={!pendingSelected.size}>标为归档</button>
            </div>
          )}
          {nodes.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">&#10003;</div>
              <p>没有待判节点，所有节点已确认</p>
            </div>
          ) : (
            <div className="nodes-grid">
              {nodes.map(node => (
                <div key={node.id} className="node-card" data-status={node.status}>
                  <div className="node-header">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <input type="checkbox" className="checkbox-cell"
                        checked={pendingSelected.has(node.id)}
                        onChange={e => {
                          const s = new Set(pendingSelected)
                          e.target.checked ? s.add(node.id) : s.delete(node.id)
                          setPendingSelected(s)
                        }}
                      />
                      <span className="node-name" onClick={() => openDetail(node)} style={{ cursor: 'pointer' }}>{node.name}</span>
                    </div>
                    <div className="node-badges">
                      <span className="badge badge-kind">{KIND_LABELS[node.kind] || node.kind}</span>
                    </div>
                  </div>
                  {node.description && <div className="node-desc">{node.description}</div>}
                  {node.path && <div className="node-path">{node.path}</div>}
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {/* 详情面板 */}
      {selectedNode && (
        <div className="detail-overlay" onClick={e => { if (e.target === e.currentTarget) { setSelectedNode(null); setEditing(false) } }}>
          <div className="detail-panel">
            <h2>
              <span>{editing ? '编辑节点' : selectedNode.name}</span>
              <button className="close-btn" onClick={() => { setSelectedNode(null); setEditing(false) }}>&times;</button>
            </h2>

            {!editing ? (
              // 查看模式
              <>
                <div className="detail-field">
                  <div className="detail-label">ID</div>
                  <div className="detail-value mono">{selectedNode.id}</div>
                </div>
                <div className="detail-field">
                  <div className="detail-label">类型 / 状态</div>
                  <div className="detail-value">
                    <span className="badge badge-kind" style={{ marginRight: 6 }}>{KIND_LABELS[selectedNode.kind]}</span>
                    <span className="badge badge-status" data-val={selectedNode.status}>{STATUS_LABELS[selectedNode.status]}</span>
                  </div>
                </div>
                {selectedNode.path && (
                  <div className="detail-field">
                    <div className="detail-label">路径</div>
                    <div className="detail-value mono">{selectedNode.path}</div>
                  </div>
                )}
                {selectedNode.description && (
                  <div className="detail-field">
                    <div className="detail-label">描述</div>
                    <div className="detail-value">{selectedNode.description}</div>
                  </div>
                )}
                <div className="detail-field">
                  <div className="detail-label">可运行</div>
                  <div className="detail-value">
                    <span className={`runnable-badge ${selectedNode.runnable ? 'yes' : 'no'}`}>
                      {selectedNode.runnable ? '可运行' : '不可运行'}
                    </span>
                  </div>
                </div>
                {selectedNode.run_cmd && (
                  <div className="detail-field">
                    <div className="detail-label">启动命令</div>
                    <div className="detail-value mono">{selectedNode.run_cmd}</div>
                  </div>
                )}
                {selectedNode.tags?.length > 0 && (
                  <div className="detail-field">
                    <div className="detail-label">标签</div>
                    <div className="node-tags">{selectedNode.tags.map(t => <span key={t} className="tag">{t}</span>)}</div>
                  </div>
                )}
                {selectedNode.last_active && (
                  <div className="detail-field">
                    <div className="detail-label">最后活跃</div>
                    <div className="detail-value">{selectedNode.last_active}</div>
                  </div>
                )}
                {selectedNode.notes && (
                  <div className="detail-field">
                    <div className="detail-label">备注</div>
                    <div className="detail-value">{selectedNode.notes}</div>
                  </div>
                )}
                <div className="btn-row">
                  <button className="btn btn-primary" onClick={() => { setEditing(true); setEditData({}) }}>编辑</button>
                </div>
              </>
            ) : (
              // 编辑模式
              <>
                <div className="edit-row">
                  <label>名称</label>
                  <input defaultValue={selectedNode.name} onChange={e => setEditData(d => ({ ...d, name: e.target.value }))} />
                </div>
                <div className="edit-row">
                  <label>状态</label>
                  <select defaultValue={selectedNode.status} onChange={e => setEditData(d => ({ ...d, status: e.target.value }))}>
                    {Object.entries(STATUS_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                  </select>
                </div>
                <div className="edit-row">
                  <label>类型</label>
                  <select defaultValue={selectedNode.kind} onChange={e => setEditData(d => ({ ...d, kind: e.target.value }))}>
                    {Object.entries(KIND_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                  </select>
                </div>
                <div className="edit-row">
                  <label>路径</label>
                  <input defaultValue={selectedNode.path} onChange={e => setEditData(d => ({ ...d, path: e.target.value }))} />
                </div>
                <div className="edit-row">
                  <label>描述</label>
                  <textarea defaultValue={selectedNode.description} onChange={e => setEditData(d => ({ ...d, description: e.target.value }))} />
                </div>
                <div className="edit-row">
                  <label>可运行</label>
                  <select defaultValue={String(selectedNode.runnable)} onChange={e => setEditData(d => ({ ...d, runnable: e.target.value }))}>
                    <option value="true">是</option>
                    <option value="false">否</option>
                  </select>
                </div>
                <div className="edit-row">
                  <label>启动命令</label>
                  <input defaultValue={selectedNode.run_cmd} onChange={e => setEditData(d => ({ ...d, run_cmd: e.target.value }))} />
                </div>
                <div className="edit-row">
                  <label>备注</label>
                  <textarea defaultValue={selectedNode.notes} onChange={e => setEditData(d => ({ ...d, notes: e.target.value }))} />
                </div>
                <div className="btn-row">
                  <button className="btn btn-ghost" onClick={() => setEditing(false)}>取消</button>
                  <button className="btn btn-primary" onClick={saveEdit}>保存</button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

// 节点网格组件
function NodeGrid({ nodes, onSelect }) {
  if (nodes.length === 0) {
    return (
      <div className="empty-state">
        <div className="empty-state-icon">&#128269;</div>
        <p>没有匹配的节点</p>
      </div>
    )
  }

  return (
    <div className="nodes-grid">
      {nodes.map(node => (
        <div key={node.id} className="node-card" data-status={node.status} onClick={() => onSelect(node)}>
          <div className="node-header">
            <span className="node-name">{node.name}</span>
            <div className="node-badges">
              <span className="badge badge-status" data-val={node.status}>{STATUS_LABELS[node.status]}</span>
              <span className="badge badge-kind">{KIND_LABELS[node.kind] || node.kind}</span>
            </div>
          </div>
          {node.description && <div className="node-desc">{node.description}</div>}
          {node.path && <div className="node-path">{node.path}</div>}
          <div className="node-footer">
            <div className="node-tags">
              {(node.tags || []).slice(0, 3).map(t => <span key={t} className="tag">{t}</span>)}
            </div>
            <span className={`runnable-badge ${node.runnable ? 'yes' : 'no'}`}>
              {node.runnable ? '可运行' : '静态'}
            </span>
          </div>
        </div>
      ))}
    </div>
  )
}
