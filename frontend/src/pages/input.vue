<script>
import router from '@/router';
import { useUserTextStoreV } from '@/stores/userTextV';
import { useUserTextStore } from '@/stores/userText';


export default {
    data() {
        return { userText: '', userText2: '', error: '', busy: false }
    },
    methods: {
        async handleSubmit() {
            this.error = ''
            this.busy = true
            try {
                let text = this.userText.trim()
                if (!text && this.userText2.trim()) {
                    const response = await fetch('/api/fetch-music/post', {
                        method: 'POST', headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({query: this.userText2.trim()})
                    })
                    if (!response.ok) throw new Error((await response.json()).detail)
                    text = await response.text()
                }
                const context = (text.match(/[^.!?\n]+[.!?]*/g) || []).map(s => s.trim()).filter(Boolean)
                const words = new Map()
                context.forEach((sentence, sentenceIndex) => {
                    for (const token of sentence.match(/[a-z]+(?:['’-][a-z]+)*/gi) || []) {
                        const word = token.toLowerCase()
                        if (word.length > 2 && !words.has(word)) words.set(word, {word, sentenceIndex, class: 'default'})
                    }
                })
                if (words.size < 5 || words.size > 3000) throw new Error('В тексте должно быть от 5 до 3000 разных английских слов.')
                const store = useUserTextStoreV()
                store.setText([...words.values()])
                store.setContext(context)
                useUserTextStore().setText(context.join('\n'))
                router.push({name: 'Filter'})
            } catch (error) {
                this.error = error.message
            } finally { this.busy = false }
        }
    }
}
</script>
<template>
    <main>
        <RouterLink to="/">← В мастерскую</RouterLink>
        <h1 class="header">Расширенный режим с AI</h1>
        <form class="form-container" @submit.prevent="handleSubmit">
            <label for="text">Английский текст</label>
            <textarea id="text" v-model="userText" maxlength="24000" placeholder="Вставьте отрывок из книги или песни"></textarea>
            <p>Для генерации примеров серверу нужен ключ OpenAI. Выбранные слова и контекст будут отправлены в OpenAI.</p>
            <label for="text2">Или найдите текст песни через Genius</label>
            <textarea id="text2" v-model="userText2" placeholder="Исполнитель - Название"></textarea>
            <p v-if="error" role="alert">{{ error }}</p>
            <button type="submit" class="submit" :disabled="busy">{{ busy ? 'Загрузка…' : 'Выбрать параметры' }}</button>
        </form>
    </main>
</template>
<style scoped>
main { max-width: 640px; margin: 2rem auto; font-family: system-ui, sans-serif }
.header { font-size: clamp(26px, 5vw, 36px) }
.form-container { display: grid; gap: .75rem }
textarea { min-height: 65px; padding: 1rem; border: 1px solid #aeb8af; border-radius: 6px; font: inherit }
#text { min-height: 180px }
button { padding: .8rem 1rem; justify-self: start; border: 0; border-radius: 6px; font: inherit }
</style>
