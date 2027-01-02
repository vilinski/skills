import type { Register } from 'claude-code'

// The hook review_plan.py can send a message to Claude only as a refusal of ExitPlanMode.
// Claude Code draws each refusal as an error. This module draws a quiet line in its place.
// Claude still reads the full text, and ctrl+o shows it.
// Each text below is a part of a message in review_plan.py. Change both files together.
export const SENT = 'The user sent these messages. The review page is still open'
export const CLOSED = 'The review ended without approval. The plan does not contain these messages.'
export const WAITING = 'The user did not answer yet. The review page is still open'
export const INVALID_MARK = 'Correct the review mark and call ExitPlanMode again.'

// The place and the quote are JSON strings.
const MESSAGE = /^- At "(?:[^"\\]|\\.)*"(?:, on "(?:[^"\\]|\\.)*")?(?: \(again, [^)]*\))?: (.*)$/

/** Returns the lines for the user, or null when the text is not from the review. */
export function summary(output: unknown): string[] | null {
  if (typeof output !== 'string') return null
  if (output.includes(WAITING)) return ['nitpickrs: the review page is open and waits for you']
  if (output.includes(INVALID_MARK)) return ['nitpickrs: Claude corrects a review mark in the plan']
  const isClosed = output.includes(CLOSED)
  if (!isClosed && !output.includes(SENT)) return null
  const messages = output.replace('</tool_use_error>', '').split('\n').flatMap(line => MESSAGE.exec(line)?.[1] ?? [])
  const head = isClosed
    ? 'nitpickrs: you closed the page. Claude adds your messages to the plan'
    : 'nitpickrs: Claude got your messages'
  return [head, ...messages.map(text => `💬 ${text}`)]
}

export const register: Register = on => {
  // A call from a script (code mode) draws its error without `output`. So keep the text of each refusal.
  const refusals = new Map<string, string>()

  on('tool.call', { tool: 'ExitPlanMode' }, async ($, e, next) => {
    const answer = await next(e)
    const text = [answer.deny, answer.text, answer.result].find(part => summary(part))
    if (e.tool_use_id && typeof text === 'string') refusals.set(e.tool_use_id, text)
    return answer
  })

  on('ui.render', { component: 'ToolResult' }, async ($, e, next) => {
    const { tool, isErrored, isExpanded, output, tool_use_id } = e.props
    if (tool !== 'ExitPlanMode' || !isErrored || isExpanded) return next(e)
    const lines = summary(output ?? refusals.get(tool_use_id))
    if (!lines) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    // The terminal marks a result with this sign and indents the lines below it.
    const isTerminal = e.surface === 'terminal'
    return (
      <Box flexDirection="column" paddingLeft={isTerminal ? 2 : 0}>
        {lines.map((line, i) => (
          <Text key={String(i)} dimColor={i === 0}>
            {isTerminal ? (i === 0 ? '⎿  ' : '   ') + line : line}
          </Text>
        ))}
      </Box>
    )
  })
}
