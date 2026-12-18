<script setup>
import { ArrowRight, ArrowUpRight, Feather, LibraryBig, TextCursorInput, Sparkles } from '@lucide/vue'
import { dictionary } from './library'
import warbler from './warbler.webp'
const staticDemo = import.meta.env.VITE_STATIC_DEMO === 'true'
</script>

<template>
  <div class="page-title"><h1>Мастерская слов<span>.</span></h1>
    <p>Собирайте английские слова из любимых текстов в колоды Anki.</p></div>
  <section class="feature" aria-labelledby="field-title">
    <div class="feature-copy">
      <span class="eyebrow"><Feather :size="16" /> ТЕКСТ ДЛЯ ПРАКТИКИ</span>
      <h2 id="field-title" lang="en">At first <em>light</em></h2>
      <p class="excerpt" lang="en">“At first light, a <mark>warbler</mark> rests on a birch branch. A <mark>breeze</mark> stirs the canopy.”</p>
      <div class="feature-action"><RouterLink to="/studio/sample" class="primary">Разобрать пример <ArrowRight :size="17" /></RouterLink>
        <span>8 слов</span></div>
    </div>
    <figure class="plate"><img :src="warbler" alt="Певчая птица на берёзовой ветке" /><figcaption lang="en">warbler <i>/</i> <span lang="ru">пеночка</span></figcaption></figure>
  </section>
  <section aria-labelledby="source-title">
    <div class="section-title"><h2 id="source-title">Создать колоду</h2><span></span></div>
    <div class="sources">
      <RouterLink class="source" to="/studio/text">
        <span class="source-icon"><TextCursorInput /></span><div><h3>Из своего текста</h3><p>Вставьте отрывок из книги, статьи или песни.</p></div><ArrowUpRight class="link-arrow" />
      </RouterLink>
      <RouterLink class="source" to="/studio/dictionary">
        <span class="source-icon gold"><LibraryBig /></span><div><h3>Из базового словаря</h3><p>{{ dictionary.size }} слов с переводом и примерами.</p></div><ArrowUpRight class="link-arrow" />
      </RouterLink>
    </div>
    <RouterLink v-if="!staticDemo" class="ai-link" to="/classic"><Sparkles :size="15" /> Расширенный режим с AI <ArrowUpRight :size="14" /></RouterLink>
  </section>
</template>
