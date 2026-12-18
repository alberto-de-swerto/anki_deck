import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import Papa from 'papaparse'
import { csvFor, dictionaryFromCSV, extractCards, fields, sampleCards } from '../src/studio/deck.js'

const raw = readFileSync(new URL('../src/studio/basic_words.csv', import.meta.url), 'utf8')
const dictionary = dictionaryFromCSV(raw)

test('starter dictionary excludes the header and duplicate headwords', () => {
  assert.equal(dictionary.size, 287)
  assert.equal(dictionary.has('en_word'), false)
  assert.equal(dictionary.get('apple').word_translation, 'яблоко')
})

test('practice passage yields eight translated words in reading order', () => {
  const cards = sampleCards(dictionary)
  assert.equal(cards.length, 8)
  assert.equal(cards[0].word, 'warbler')
  for (const card of cards) {
    assert.ok(card.word_translation)
    assert.ok(card.context_sentence.includes(card.word))
  }
})

test('custom passage keeps first context, case-folds repeats and leaves new translations editable', () => {
  const cards = extractCards("An apple. APPLE again! A moonbeam.", dictionary)
  assert.deepEqual(cards.map(c => c.word), ['apple', 'again', 'moonbeam'])
  assert.equal(cards[0].context_sentence, 'An apple.')
  assert.equal(cards.at(-1).word_translation, '')
})

test('CSV round-trips quotes, semicolons and line breaks', () => {
  const card = {...dictionary.get('apple'), context_sentence: 'An "apple";\non a branch.'}
  const parsed = Papa.parse(csvFor([card]), { delimiter: ';', header: true })
  assert.deepEqual(parsed.meta.fields, fields)
  assert.deepEqual(parsed.data, [card])
})

test('object property names in a passage remain ordinary vocabulary', () => {
  const [card] = extractCards('Constructor.', dictionaryFromCSV('Header'))
  assert.equal(card.word_translation, '')
})
