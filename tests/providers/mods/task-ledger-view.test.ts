import { test } from 'node:test'
import assert from 'node:assert/strict'
import { buildView, clip, parseLedger } from '../../../providers/claude/mods/task-ledger/hooks/view.ts'

const rows = [
  { id: 'A', title: 'a', track_name: 't', status: 'done', blocked_by: '' },
  { id: 'B', title: 'b', track_name: 't', status: 'in_progress', blocked_by: '' },
  { id: 'C', title: 'c', track_name: 't', status: 'blocked', blocked_by: 'B' },
  { id: 'D', title: 'd', track_name: 't', status: 'blocked', blocked_by: 'B,C' },
  { id: 'E', title: 'e', track_name: 't', status: 'todo', blocked_by: '' },
]

test('counts and progress use the board weighting', () => {
  const v = buildView({ milestones: rows })
  assert.deepEqual([v.total, v.done, v.inProgress, v.blocked, v.todo, v.progress], [5, 1, 1, 2, 1, 30])
})

test('top blockers are ordered by how much they block', () => {
  const v = buildView({ milestones: rows })
  assert.deepEqual(v.topBlockers.map(b => [b.id, b.blocks]), [['B', 2], ['C', 1]])
})

test('current task carries its steps', () => {
  const v = buildView({ milestones: rows, current: { id: 'B', title: 'b', steps: [{ text: 'plan' }] } })
  assert.deepEqual(v.current, { id: 'B', title: 'b', steps: ['plan'] })
})

test('running subtasks are listed with their task', () => {
  const v = buildView({
    milestones: rows,
    subtasks: [
      { id: 'a', task_id: 'B', kind: 'subagent', agent: 'Explore', description: 'map', status: 'running' },
      { id: 'b', task_id: 'B', kind: 'subagent', agent: 'Plan', description: 'plan', status: 'done' },
    ],
  })
  assert.deepEqual(v.running, [{ task: 'B', agent: 'Explore', description: 'map' }])
  assert.deepEqual(buildView({ milestones: rows }).running, [])
})

test('an empty or broken ledger does not throw', () => {
  assert.equal(buildView({}).total, 0)
  assert.equal(parseLedger('not json'), undefined)
  assert.equal(parseLedger('[]'), undefined)
})

test('clip shortens with an ellipsis', () => {
  assert.equal(clip('abcdef', 4), 'abc…')
  assert.equal(clip('abc', 4), 'abc')
})
