<script setup>
import { ref } from 'vue';
import useProfileStore from './stores/profileStore';
import QrcodeVue from 'qrcode.vue';
import { storeToRefs } from 'pinia';
import { toast } from 'vue3-toastify';
import 'vue3-toastify/dist/index.css';
import axios from 'axios';

const profileStore = useProfileStore();
const {
  isAuthenticated, 
  userName,
  isSuperUser,
  otpGood,
} = storeToRefs(profileStore);

const otpCode = ref('');
const otpError = ref('');
const closeOtpModalBtn = ref(null);
const totp_url = ref('');

async function onLogoutButtonClick(){
  profileStore.logout();
}

async function onOpenOtpModal() {
  otpCode.value = '';
  otpError.value = '';
  totp_url.value = '';
  await profileStore.fetchOtpStatus();
}

async function onOtpSubmit() {
  otpError.value = '';
  const success = await profileStore.otpLogin(otpCode.value);

  if (success) {
    otpCode.value = '';
    closeOtpModalBtn.value.click();
    toast.success('2FA успешно подтверждена!', {
      position: 'bottom-right',
      autoClose: 2000,
    });
  } else {
    otpError.value = 'Неверный код. Проверьте ввод и попробуйте снова.';
  }
}

async function onGenerateClick() {
  const r = await axios.get('/api/profile/otp-url/');
  totp_url.value = r.data.url;
}

</script>

<template>

  <div class="modal fade" id="otpModal" tabindex="-1">
    <div class="modal-dialog modal-dialog-centered modal-sm">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">
            Подтверждение 2FA
          </h5>
          <button
            type="button"
            class="btn-close"
            data-bs-dismiss="modal"
            aria-label="Close"
            ref="closeOtpModalBtn"
          ></button>
        </div>

        <form @submit.prevent="onOtpSubmit">
          <div class="modal-body">
            <p class="text-muted small mb-3">
              Введите 6-значный код для доступа к редактированию, удалению и расширенным возможностям администратора.
            </p>

            <div class="d-grid gap-2 mb-3">
              <button type="button" @click="onGenerateClick" class="btn btn-primary btn-sm">
                Показать QR-код
              </button>
              <div v-if="totp_url" class="text-center">
                <QrcodeVue :size="220" :value="totp_url" />
              </div>
            </div>

            <input
              type="text"
              inputmode="numeric"
              maxlength="6"
              class="form-control form-control-lg text-center fw-bold otp-input"
              placeholder="000000"
              v-model="otpCode"
              required
            />

            <div v-if="otpError" class="alert alert-danger py-2 px-3 mt-3 mb-0 small">
              {{ otpError }}
            </div>

            <div v-if="otpGood && !otpError" class="alert alert-success py-2 px-3 mt-3 mb-0 small">
              2FA уже активна.
            </div>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">
              Отмена
            </button>
            <button type="submit" class="btn btn-primary btn-sm">
              Подтвердить
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>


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
                  <router-link class="nav-link" to="/clients" v-if="isSuperUser && otpGood">Клиенты</router-link>
              </li>
              <li class="nav-item" v-if="!isAuthenticated">
                <router-link class="nav-link" to="/login"> Войти </router-link>
              </li>
            </ul>

            Авторизован: {{ userName || 'не авторизован' }} 

            <button
              v-if="isSuperUser"
              type="button"
              class="btn btn-sm"
              :class="otpGood ? 'btn-success' : 'btn-warning'"
              data-bs-toggle="modal"
              data-bs-target="#otpModal"
              @click="onOpenOtpModal"
            >
              <i :class="otpGood ? 'bi bi-shield-check' : 'bi bi-shield-lock'"></i>
              {{ otpGood ? '2FA активна' : 'Подтвердить 2FA' }}
            </button>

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