import {createRouter, createWebHistory} from 'vue-router';
import ProductsView from '../views/ProductsView.vue';
import CategoryView from '../views/CategoryView.vue';
import OrdersView from "../views/OrdersView.vue";
import OrderItemsView from '../views/OrderItemsView.vue';
import LoginView from '../views/LoginPage.vue';
import ClientsView from '../views/ClientsView.vue';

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
        {
            path: "/orders",
            name: "OrdersView",
            component: OrdersView
        },
        {
            path: "/orderItems",
            name: "OrderItemsView",
            component: OrderItemsView
        },
        {
            path: "/login",
            name: "LoginPage",
            component: LoginView
        },
        {
            path: "/clients",
            name: "ClientsPage",
            component: ClientsView
        }
    ]
})

export default router