/**
 * task-ledger — Claude Mod
 *
 * A read-only side pane that renders .ai/tasks.json (written by tools/task_ledger.py): overall
 * progress, the task and step in progress, and the milestones that block the most work.
 *
 *   `/ledger` opens it (or reads the file again) · `/ledger close` closes it
 *
 * It only reads one file and writes nothing. Built from the structure of the stack-viewer mod
 * (davila7/claude-code-templates, MIT): the `$` calls below are the ones that mod uses. This file
 * has not been run inside Claude Code; check it with `claude plugin validate` and `/ledger`.
 *
 * Options (pluginConfigs["task-ledger@skills-dir"].options):
 *   path: string      ledger file relative to the session folder (default .ai/tasks.json)
 *   columns: number   width asked for the docked pane (default 56)
 */
import type { Register } from 'claude-code'
import { buildView, clip, parseLedger } from './view.ts'
import type { View } from './view.ts'

const PANE = 'task-ledger'
const COMMAND = 'ledger'
const ORANGE = '#d97757'
const IVORY = '#faf9f5'
const GRAY = '#b0aea5'

let isOpen = false
let view: View | undefined
let error: string | undefined

async function load($: any, path: string) {
  try {
    const cwd: string = await $.session.cwd()
    const text = await $.fs.read(`${cwd.replace(/\\/g, '/')}/${path}`)
    const ledger = typeof text === 'string' ? parseLedger(text) : undefined
    if (!ledger) throw new Error(`${path} is not a ledger file`)
    view = buildView(ledger)
    error = undefined
  } catch (err) {
    view = undefined
    error = `could not read ${path}: ${err}. Run: python3 tools/task_ledger.py sync`
  }
}

export const register: Register = (on, options) => {
  const path = typeof options.path === 'string' && options.path ? options.path : '.ai/tasks.json'
  const columns = Math.min(120, Math.max(40, typeof options.columns === 'number' ? options.columns : 56))

  on('session.start', async ($, e, next) => {
    const r = await next(e)
    await $.command
      .register({
        name: COMMAND,
        description: 'Show the task ledger: progress, current task and step, top blockers (close|refresh)',
        argumentHint: '[close|refresh]',
        immediate: true,
      })
      .catch((err: unknown) => $.ui.log(`task-ledger: /${COMMAND} not registered: ${err}`))
    return r
  })

  on('command.run', { command: COMMAND }, async ($, e) => {
    const arg = e.args.trim().toLowerCase()
    if (arg === 'close' || arg === 'stop') {
      await $.ui.close({ id: PANE }).catch(() => undefined)
      isOpen = false
      return { text: 'task-ledger closed' }
    }
    await load($, path)
    if (arg !== 'refresh' || !isOpen) {
      try {
        await $.ui.open({ id: PANE, title: 'ledger', focus: true, columns })
      } catch (err) {
        isOpen = false
        return { text: `task-ledger: pane not opened: ${err}` }
      }
    }
    isOpen = true
    $.ui.invalidate('ui.render')
    return arg === 'refresh' ? {} : { text: 'task-ledger open' }
  })

  on('ui.close', async ($, e, next) => {
    if (e.id === PANE) isOpen = false
    return next(e)
  })

  on('ui.render', { component: 'Pane' }, async ($, e, next) => {
    if (e.requestId !== PANE) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    const width = Math.max(20, (e.props?.bodyColumns ?? columns) - 4)
    const v = view
    return (
      <Box flexDirection="column" paddingX={1}>
        <Box columnGap={2}>
          <Text bold color={ORANGE}>task ledger</Text>
          <Button
            label="refresh"
            hotkey="r"
            onPress={async () => {
              await load($, path)
              $.ui.invalidate('ui.render')
            }}
          />
          <Button
            label="close"
            hotkey="q"
            onPress={async () => {
              await $.ui.close({ id: PANE }).catch(() => undefined)
              isOpen = false
            }}
          />
        </Box>
        {error || !v ? (
          <Text color={GRAY} wrap="truncate-end">{error ?? 'no ledger loaded'}</Text>
        ) : (
          <Box flexDirection="column">
            <Text color={IVORY}>{`${v.progress}%  done ${v.done}/${v.total}  in progress ${v.inProgress}  blocked ${v.blocked}  to do ${v.todo}`}</Text>
            <Box marginBottom={1} flexDirection="column">
              <Text bold color={IVORY}>current</Text>
              {v.current ? (
                <Box flexDirection="column">
                  <Text color={IVORY} wrap="truncate-end">{clip(`${v.current.id}  ${v.current.title}`, width)}</Text>
                  {v.current.steps.slice(-5).map((s, i) => (
                    <Text key={String(i)} color={GRAY} wrap="truncate-end">{clip(`  ${s}`, width)}</Text>
                  ))}
                </Box>
              ) : (
                <Text color={GRAY}>none (python3 tools/task_ledger.py start ID)</Text>
              )}
            </Box>
            <Box marginBottom={1} flexDirection="column">
              <Text bold color={IVORY}>{`running now (${v.running.length})`}</Text>
              {v.running.length === 0 ? (
                <Text color={GRAY}>no subagents or subtasks</Text>
              ) : (
                v.running.slice(0, 8).map((r, i) => (
                  <Text key={String(i)} color={GRAY} wrap="truncate-end">{clip(`${r.task}  ${r.agent}  ${r.description}`, width)}</Text>
                ))
              )}
            </Box>
            <Text bold color={IVORY}>blocks the most work</Text>
            {v.topBlockers.map(b => (
              <Text key={b.id} color={GRAY} wrap="truncate-end">{clip(`${b.id}  ${b.title}  (${b.blocks})`, width)}</Text>
            ))}
            {v.syncedAt ? <Text color={GRAY}>{`synced ${v.syncedAt}`}</Text> : null}
          </Box>
        )}
      </Box>
    )
  })
}
