import { expect, test } from 'claude-code/testing'

import { summary } from '../hooks/register'

const SENT = [
  'Permission denied for ExitPlanMode: The user sent these messages. The review page is still open and shows each edit.',
  'Then call ExitPlanMode again.',
  '',
  String.raw`- At "h2:Storage: keys/li1", on "Key: \"32\": bytes\nValue: id": use "64": bytes`,
  '- At "h2:Storage/d1" (again, because the plan does not contain it): 12 hours</tool_use_error>',
].join('\n')

const result = (output: string | undefined, more = {}) =>
  ({
    plugin: 'nitpickrs',
    surface: 'terminal',
    component: 'ToolResult',
    requestId: 't1',
    props: { tool_use_id: 't1', tool: 'ExitPlanMode', output, isErrored: true, ...more },
  }) as const

test('the messages of the user replace the error text', async $ => {
  const ui = await $.ui.mount(result(SENT))
  const drawn = JSON.stringify(await ui.findAll({ type: 'Text' }))
  expect(drawn).toContain('Claude got your messages')
  expect(drawn).toContain('💬 use \\"64\\": bytes')
  expect(drawn).toContain('💬 12 hours')
  expect(drawn).not.toContain('tool_use_error')
  expect(drawn).not.toContain('Permission denied')
  await ui.unmount()
})

test('a call from a script has no output, so the text of the call is drawn', async ($, on) => {
  on('tool.call', () => ({ result: SENT, text: SENT, isError: true }))
  await $.tool.call({ tool: 'ExitPlanMode', tool_use_id: 't1' })
  const ui = await $.ui.mount(result(undefined))
  expect(JSON.stringify(await ui.findAll({ type: 'Text' }))).toContain('💬 use \\"64\\": bytes')
  await ui.unmount()
})

for (const [name, output, more] of [
  ['another error', 'The plan file is missing', {}],
  ['the expanded view', SENT, { isExpanded: true }],
  ['another tool', SENT, { tool: 'Bash' }],
] as const) {
  test(`${name} keeps the drawing of Claude Code`, async ($, on) => {
    on('ui.render', () => ({ type: 'Text', props: {}, children: ['own drawing'] }))
    const ui = await $.ui.mount(result(output, more))
    expect(JSON.stringify(await ui.findAll({ type: 'Text' }))).toContain('own drawing')
    await ui.unmount()
  })
}

test('each other message of the hook has a quiet line', () => {
  expect(summary('The user did not answer yet. The review page is still open, and')?.[0]).toContain('waits for you')
  expect(summary('Correct the review mark and call ExitPlanMode again. line 3')?.[0]).toContain('review mark')
  expect(
    summary('The review ended without approval. The plan does not contain these messages.\n\n- At "p1": why?'),
  ).toEqual(['nitpickrs: you closed the page. Claude adds your messages to the plan', '💬 why?'])
  expect(summary(undefined)).toBe(null)
})
