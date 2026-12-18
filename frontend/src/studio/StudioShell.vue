<script setup>
import { Layers2, ArrowUpRight, MoveRight, X, BookOpen } from '@lucide/vue'
import { ref } from 'vue'
import './studio.css'

const about = ref(null)
const staticDemo = import.meta.env.VITE_STATIC_DEMO === 'true'
</script>

<template>
  <div class="studio">
    <header class="masthead">
      <div class="wrap mast-inner">
        <RouterLink class="brand" to="/"><span class="brand-mark"><Layers2 :size="21" /></span>AnkiGen</RouterLink>
        <nav aria-label="Навигация">
          <RouterLink class="nav-home" to="/">Мастерская</RouterLink>
          <button @click="about.showModal()">О проекте</button>
        </nav>
        <span class="lang">EN <MoveRight :size="14" /> RU</span>
      </div>
    </header>
    <main class="wrap content"><RouterView :key="$route.path" /></main>
    <footer class="wrap colophon">
      <span><BookOpen :size="15" /> AnkiGen</span>
      <a href="https://github.com/alberto-de-swerto/anki_deck">Репозиторий <ArrowUpRight :size="14" /></a>
    </footer>
    <dialog ref="about" aria-labelledby="about-title" @click="event => { if (event.target === about) about.close() }">
      <button class="dismiss" aria-label="Закрыть" @click="about.close()"><X /></button>
      <h2 id="about-title">О мастерской</h2>
      <p>Выберите английский текст, отметьте нужные слова и проверьте перевод. Мастерская сохранит предложение, в котором встретилось каждое слово.</p>
      <p>{{ staticDemo ? 'CSV и пакеты Anki создаются прямо в браузере.' : 'CSV создаётся в браузере. Для файла Anki выбранные карточки отправляются в локальный API.' }} Откройте скачанный файл .apkg в Anki, чтобы начать повторение.</p>
      <a href="https://github.com/alberto-de-swerto/anki_deck">AnkiGen на GitHub ↗</a>
    </dialog>
  </div>
</template>
