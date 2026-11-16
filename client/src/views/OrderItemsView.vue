<script setup>
import { ref, onBeforeMount, watch, computed } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';
import useProfileStore from '../stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
  isSuperUser,
} = storeToRefs(profileStore);

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
});

const orderItems = ref([]);
const orders = ref([]);
const products = ref([]);

const itemToAdd = ref({ order: null, product: null, quantity: 1 });
const itemToEdit = ref({});

const page = ref(1);
const pageItemsCount = ref(10);
const totalCount = ref(0);

const stats = ref(null);

const filters = ref({
  order: '',
  product_name: ''
});

async function fetchOrderItems() {
  const r = await axios.get('/api/orderitem/', {
    params: {
      page: page.value,
      order: filters.value.order || undefined, 
      product_name: filters.value.product_name || undefined
    }
  });
  orderItems.value = r.data.results;
  totalCount.value = r.data.count;
}

async function fetchOrders() {
  const r = await axios.get('/api/order/');
  orders.value = r.data.results;
}

async function fetchProducts() {
  const r = await axios.get('/api/coffehouse/');
  products.value = r.data.results;
}

async function fetchStats() {
    const r = await axios.get('/api/orderitem/stats/');
    stats.value = r.data;
}

const pagesCount = computed(() => {
    return Math.ceil(totalCount.value / pageItemsCount.value);
});

const totalPrice = computed(() => {
    return orderItems.value.reduce((sum, item) => {
      return sum + (item.product_price * item.quantity);
    }, 0);
});

watch(page, () => {
    fetchOrderItems(); 
});

onBeforeMount(async () => {
  await fetchStats();
  await fetchOrderItems();
  await fetchOrders();
  await fetchProducts();
});

async function onItemAdd() {
  await axios.post('/api/orderitem/', itemToAdd.value);
  itemToAdd.value = { order: null, product: null, quantity: 1 };
  await fetchOrderItems();
}

async function onRemoveClick(item) {
  await axios.delete(`/api/orderitem/${item.id}/`);
  await fetchOrderItems();
}

function onItemEditClick(item) {
  itemToEdit.value = {
    ...item,
    order: item.order?.id ?? item.order,
    product: item.product?.id ?? item.product,
  };
}

async function onUpdateItem() {
  await axios.put(`/api/orderitem/${itemToEdit.value.id}/`, {
    order: itemToEdit.value.order,
    product: itemToEdit.value.product,
    quantity: itemToEdit.value.quantity,
  });
  await fetchOrderItems();
}

async function onCheckout() {
  await axios.post('/api/order/checkout/');
  await fetchOrderItems(); 
}

function applyFilters() {
  page.value = 1;
  fetchOrderItems();
}

</script>

