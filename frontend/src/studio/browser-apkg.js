// The sample package supplies the same note type, schema and card template as the API.
import initSqlJs from 'sql.js'
import wasmUrl from 'sql.js/dist/sql-wasm.wasm?url'
import { unzipSync, zipSync, strToU8 } from 'fflate'
import sampleUrl from '../../../docs/preview/at-first-light.apkg?url'
import { fields } from './deck'

const encoder = new TextEncoder()
const base91 = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!#$%&()*+,-./:;<=>?@[]^_`{|}~'

async function hash(text) {
  return new DataView(await crypto.subtle.digest('SHA-256', encoder.encode(text)))
}

// Match genanki.guid_for(deck_id, word) so both exporters update the same note.
async function guidFor(deckId, word) {
  let number = (await hash(deckId + '__' + word.toLowerCase())).getBigUint64(0)
  let result = ''
  while (number > 0n) {
    result = base91[Number(number % 91n)] + result
    number /= 91n
  }
  return result
}

function html(text) {
  const escapes = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;', '\n': '<br>' }
  return text.trim().replace(/[&<>"'\n]/g, c => escapes[c])
}

export async function browserDeck(name, cards) {
  const [SQL, response, digest] = await Promise.all([
    initSqlJs({ locateFile: () => wasmUrl }), fetch(sampleUrl), hash(name),
  ])
  if (!response.ok) throw new Error('Не удалось загрузить шаблон Anki. Повторите попытку.')
  const template = unzipSync(new Uint8Array(await response.arrayBuffer()))
  const db = new SQL.Database(template['collection.anki2'])
  try {
    const now = Date.now()
    const mod = Math.floor(now / 1000)
    const deckId = digest.getUint32(0) % (2 ** 30) + 2 ** 30
    const [deckJson, modelJson] = db.exec('SELECT decks, models FROM col')[0].values[0]
    const decks = JSON.parse(deckJson)
    const models = JSON.parse(modelJson)
    const model = Object.values(models)[0]
    const deck = Object.values(decks).find(d => d.id !== 1)
    delete decks[deck.id]
    Object.assign(deck, {id: deckId, name, mod})
    decks[deckId] = deck
    Object.assign(model, {did: deckId, mod})
    db.run('BEGIN; DELETE FROM notes; DELETE FROM cards;')
    db.run('UPDATE col SET decks=?, models=?, mod=?', [JSON.stringify(decks), JSON.stringify(models), now])
    for (const [index, card] of cards.entries()) {
      const noteId = now + 2 * index
      const values = fields.map(field => html(card[field]))
      const guid = await guidFor(deckId, card.word)
      db.run('INSERT INTO notes(id,guid,mid,mod,usn,tags,flds,sfld,csum,flags,data) VALUES(?,?,?,?, -1, ?,?,?,0,0,?)',
        [noteId, guid, model.id, mod, '', values.join('\x1f'), values[0], ''])
      db.run('INSERT INTO cards(id,nid,did,ord,mod,usn,type,queue,due,ivl,factor,reps,lapses,left,odue,odid,flags,data) VALUES(?,?,?,0,?,-1,0,0,?,0,0,0,0,0,0,0,0,?)',
        [noteId + 1, noteId, deckId, mod, index, ''])
    }
    db.run('COMMIT')
    const bytes = zipSync({'collection.anki2': db.export(), media: strToU8('{}')})
    return new Blob([bytes], {type:'application/octet-stream'})
  } finally { db.close() }
}
