// Pure view model for the ledger pane. No Claude Code APIs here, so it runs under `node --test`.
export type Row = { id: string; title: string; track_name: string; status: string; blocked_by: string }
export type Subtask = { id: string; task_id: string; kind: string; agent: string; description: string; status: string }
export type Ledger = {
  subtasks?: Subtask[]
  milestones?: Row[]
  current?: { id: string; title: string; steps?: { text: string }[] } | null
  synced_at?: string
}
export type View = {
  total: number
  done: number
  blocked: number
  inProgress: number
  todo: number
  progress: number
  current?: { id: string; title: string; steps: string[] }
  topBlockers: { id: string; title: string; blocks: number }[]
  running: { task: string; agent: string; description: string }[]
  syncedAt: string
}

export function parseLedger(text: string): Ledger | undefined {
  try {
    const data = JSON.parse(text)
    return data && typeof data === 'object' && !Array.isArray(data) ? (data as Ledger) : undefined
  } catch {
    return undefined
  }
}

export function buildView(ledger: Ledger, limit = 5): View {
  const rows = Array.isArray(ledger.milestones) ? ledger.milestones : []
  const count = (s: string) => rows.filter(r => r.status === s).length
  const done = count('done')
  const inProgress = count('in_progress')
  const total = rows.length
  // Same weighting as tools/task_ledger.py: done = 1, in progress = 0.5, the rest 0.
  const progress = total ? Math.round((100 * (done + 0.5 * inProgress)) / total) : 0
  const titles = new Map(rows.map(r => [r.id, r.title]))
  const blocks = new Map<string, number>()
  for (const row of rows) {
    if (row.status !== 'blocked') continue
    for (const dep of row.blocked_by.split(',').filter(Boolean)) blocks.set(dep, (blocks.get(dep) ?? 0) + 1)
  }
  const topBlockers = [...blocks.entries()]
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .slice(0, limit)
    .map(([id, n]) => ({ id, title: titles.get(id) ?? id, blocks: n }))
  const running = (Array.isArray(ledger.subtasks) ? ledger.subtasks : [])
    .filter(s => s.status === 'running')
    .map(s => ({ task: s.task_id, agent: s.agent, description: s.description }))
  const current = ledger.current
    ? { id: ledger.current.id, title: ledger.current.title, steps: (ledger.current.steps ?? []).map(s => s.text) }
    : undefined
  return {
    total, done, blocked: count('blocked'), inProgress, todo: count('todo'), progress,
    current, topBlockers, running, syncedAt: ledger.synced_at ?? '',
  }
}

export function clip(text: string, width: number): string {
  return text.length <= width ? text : text.slice(0, Math.max(0, width - 1)) + '…'
}