<template>

  <div class="modal fade" id="editOrderItemModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать позицию чека</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="row g-2">
            <div class="col-12">
              <div class="form-floating">
                <select class="form-select" v-model="itemToEdit.order" required>
                  <option :value="o.id" v-for="o in orders">
                    Заказ №{{ o.id }} ({{ o.name }})
                  </option>
                </select>
                <label>Заказ</label>
              </div>
            </div>
            <div class="col-12">
              <div class="form-floating">
                <select class="form-select" v-model="itemToEdit.product" required>
                  <option :value="p.id" v-for="p in products">
                    {{ p.name }}
                  </option>
                </select>
                <label>Продукт</label>
              </div>
            </div>
            <div class="col-12">
              <div class="form-floating">
                <input type="number" min="1" class="form-control" v-model="itemToEdit.quantity" required />
                <label>Количество</label>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
          <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="onUpdateItem">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>

  <div v-if="stats && isSuperUser" class="card mb-3 mt-3">
    <div class="card-body d-flex justify-content-between align-items-center bg-light">
      <div>
        <h6 class="text-muted mb-0">Статистика таблицы</h6>
      </div>
      <div class="d-flex gap-4">
        <span><b>Всего записей:</b> {{ stats.count }}</span>
        <span><b>Среднее кол-во товаров в чеке:</b> {{ stats.avg }}</span>
        <span><b>Максимум:</b> {{ stats.max }}</span>
        <span><b>Минимум:</b> {{ stats.min }}</span>
      </div>
    </div>
  </div>

  <div class="p-2">

    <form @submit.prevent="onItemAdd" v-if="isSuperUser">
      <div class="row g-2">
        <div class="col">
          <div class="form-floating">
            <select class="form-select" v-model="itemToAdd.order" required>
              <option :value="o.id" v-for="o in orders">
                Заказ №{{ o.id }} ({{ o.name }})
              </option>
            </select>
            <label>Заказ</label>
          </div>
        </div>
        <div class="col">
          <div class="form-floating">
            <select class="form-select" v-model="itemToAdd.product" required>
              <option :value="p.id" v-for="p in products">
                {{ p.name }}
              </option>
            </select>
            <label>Продукт</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <input type="number" min="1" class="form-control" v-model="itemToAdd.quantity" required />
            <label>Кол-во</label>
          </div>
        </div>
        <div class="col-auto align-self-center">
          <button class="btn btn-primary">Добавить</button>
        </div>
      </div>
    </form>

    <div class="order-detail-header">
      <b>№ заказа:</b>
      <b>Название товара</b>
      <b>Цена за шт.</b>
      <b>Колличество</b>
      <b>Итоговая цена</b>
    </div>

    <div class="order-detail-filters" v-if="isSuperUser">

      <input type="number" class="form-control" placeholder="№..." v-model="filters.order" @input="applyFilters">

      <input type="text" class="form-control" placeholder="Поиск товара..." v-model="filters.product_name" @input="applyFilters">
      
      <div></div>
      <div></div>
      <div></div>
      <div></div>
      <div></div>
    </div>

    <div class="mt-3">
      <div v-for="item in orderItems" class="order-detail-item">
        <b>Заказ №{{ item.order?.id ?? item.order }}</b>
        <b>{{ item.product_name}}</b>
        <span class="text-muted">{{ item.product_price }} ₽/шт.</span>
        <b>{{ item.quantity }} шт.</b>
        <b class="text-success">{{ item.product_price * item.quantity }} ₽</b>

        <button
          v-if="isSuperUser"
          class="btn btn-success"
          @click="onItemEditClick(item)"
          data-bs-toggle="modal"
          data-bs-target="#editOrderItemModal"
        >
          <i class="bi bi-pen-fill"></i>
        </button>

        <button v-if="isSuperUser" class="btn btn-danger" @click="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
    </div>

    <div class="d-flex justify-content-between align-items-center mt-3 mb-4 p-3 bg-white shadow-sm rounded border" v-if="!isSuperUser">
      <h5 class="mb-0">Итого: <b class="text-success">{{ totalPrice .toFixed(2) }} ₽</b></h5>
      
      <button class="btn btn-success" @click="onCheckout">
        Оформить заказ
      </button>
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
.order-detail-item {
  padding: 0.5rem;
  margin: 0.5rem 0;
  border: 1px solid silver;
  border-radius: 8px;
  display: grid;
  grid-template-columns: 1fr 3fr 1.5fr 1fr 1.5fr 42px 42px;
  align-items: center;
  gap: 16px;
}

.order-detail-header {
  padding: 0.5rem;
  margin: 1rem 0;
  border: 1px solid silver;
  border-radius: 8px;
  display: grid;
  grid-template-columns: 1fr 3fr 1.5fr 1fr 1.5fr 42px 42px;
  align-items: center;
  gap: 16px;
  background-color: #f8f9fa;
}

.order-detail-filters {
  padding: 1 0.5rem;
  margin-top: 1rem;
  margin-bottom: 1rem;
  display: grid;
  grid-template-columns: 1fr 3fr 1.5fr 1fr 1.5fr 42px 42px;
  align-items: center;
  gap: 16px;
}
</style>