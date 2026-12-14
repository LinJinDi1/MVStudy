// @vitest-environment jsdom
import { afterEach, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import ReviewWorkbench from './ReviewWorkbench.vue'
import { fetchReview, reviewSource } from './api'

vi.mock('./api', () => ({ fetchReview: vi.fn(), reviewSource: vi.fn() }))

const report = id => ({ review_id: id, rule_version: '1.1', summary: '完成', findings: [] })
let page

afterEach(() => {
  page.unmount()
  vi.resetAllMocks()
  vi.unstubAllGlobals()
})

async function start(authenticated = true) {
  const writeText = vi.fn().mockResolvedValue(undefined)
  vi.stubGlobal('navigator', { clipboard: { writeText } })
  reviewSource.mockResolvedValue(report('current'))
  page = mount(ReviewWorkbench, {
    props: { authenticated },
    global: { stubs: { RouterLink: true } },
  })
  await page.get('.editor-foot button').trigger('click')
  await flushPromises()
  return writeText
}

async function restore() {
  fetchReview.mockResolvedValue({ ...report('saved'), submission_id: 's1', file_id: 'f1' })
  await page.get('#review-id').setValue('saved')
  await page.get('form').trigger('submit')
  await flushPromises()
}

it('copies only the current ID and hides it after edits', async () => {
  const writeText = await start()
  await page.get('.review-copy').trigger('click')
  await flushPromises()
  expect(writeText).toHaveBeenCalledWith('current')
  expect(page.get('.review-record-id').text()).toContain('已复制')
  await page.get('textarea').setValue('x')
  expect(page.find('.review-record-id').exists()).toBe(false)
})

it('ignores late clipboard feedback and copies the restored ID', async () => {
  const writeText = await start()
  let resolveCopy
  writeText.mockReturnValueOnce(new Promise(resolve => { resolveCopy = resolve }))
  await page.get('.review-copy').trigger('click')
  await restore()
  resolveCopy()
  await flushPromises()
  expect(page.text()).not.toContain('已复制')
  expect(page.get('.review-location-note').text()).toContain('作业提交 s1')
  expect(page.get('.review-location-note').text()).toContain('文件 f1')
  await page.get('.review-copy').trigger('click')
  expect(writeText).toHaveBeenLastCalledWith('saved')
})

it.each(['denied', 'unavailable'])('keeps the ID selectable if clipboard is %s', async reason => {
  const writeText = await start()
  if (reason === 'denied') writeText.mockRejectedValueOnce(new Error('denied'))
  else vi.stubGlobal('navigator', {})
  await page.get('.review-copy').trigger('click')
  await flushPromises()
  expect(page.get('.review-record-id code').text()).toBe('current')
  expect(page.text()).toContain('手动复制')
})

it('keeps the copy control out of the demo', async () => {
  await start(false)
  expect(page.find('.review-record-id').exists()).toBe(false)
})

it.each(['c', 'java'])('selects the first line of a multiline %s finding', async language => {
  await start()
  await page.get('select').setValue(language)
  await page.get('textarea').setValue('code\n中文\n@@@\n???\nend')
  reviewSource.mockResolvedValue({ ...report('r'), findings: [{ id: 'f', line_start: 3, line_end: 4 }] })
  await page.get('.editor-foot button').trigger('click')
  await flushPromises()
  const input = page.get('textarea').element
  input.scrollIntoView = vi.fn()
  const link = page.get('.review-line-link')
  expect(link.text()).toBe('第 3–4 行')
  await link.trigger('click')
  expect(input.value.slice(input.selectionStart, input.selectionEnd)).toBe('@@@')
})
