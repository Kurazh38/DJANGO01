import {createRouter, createWebHistory} from 'vue-router';
import ProductsView from '../views/ProductsView.vue';
import CategoryView from '../views/CategoryView.vue';

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: "/",
            name: "ProductsView",
            component: ProductsView
        },
        {
            path: "/category",
            name: "CategoryView",
            component: CategoryView
        },
    ]
})

export default router