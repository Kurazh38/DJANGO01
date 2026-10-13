import { createApp } from 'vue'
import 'bootstrap/dist/css/bootstrap.css'
import 'bootstrap-icons/font/bootstrap-icons.min.css'
import 'bootstrap/dist/js/bootstrap.bundle'

import App from './App.vue'
import router from './router'  

createApp(App)
    .use(router)
    .mount('#app')
