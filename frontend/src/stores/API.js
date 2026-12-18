import { defineStore } from "pinia";

export const useAPIStore = defineStore("API", {
    state: () => ({
        data: {
            unknown_words: [],
            known_words: [],
            count: 10,
            context_sentences: []
        }
    }),
    actions: {
        setState(object) {
            this.data = object
        }
    },
    persist: { storage: sessionStorage }
})
