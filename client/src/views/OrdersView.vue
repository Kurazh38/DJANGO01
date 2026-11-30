<script setup>
import {computed, ref, onBeforeMount, watch } from 'vue';
import axios from "axios"
import Cookies from 'js-cookie';
import _ from 'lodash';
import useProfileStore from '../stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
  isSuperUser,
  otpGood
} = storeToRefs(profileStore);

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
})

const orders = ref([]);
const orderToAdd = ref({});
const orderToEdit = ref({});

const selectedOrder = ref({});
const selectedOrderItems = ref([]);

const page = ref(1);
const pageItemsCount = ref(10);
const totalCount = ref(0);

const stats = ref(null);

const statusLabels = {
    0: "Создан",
    1: "Оформлен",
    2: "Выполнен",
};

const filters = ref({
  id: '',
  name: '',
  phone: '',
  status: null
});

async function fetchOrders() {
  const r = await axios.get("/api/order/", {
    params: {
      page: page.value,
      id: filters.value.id || undefined,
      name: filters.value.name || undefined,
      phone: filters.value.phone || undefined,
      status: filters.value.status ?? undefined
    }
  });
  orders.value = r.data.results;
  totalCount.value = r.data.count;
}

async function fetchStats() {
    const r = await axios.get('/api/order/stats/');
    stats.value = r.data;
}

const pagesCount = computed(() => {
    return Math.ceil(totalCount.value / pageItemsCount.value);
});

watch(page, () => {
    fetchOrders(); 
});

