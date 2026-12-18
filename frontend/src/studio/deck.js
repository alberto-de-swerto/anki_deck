import Papa from 'papaparse'

export const fields = ['word', 'lemma', 'context_sentence', 'word_translation', 'sentence1', 'sentence1_translation']
export const passage = 'At first light, a warbler rests on a birch branch. A breeze stirs the canopy. Beyond the clearing, a narrow trail leads to a stream.'
const fieldNotes = {
  warbler: 'пеночка, певчая птица', birch: 'берёза', branch: 'ветка',
  breeze: 'лёгкий ветерок', canopy: 'полог леса', clearing: 'поляна',
  trail: 'тропа', stream: 'ручей',
}
const stopWords = new Set(('the a an and or but so if in into of on at to for by as with from ' +
  'it its this that these those am is are was were be been being have has had ' +
  'i you he she we they me my your his her our their do does did').split(' '))

export function fromRow(row) {
  return Object.fromEntries(fields.map((field, index) => [field, (row[index] ?? '').trim()]))
}

export function dictionaryFromCSV(text) {
  const rows = Papa.parse(text.trim(), { delimiter: ';', skipEmptyLines: true }).data.slice(1)
  const map = new Map()
  for (const row of rows) {
    const card = fromRow(row)
    if (card.word_translation && !map.has(card.word.toLowerCase())) map.set(card.word.toLowerCase(), card)
  }
  return map
}

export function extractCards(text, dictionary) {
  const found = new Map()
  for (const match of text.matchAll(/[^.!?\n]+[.!?]*/g)) {
    const context = match[0].trim()
    for (const token of context.match(/[a-z]+(?:['’-][a-z]+)*/gi) ?? []) {
      const word = token.toLowerCase().replaceAll('’', "'")
      if (word.length < 2 || stopWords.has(word) || found.has(word)) continue
      const entry = dictionary.get(word)
      found.set(word, {
        ...fromRow([word, word, context, Object.hasOwn(fieldNotes, word) ? fieldNotes[word] : '']),
        ...entry,
        context_sentence: context,
      })
    }
  }
  return [...found.values()]
}

export function sampleCards(dictionary) {
  return extractCards(passage, dictionary).filter(card => Object.hasOwn(fieldNotes, card.word))
}

export function csvFor(cards) {
  return Papa.unparse([fields, ...cards.map(card => fields.map(field => card[field]))], { delimiter: ';' })
}

export function saveFile(blob, filename) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.append(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export async function exportDeck(name, cards) {
  if (import.meta.env.VITE_STATIC_DEMO === 'true') {
    const { browserDeck } = await import('./browser-apkg')
    return browserDeck(name, cards)
  }
  const response = await fetch('/api/export', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, cards }),
  })
  if (!response.ok || !response.headers.get('content-type')?.includes('octet-stream')) {
    if (response.status === 422) throw new Error('Проверьте название, переводы и повторяющиеся слова.')
    throw new Error('Сервис Anki недоступен. Повторите попытку или сохраните CSV.')
  }
  return response.blob()
}
