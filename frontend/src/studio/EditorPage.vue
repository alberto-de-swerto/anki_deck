<script setup>
import { computed, ref, watch } from 'vue'
import { ArrowLeft, ArrowRight, Check, ChevronLeft, ChevronRight, Download, FileText, RotateCw, Search } from '@lucide/vue'
import { dictionary } from './library'
import { csvFor, exportDeck, extractCards, passage, sampleCards, saveFile } from './deck'

const props = defineProps({ source: { type: String, required: true } })
const custom = props.source === 'text'
const sample = props.source === 'sample'
const storageKey = 'ankigen.editor.v1.' + props.source
function initialDraft() {
  const cards = sample ? sampleCards(dictionary) : custom ? [] : [...dictionary.values()]
  return {
    name: sample ? 'At first light' : custom ? 'Моя колода' : 'Базовый словарь',
    text: custom ? '' : sample ? passage : '',
    cards: cards.map((card, index) => ({ ...card, selected: sample || index < 10 })),
  }
}
function restore() {
  try {
    const draft = JSON.parse(sessionStorage.getItem(storageKey))
    if (draft && typeof draft.name === 'string' && typeof draft.text === 'string' && Array.isArray(draft.cards)
        && draft.cards.every(card => typeof card.word === 'string' && typeof card.word_translation === 'string')) return draft
  } catch { /* Storage can be disabled. */ }
  return initialDraft()
}
const draft = ref(restore())
const index = ref(0)
const flipped = ref(false)
const query = ref('')
const error = ref('')
const status = ref('')
const busy = ref(false)
const inputMode = ref(custom && !draft.value.cards.length)
const card = computed(() => draft.value.cards[index.value])
const filtered = computed(() => draft.value.cards.map((card, i) => ({ card, i }))
  .filter(({card}) => card.word.includes(query.value.trim().toLowerCase())))
const selected = computed(() => draft.value.cards.filter(card => card.selected))
const missing = computed(() => selected.value.filter(card => !card.word_translation.trim()))
const available = computed(() => selected.value.length && !missing.value.length && draft.value.name.trim() && !busy.value)
watch(draft, value => {
  status.value = ''
  try { sessionStorage.setItem(storageKey, JSON.stringify(value)) } catch { /* Editing still works. */ }
}, { deep: true })
function inspect(i) {
  index.value = i
  flipped.value = false
}
function analyze() {
  error.value = ''
  const cards = extractCards(draft.value.text, dictionary)
  if (!cards.length) { error.value = 'Введите хотя бы одно английское слово для изучения.'; return }
  if (cards.length > 500) { error.value = 'Сократите отрывок до 500 разных слов.'; return }
  if (cards.some(card => card.context_sentence.length > 4000 || card.word.length > 4000)) {
    error.value = 'Разделите длинные предложения точками или переносами строк.'; return
  }
  const old = new Map(draft.value.cards.map(card => [card.word, card]))
  draft.value.cards = cards.map(fresh => {
    const previous = old.get(fresh.word)
    return { ...fresh, word_translation: previous?.word_translation || fresh.word_translation, selected: previous?.selected ?? true }
  })
  query.value = ''
  inspect(0)
  inputMode.value = false
}
async function download(format) {
  if (!available.value) return
  error.value = ''
  busy.value = true
  const name = draft.value.name.trim()
  const cards = selected.value.map(({selected, ...card}) => ({...card}))
  try {
    const blob = format === 'csv' ? new Blob(['\ufeff', csvFor(cards)], { type: 'text/csv;charset=utf-8' }) : await exportDeck(name, cards)
    saveFile(blob, name + '.' + format)
    status.value = 'Файл готов к скачиванию.'
  } catch (e) {
    error.value = e instanceof TypeError ? 'Нет связи с API. Проверьте запуск сервера или скачайте CSV.' : e.message
  } finally { busy.value = false }
}
</script>

