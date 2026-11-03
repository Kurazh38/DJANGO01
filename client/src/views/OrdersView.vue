<script setup>
import {computed, ref, onBeforeMount } from 'vue';
import axios from "axios"
import Cookies from 'js-cookie';
import _ from 'lodash';
import useProfileStore from '../stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
  isSuperUser,
} = storeToRefs(profileStore);

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
})

const orders = ref([]);
const orderToAdd = ref({});
const orderToEdit = ref({});

const statusLabels = {
    0: "Создан",
    1: "Оплачен",
    2: "Выполнен",
};

async function fetchOrders() {
  const r = await axios.get("/api/order/");
  orders.value = r.data;
}

onBeforeMount(async () => {
    await fetchOrders();
})

async function onOrderAdd() {
  await axios.post("/api/order/", {
    ...orderToAdd.value,
  });
  await fetchOrders();
}

async function onRemoveClick(order) {
  await axios.delete(`/api/order/${order.id}/`);
  await fetchOrders();
}

async function onOrderEditClick(order) {
  orderToEdit.value = { ...order };
}

async function onUpdateOrder() {
  await axios.patch(`/api/order/${orderToEdit.value.id}/`, {
      name: orderToEdit.value.name,
      phone: orderToEdit.value.phone,
      status: orderToEdit.value.status,
    });
    await fetchOrders();
}

</script>

<template>

  <div class="modal fade" id="editOrderModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать заказ</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="row g-2">
            <div class="col-12">
              <div class="form-floating">
                <input type="text" class="form-control" v-model="orderToEdit.name" required />
                <label>Имя клиента</label>
              </div>
            </div>
            <div class="col-12">
              <div class="form-floating">
                <input type="text" class="form-control" v-model="orderToEdit.phone" required />
                <label>Телефон</label>
              </div>
            </div>
            <div class="col-12">
              <div class="form-floating">
                <select class="form-select" v-model="orderToEdit.status">
                  <option :value="0">Создан</option>
                  <option :value="1">Оплачен</option>
                  <option :value="2">Выполнен</option>
                </select>
                <label>Статус</label>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
          <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="onUpdateOrder">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>

  <div class="p-2">
    <form @submit.prevent="onOrderAdd" v-if="isSuperUser">
      <div class="row g-2">
        <div class="col">
          <div class="form-floating">
            <input type="text" class="form-control" v-model="orderToAdd.name" placeholder="Имя" required />
            <label>Имя клиента</label>
          </div>
        </div>
        <div class="col">
          <div class="form-floating">
            <input type="text" class="form-control" v-model="orderToAdd.phone" placeholder="Телефон" required />
            <label>Телефон</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <select class="form-select" v-model="orderToAdd.status">
              <option :value="0">Создан</option>
              <option :value="1">Оплачен</option>
              <option :value="2">Выполнен</option>
            </select>
            <label>Статус</label>
          </div>
        </div>
        <div class="col-auto align-self-center">
          <button class="btn btn-primary">Добавить</button>
        </div>
      </div>
    </form>

    <div>
      <div v-for="item in orders" class="order-item">
        <b>{{ item.id }}</b>
        <b>{{ item.name }}</b>
        <b>{{ item.phone }}</b>
        <span class="badge bg-secondary">{{ statusLabels[item.status]}}</span>

        <button
          v-if="isSuperUser"
          class="btn btn-success"
          @click="onOrderEditClick(item)"
          data-bs-toggle="modal"
          data-bs-target="#editOrderModal"
        >
          <i class="bi bi-pen-fill"></i>
        </button>

        <button v-if="isSuperUser" class="btn btn-danger" @click="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.order-item {
  padding: 0.5rem;
  margin: 0.5rem 0;
  border: 1px solid silver;
  border-radius: 8px;
  display: grid;
  grid-template-columns: 1fr 11fr 13fr auto auto auto;
  align-content: center;
  align-items: center; 
  gap: 16px;
}
</style>
