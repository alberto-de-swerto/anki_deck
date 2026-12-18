import { createRouter, createWebHashHistory } from 'vue-router';
import StudioShell from '@/studio/StudioShell.vue'
import LibraryPage from '@/studio/LibraryPage.vue'
import EditorPage from '@/studio/EditorPage.vue'

import Filter from '@/pages/filter.vue';
import FinalPage from '@/pages/finalPage.vue';
import Input from '@/pages/input.vue';
import Tinder from '@/pages/tinder.vue';
import FilterFromText from '@/pages/filterFromText.vue';
import FilterList from '@/pages/listFilter.vue';
import Review from '@/pages/review.vue';


const routes = [
  { path: '/', component: StudioShell, meta: { studio: true }, children: [
    { path: '', name: 'Welcom', component: LibraryPage },
    { path: 'studio/:source(sample|text|dictionary)', component: EditorPage, props: true },
  ] },
  { path: '/classic', redirect: '/input' },
  { path: '/filter', name: 'Filter', component: Filter },
  { path: '/result', name: 'FinalPage', component: FinalPage},
  { path: '/input', name: 'Input', component: Input},
  { path: '/tinder', name: 'Tinder', component: Tinder},
  { path: '/filterText', name: 'FilterFromText', component: FilterFromText},
  { path: '/filterList', name: 'List', component: FilterList},
  { path: '/review', name: 'Review', component: Review}
];

const router = createRouter({
  history: createWebHashHistory(),
  routes
});

router.beforeEach(to => {
  if (import.meta.env.VITE_STATIC_DEMO === 'true' && !to.meta.studio) return '/'
})

router.afterEach(to => {
  document.body.classList.toggle('legacy', !to.meta.studio)
  window.scrollTo(0, 0)
})

export default router;
