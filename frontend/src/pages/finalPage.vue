<script setup>
import { computed, ref } from 'vue'
import { useUserTextStoreV } from '@/stores/userTextV'
import { fromRow, csvFor, exportDeck, saveFile } from '@/studio/deck'

const store = useUserTextStoreV()
const cards = computed(() => store.csvData.map(fromRow))
const error = ref('')
const busy = ref(false)
async function download(format) {
  busy.value = true
  error.value = ''
  try {
    const blob = format === 'csv' ? new Blob(['\ufeff', csvFor(cards.value)], {type: 'text/csv;charset=utf-8'}) : await exportDeck('AnkiGen', cards.value)
    saveFile(blob, 'AnkiGen.' + format)
  } catch (e) { error.value = e.message }
  finally { busy.value = false }
}
</script>
<template>
  <main class="result">
    <h1>{{ cards.length ? 'Ваша колода готова' : 'Колода пуста' }}</h1>
    <template v-if="cards.length">
      <p>Карточек для повторения: {{ cards.length }}</p>
      <button :disabled="busy" @click="download('csv')">Скачать CSV</button>
      <button :disabled="busy" @click="download('apkg')">Скачать .apkg</button>
    </template>
    <p v-if="error" role="alert">{{ error }}</p>
    <RouterLink to="/">Вернуться в мастерскую</RouterLink>
  </main>
</template>
<style scoped>
.result { max-width: 580px; margin: 4rem auto; text-align: center; font-family: system-ui, sans-serif }
button { padding: .8rem 1.2rem; margin: .4rem; border: 0; border-radius: 6px; cursor: pointer }
a { display: block; margin-top: 2rem }
</style>
