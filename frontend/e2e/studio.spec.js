import { test, expect } from '@playwright/test'
import { readFile } from 'node:fs/promises'

test('review, reload and export an edited deck in both formats', async ({page}) => {
  await page.goto('/')
  await page.getByRole('link', {name:'Разобрать пример'}).click()
  await page.getByLabel('Перевод слова').fill('лесная певчая птица')
  await page.getByLabel('В колоду: birch', {exact:true}).uncheck()
  await page.reload()
  await expect(page.getByLabel('Перевод слова')).toHaveValue('лесная певчая птица')
  await expect(page.getByLabel('В колоду: birch', {exact:true})).not.toBeChecked()
  const csvDownload = page.waitForEvent('download')
  await page.getByRole('button', {name:'CSV',exact:true}).click()
  const csv = await readFile(await (await csvDownload).path(), 'utf8')
  expect(csv).toContain('лесная певчая птица')
  expect(csv).not.toContain('\nbirch;')
  const download = page.waitForEvent('download')
  await page.getByRole('button', {name:'Скачать .apkg'}).click()
  const result = await download
  expect(result.suggestedFilename()).toBe('At first light.apkg')
  expect((await readFile(await result.path())).subarray(0, 2).toString()).toBe('PK')
})

test('custom text with a missing translation on mobile', async ({page}) => {
  await page.setViewportSize({width: 390, height: 844})
  await page.goto('/')
  await page.getByRole('link', {name: /Из своего текста/}).click()
  await page.getByLabel('Английский текст').fill('A moonbeam.')
  await page.getByRole('button', {name: 'Найти слова'}).click()
  await expect(page.getByRole('button', {name:'Скачать .apkg'})).toBeDisabled()
  await page.getByLabel('Перевод слова').fill('лунный луч')
  await expect(page.getByRole('button', {name:'Скачать .apkg'})).toBeEnabled()
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390)
})

test('filter and select a starter word', async ({page}) => {
  await page.goto('/#/studio/dictionary')
  await page.getByRole('button', {name:'Снять выбор'}).click()
  await page.getByRole('searchbox').fill('apple')
  await page.getByLabel('В колоду: apple', {exact:true}).check()
  await expect(page.getByRole('button', {name:'Скачать .apkg'})).toBeEnabled()
})