onBeforeMount(async () => {
    await fetchStats();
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

async function showOrderItems(order) {
  selectedOrder.value = order;
  selectedOrderItems.value = [];
  
  const r = await axios.get('/api/orderitem/', {
    params: { 
      order: order.id 
    }
  });

  selectedOrderItems.value = r.data.results;
}

function applyFilters() {
  page.value = 1;
  fetchOrders();
}

async function exportToExcel() {
  const r = await axios.get('/api/order/export-excel/', {
    params: {
      id: filters.value.id || undefined,
      name: filters.value.name || undefined,
      phone: filters.value.phone || undefined,
      status: filters.value.status ?? undefined
    },
    responseType: 'blob'
  });

  const url = window.URL.createObjectURL(new Blob([r.data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', 'orders_report.xlsx');

  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}

</script>

<template>

  <div class="modal fade" id="orderItemsModal" tabindex="-1">
    <div class="modal-dialog modal-dialog-scrollable">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Товары в заказе №{{ selectedOrder.id }}</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>

        <div class="modal-body">
          <ul class="list-group" v-if="selectedOrderItems.length > 0">
            <li 
              class="list-group-item d-flex justify-content-between align-items-center" 
              v-for="item in selectedOrderItems" 
              :key="item.id"
            >
              {{ item.product_name }}
              <span class="badge bg-primary rounded-pill">{{ item.quantity }} шт.</span>
            </li>
          </ul>
          <div v-else class="text-center text-muted my-4">
            Корзина пуста...
          </div>
        </div>
      </div>
    </div>
  </div>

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
                  <option :value="1">Оформлен</option>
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

  <div v-if="stats && isSuperUser" class="card mb-3 shadow-sm mt-3">
  <div class="card-body d-flex justify-content-between align-items-center bg-light">
    <div>
      <h6 class="text-muted mb-0">Статистика таблицы</h6>
    </div>

    <div class="d-flex gap-4 align-items-center">
      <span><b>Всего заказов:</b> {{ stats.count }}</span>
      <span><b>В корзинах:</b> {{ stats.in_cart }}</span>
      <span><b>Готовится:</b> {{ stats.processing }}</span>
      <span><b>Выполнено:</b> {{ stats.done }}</span>
      <button v-if="isSuperUser && otpGood" class="btn btn-success" @click="exportToExcel">
        <i class="bi bi-file-earmark-excel"></i> Выгрузить в Excel
      </button>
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
              <option :value="1">Оформлен</option>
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

    <div class="order-item-header">
      <b>№ заказа:</b>
      <b>Имя клиента</b>
      <b>Телефон</b>
      <b>Статус</b>
    </div>

    <div class="order-item-filters" v-if="isSuperUser">
      <input type="number" class="form-control" placeholder="Поиск №..." v-model="filters.id" @input="applyFilters">
      <input type="text" class="form-control" placeholder="Поиск имени..." v-model="filters.name" @input="applyFilters">
      <input type="text" class="form-control" placeholder="Поиск телефона..." v-model="filters.phone" @input="applyFilters">
      <select class="form-select" v-model="filters.status" @change="applyFilters">
        <option :value=null>Все</option>
        <option :value="0">Создан</option>
        <option :value="1">Оформлен</option>
        <option :value="2">Выполнен</option>
      </select>

      <div></div>
      <div></div>
    </div>

    <div>
      <div 
        v-for="item in orders" 
        class="order-item clickable-row"
        @click="showOrderItems(item)"
        data-bs-toggle="modal"
        data-bs-target="#orderItemsModal"
      >
        <b>Заказ: {{ item.id }}</b>
        <b>{{ item.name }}</b>
        <b>{{ item.phone }}</b>
        <span class="badge bg-secondary">{{ statusLabels[item.status]}}</span>

        <button
          v-if="isSuperUser && otpGood"
          class="btn btn-success"
          @click.stop="onOrderEditClick(item)"
          data-bs-toggle="modal"
          data-bs-target="#editOrderModal"
        >
          <i class="bi bi-pen-fill"></i>
        </button>

        <button v-if="isSuperUser && otpGood" class="btn btn-danger" @click.stop="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
    </div>

  <nav aria-label="Page navigation example" class="mt-4">
    <ul class="pagination justify-content-center">
      <li class="page-item" @click="page > 1 ? page -= 1 : null" :class="{ disabled: page <= 1 }">
        <a class="page-link" href="#">Previous</a>
      </li>
      <li @click="page -= 1" class="page-item" v-if="page - 1 > 0"><a class="page-link">{{ page - 1 }}</a></li>
      <li class="page-item active" v-if="page > 0"><span class="page-link">{{ page }}</span></li>
      <li @click="page += 1" class="page-item" v-if="page + 1 <= pagesCount"><a class="page-link">{{ page + 1 }}</a></li>
      <li @click="page += 2" class="page-item" v-if="page + 2 <= pagesCount"><a class="page-link">{{ page + 2 }}</a></li>
      <li @click="page += 3" class="page-item" v-if="page + 3 <= pagesCount"><a class="page-link">{{ page + 3 }}</a></li>
      <li class="page-item" @click="page < pagesCount ? page += 1 : null" :class="{ disabled: page >= pagesCount }">
        <a class="page-link" href="#">Next</a>
      </li>
    </ul>
  </nav>

  </div>
</template>

<style scoped>
.order-item {
  padding: 0.5rem;
  margin: 0.5rem 0;
  border: 1px solid silver;
  border-radius: 8px;
  display: grid;
  grid-template-columns: 1.5fr 3fr 2fr 0.5fr 42px 42px;
  align-content: center;
  align-items: center; 
  gap: 16px;
}

.order-item-header {
  padding: 0.5rem;
  margin: 1rem 0;
  border: 1px solid silver;
  border-radius: 8px;
  display: grid;
  grid-template-columns: 1.5fr 3fr 2fr 0.5fr 42px 42px;
  align-content: center;
  align-items: center; 
  gap: 16px;
  background-color: #f8f9fa;
}

.clickable-row:hover {
  background-color: #f1f4f9;
}

.order-item-filters {
  padding: 1 0.5rem;
  margin-bottom: 1rem;
  display: grid;
  grid-template-columns: 1.5fr 3fr 2fr 1fr 42px 42px; 
  align-items: center; 
  gap: 16px;
}
</style>