<template>
  <RouterLink class="back" to="/"><ArrowLeft :size="15" /> В мастерскую</RouterLink>
  <div class="editor-heading"><span class="eyebrow">{{ custom ? 'СВОЙ ТЕКСТ' : sample ? 'ТЕКСТ ДЛЯ ПРАКТИКИ' : 'КОЛЛЕКЦИЯ' }}</span>
    <h1>{{ sample ? 'At first light' : custom ? 'Из своего текста' : 'Базовый словарь' }}</h1></div>
  <form v-if="inputMode" class="input-panel" @submit.prevent="analyze">
    <label for="passage">Английский текст</label>
    <textarea id="passage" v-model="draft.text" maxlength="24000" rows="8" placeholder="Вставьте отрывок из книги, песни или статьи…" required></textarea>
    <div class="action-line"><button class="primary">Найти слова <ArrowRight :size="17" /></button><small>{{ draft.text.length }} / 24 000</small></div>
  </form>
  <template v-else>
    <details v-if="draft.text" class="original"><summary>Исходный текст</summary><p lang="en">{{ draft.text }}</p></details>
    <button v-if="custom" class="text-btn" @click="inputMode = true">Изменить отрывок</button>
    <div class="work-grid">
      <section class="panel picker">
        <div class="panel-heading"><h2>Слова</h2><span>{{ selected.length }} / {{ draft.cards.length }}</span></div>
        <label class="search"><Search :size="17" /><input v-model="query" type="search" placeholder="Найти слово" aria-label="Найти слово" /></label>
        <div class="select-tools"><button @click="filtered.forEach(({card}) => card.selected = true)">Выбрать найденные</button><button @click="filtered.forEach(({card}) => card.selected = false)">Снять выбор</button></div>
        <ul class="words"><li v-for="item in filtered" :key="item.card.word" :class="{active: index === item.i}">
          <input type="checkbox" v-model="item.card.selected" :aria-label="'В колоду: ' + item.card.word" />
          <button @click="inspect(item.i)"><strong lang="en">{{ item.card.word }}</strong><small>{{ item.card.word_translation || 'Нужен перевод' }}</small></button>
        </li></ul>
        <p v-if="!filtered.length">Совпадений нет.</p>
      </section>
      <section v-if="card" class="panel preview">
        <div class="panel-heading"><h2>Карточка</h2><div class="pager"><button aria-label="Предыдущая карточка" :disabled="index === 0" @click="inspect(index - 1)"><ChevronLeft /></button>
          <small>{{ index + 1 }} / {{ draft.cards.length }}</small>
          <button aria-label="Следующая карточка" :disabled="index === draft.cards.length - 1" @click="inspect(index + 1)"><ChevronRight /></button></div></div>
        <button class="flashcard" @click="flipped = !flipped" :aria-pressed="flipped">
          <span class="eyebrow">{{ flipped ? 'РУССКИЙ' : 'ENGLISH' }}</span>
          <strong>{{ flipped ? (card.word_translation || 'Добавьте перевод') : card.word }}</strong>
          <span>{{ flipped ? card.sentence1_translation : card.context_sentence }}</span>
          <small><RotateCw :size="14" /> Перевернуть</small>
        </button>
        <label for="translation">Перевод слова</label><input id="translation" v-model="card.word_translation" maxlength="4000" placeholder="Введите перевод" />
        <label for="context">Предложение из текста</label><textarea id="context" v-model="card.context_sentence" maxlength="4000" rows="2"></textarea>
      </section>
    </div>
    <section class="export-panel">
      <div><label for="deck-name">Название колоды</label><input id="deck-name" v-model="draft.name" maxlength="100" /></div>
      <div class="export-actions"><button :disabled="!available" class="secondary" @click="download('csv')"><FileText :size="16" /> CSV</button>
        <button :disabled="!available" class="primary" @click="download('apkg')"><Download :size="17" /> {{ busy ? 'Сохранение…' : 'Скачать .apkg' }}</button></div>
    </section>
    <p v-if="missing.length" class="notice">Добавьте перевод или снимите выбор у слов без перевода ({{ missing.length }}).
      <button class="text-btn" @click="query = ''; inspect(draft.cards.indexOf(missing[0]))">Перейти к слову</button></p>
    <p v-else-if="!selected.length" class="notice">Выберите слова для экспорта.</p>
  </template>
  <p v-if="error" role="alert" class="notice">{{ error }}</p>
  <p v-if="status" role="status" class="success"><Check :size="16" /> {{ status }}</p>
</template>
