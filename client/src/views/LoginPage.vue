<script setup>
import useProfileStore from '../stores/profileStore';
import { storeToRefs } from 'pinia';
import { ref } from 'vue';
import axios from 'axios';

const profileStore = useProfileStore();
const {
  isAuthenticated, 
  userName
} = storeToRefs(profileStore);

const username = ref('');
const password = ref('');

async function onLoginClick(){
    profileStore.login(username.value, password.value);
}

</script>

<template>
    <div class="d-flex justify-content-center p-4">
        <form style="width: 500px" @submit.prevent.stop="onLoginClick">
            <div class="mb-3">
                <label class="form-label">Логин</label>
                <input v-model="username" required type="text" class="form-control">
            </div>
            <div class="mb-3">
                <label class="form-label">Пароль</label>
                <input v-model="password" required type="password" class="form-control">
            </div>
            <button @click="onLoginClick" class="btn btn-outline-success">Войти</button>
        </form>
    </div>
</template>

<style>

</style>