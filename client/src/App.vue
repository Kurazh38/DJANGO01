<script setup>
import useProfileStore from './stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
  isAuthenticated, 
  userName,
  isSuperUser,
} = storeToRefs(profileStore);


async function onLogoutButtonClick(){
  profileStore.logout();
}


</script>

<template>
  <div class="container">
      <nav class="navbar navbar-expand-lg bg-body-tertiary">
        <div class="container-fluid">
          <a class="navbar-brand" href="#">MiHart Coffee</a>

          <button
            class="navbar-toggler"
            type="button"
            data-bs-toggle="collapse"
            data-bs-target="#navbarNav"
            aria-controls="navbarNav"
            aria-expanded="false"
            aria-label="Toggle navigation"
          >
            <span class="navbar-toggler-icon"></span>
          </button>

          <div class="collapse navbar-collapse justify-content-between" id="navbarNav">
            <ul class="navbar-nav">
              <li class="nav-item">
                <router-link class="nav-link" to="/"> Продукты </router-link>
              </li>
              <li class="nav-item" v-if="isSuperUser">
                <router-link class="nav-link" to="/category"> Категории </router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/orders" v-if="isAuthenticated"> Заказы </router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/orderItems" v-if="isSuperUser"> Детали Заказа </router-link>
              </li>
              <li class="nav-item">
                  <router-link class="nav-link" to="/clients" v-if="isSuperUser">Клиенты</router-link>
              </li>
              <li class="nav-item" v-if="!isAuthenticated">
                <router-link class="nav-link" to="/login"> Войти </router-link>
              </li>
            </ul>

            Авторизован: {{ userName || 'не авторизован' }} 

            <div v-if="!isSuperUser">
              <router-link class="btn btn-outline-success btn-sm bi bi-cart" to="orderItems"> Корзина</router-link> 
            </div>

            <form role="search">
              <button v-if="isAuthenticated" class="btn btn-outline-success" @click="onLogoutButtonClick">
                Выйти
              </button>
            </form>

            <ul class="navbar-nav" v-if="isSuperUser">
              <li class="nav-item dropdown">
                <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">
                  Пользователь
                </a>
                <ul class="dropdown-menu dropdown-menu-end">
                  <li><a class="dropdown-item" href="/admin">Админка</a></li>
                </ul>
              </li>
            </ul>
            
          </div>
        </div>
      </nav>
  </div>

  <div class="container">
    <router-view/>
  </div>
</template>

<style>

</style>