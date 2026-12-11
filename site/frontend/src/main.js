import {
  createApp
} from 'vue'
import App from './App.vue'
import router from './router'
import {
  loadFonts
} from './plugins/webfontloader'
import {
  createVuetify
} from 'vuetify'
import store from '@/store'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

import ApiService from "@/common/api.service";
import { installPagesDemo } from "@/common/pagesDemo";

// import axios from "axios";
import VueAxios from "vue-axios";

// Styles
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'
// Plain imports, not <style src>. vite-plugin-vue caches one descriptor per
// shared stylesheet and can scope it to the last SFC that referenced it.
// That drops market and books layout in the production build used by eval.
import '@/assets/shop.css'
import '@/assets/books.css'
import '@/assets/grocery.css'
import '@/assets/rail.css'
import '@/assets/bench-profile.css'

loadFonts()

const vuetify = createVuetify({
  components,
  directives,
})

ApiService.init();
installPagesDemo();

// <a target="_blank"> opens a tab. uienv follows it and observe() dies on the
// provisional frame ("uienv gave no JSON"). Links stay in the DOM; the click
// must not create a browsing context or start a download.
document.addEventListener(
  "click",
  (event) => {
    const el = event.target;
    if (!(el instanceof Element)) return;
    const link = el.closest('a[target="_blank"]');
    if (!link) return;
    event.preventDefault();
  },
  true,
);

createApp(App)
  .use(router)
  .use(vuetify)
  .use(store)
  .use(VueAxios)
  // .use(axios)
  .mount('#app')