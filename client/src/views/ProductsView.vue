<script setup>
import {computed, ref, onBeforeMount, watch} from 'vue';
import axios from "axios"
import Cookies from 'js-cookie';
import _ from 'lodash';
import useProfileStore from '../stores/profileStore';
import { storeToRefs } from 'pinia';
import { toast } from 'vue3-toastify';
import 'vue3-toastify/dist/index.css';

const profileStore = useProfileStore();
const {
  isSuperUser,
  isAuthenticated
} = storeToRefs(profileStore);

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
})

const products = ref([]);

const productToAdd = ref({});
const productToEdit = ref({});

const productPictureRef = ref({});
const productAddImageUrl = ref({});
const editProductPictureRef = ref({});
const productEditImageUrl = ref({});

const albumToView = ref([]);

const category = ref([]);

const page = ref(1);
const pageItemsCount = ref(10);
const totalCount = ref(0);

const stats = ref(null);

const orderItems = ref([]);

const filters = ref({
  name: '',
  category: null
});

async function fetchCategory() {
  const r = await axios.get("/api/category/");
  category.value = r.data;
}

async function fetchProducts() {
    const r = await axios.get("/api/coffehouse/", {
        params: { 
          page: page.value,
          name: filters.value.name || undefined,
          category: filters.value.category ?? undefined
        }
    });
    products.value = r.data.results;
    totalCount.value = r.data.count;
}

async function fetchStats() {
    const r = await axios.get('/api/coffehouse/stats/');
    stats.value = r.data;
}

async function fetchOrderItems() {
  const r = await axios.get('/api/order/last-order/');
  orderItems.value = r.data;
}

const pagesCount = computed(() => {
    return Math.ceil(totalCount.value / pageItemsCount.value);
});

watch(page, () => {
    fetchProducts(); 
});

onBeforeMount(async () => {
    await fetchStats();
    await fetchProducts();
    await fetchCategory();
    await fetchOrderItems();
})

function openCarousel(item) {
  const images = [];
  if (item.image) {
    images.push({ id: 'main', image: item.image });
  }
  if (item.pictures && item.pictures.length > 0) {
    images.push(...item.pictures);
  }
  albumToView.value = images;
}

async function onProductAdd() {
  const formData = new FormData();
  const files = productPictureRef.value?.files || [];

  formData.set('name', productToAdd.value.name);
  formData.set('group', productToAdd.value.group);
  formData.set('price', productToAdd.value.price);
  if (files.length > 0) {
    formData.append('image', files[0]);
  }

  const response = await axios.post("/api/coffehouse/", formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  const newProductId = response.data.id;

  if (files.length > 1) {
    const pictureIds = [];
    for (let i = 1; i < files.length; i++) {
      const picData = new FormData();
      picData.append('image', files[i]);
      const picRes = await axios.post('/api/picture/', picData);
      pictureIds.push(picRes.data.id);
    }

    await axios.patch(`/api/coffehouse/${newProductId}/`, { pictures: pictureIds });
  }

  productToAdd.value.name = '';
  if (productPictureRef.value) productPictureRef.value.value = '';
  productAddImageUrl.value = '';
  await fetchProducts();
}

async function onRemoveClick(product) {
  await axios.delete(`/api/coffehouse/${product.id}/`);
  await fetchProducts();
}

function onProductEditClick(product) {
  productToEdit.value = { ...product,
    group: product.group?.id ?? null,
  };
  productEditImageUrl.value = product.image;
}

async function onUpdateProduct() {
  const formData = new FormData();
  const files = editProductPictureRef.value?.files || []; 

  formData.set('name', productToEdit.value.name);
  formData.set('price', productToEdit.value.price);
  formData.set('group', productToEdit.value.group);
  if (files.length > 0) {
    formData.append('image', files[0]);
  }

  await axios.patch(`/api/coffehouse/${productToEdit.value.id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });

  if (files.length > 0) {
    const pictureIds = [];
    for (let i = 1; i < files.length; i++) {
      const picData = new FormData();
      picData.append('image', files[i]);
      const picRes = await axios.post('/api/picture/', picData);
      pictureIds.push(picRes.data.id); 
    }

    await axios.patch(`/api/coffehouse/${productToEdit.value.id}/`, { pictures: pictureIds });
  }

  if (editProductPictureRef.value) editProductPictureRef.value.value = '';
  await fetchProducts();
}

function productsAddPictureChange() {
  const files = productPictureRef.value?.files;
  if (files && files.length > 0) {
    productAddImageUrl.value = URL.createObjectURL(files[0]);
  }
}

function productsEditPictureChange() {
  const files = editProductPictureRef.value?.files;
  if (files && files.length > 0) {
    productEditImageUrl.value = URL.createObjectURL(files[0]);
  }
}

async function addToCart(product) {
  await axios.post(`/api/coffehouse/${product.id}/add-to-order/`);
  await fetchOrderItems();
  toast.success(`Товар "${product.name}" добавлен в корзину!`, {
    position: 'bottom-right',
    autoClose: 2000,
  });
}

async function removeFromCart(product) {
  await axios.post(`/api/coffehouse/${product.id}/remove-from-order/`);
  await fetchOrderItems();
  toast.info(`Товар "${product.name}" удален из корзины.`, {
    position: 'bottom-right',
    autoClose: 2000,
  });
}

function getQuantityInCart(id) {
  for (const item of orderItems.value) {
      if (item.product == id) {
        return item.quantity;
      }
    }
  return 0;
} 

function applyFilters() {
  page.value = 1;
  fetchProducts();
}

</script>

<template>

<div class="modal fade" id="carouselModal" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content overflow-hidden">
      <div class="modal-body p-0">
        
        <div id="simpleCarousel" class="carousel slide" :key="albumToView[0]?.image">
          
          <div class="carousel-inner">
            <div class="carousel-item" v-for="(pic, index) in albumToView" :key="index" :class="{ active: index === 0 }">
              <img :src="pic.image" class="d-block w-100" alt="">
            </div>
          </div>
          
          <div v-if="albumToView.length > 1">
            <button class="carousel-control-prev" type="button" data-bs-target="#simpleCarousel" data-bs-slide="prev">
              <span class="carousel-control-prev-icon" aria-hidden="true"></span>
            </button>
            <button class="carousel-control-next" type="button" data-bs-target="#simpleCarousel" data-bs-slide="next">
              <span class="carousel-control-next-icon" aria-hidden="true"></span>
            </button>
          </div>
          
        </div>

      </div>
    </div>
  </div>
</div>

<div class="modal fade" id="editProductModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">

        <div class="modal-header">
          <h1 class="modal-title fs-5" id="exampleModalLabel">
            редактировать
          </h1>
          <button
            type="button"
            class="btn-close"
            data-bs-dismiss="modal"
            aria-label="Close"
          ></button>
        </div>

        <div class="modal-body">
          <div class="row g-2">
            <div class="col-12">
              <div class="form-floating">
                <input
                  type="text"
                  class="form-control"
                  v-model="productToEdit.name"
                />
                <label for="floatingInput">Название</label>
              </div>
            </div>

            <div class="col-12 mt-2">
              <div class="form-floating">
                <input type="number" class="form-control" v-model="productToEdit.price" required />
                <label>Цена (₽)</label>
              </div>
            </div>

            <div class="col-12">
              <div class="form-floating">
                <select class="form-select" v-model="productToEdit.group">
                  <option :value="g.id" v-for="g in category">
                    {{ g.name }}
                  </option>
                </select>
                <label for="floatingInput">Категория</label>
              </div>
            </div>

            <div class="col-12 mt-2">
              <div class="d-flex align-items-center gap-2">
                  <input class="form-control" type="file" multiple ref="editProductPictureRef" @change="productsEditPictureChange">
                  <img :src="productEditImageUrl" style="max-height: 60px;" alt="">
              </div>
              <small class="text-muted" style="font-size: 12px;">Первое фото станет главным, остальные добавятся в альбом</small>
            </div>

          </div>
        </div>
        <div class="modal-footer">
          <button
            type="button"
            class="btn btn-secondary"
            data-bs-dismiss="modal"
          >
            Close
          </button>
          <button
            data-bs-dismiss="modal"
            type="button"
            class="btn btn-primary"
            @click="onUpdateProduct"
          >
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
    <div class="d-flex gap-4">
      <span><b>Всего позиций:</b> {{ stats.count }}</span>
      <span><b>Среднеяя цена товара:</b> {{ stats.avg }}</span>
      <span><b>Самый дорогой:</b> {{ stats.max }}</span>
      <span><b>Самый дешевый:</b> {{ stats.min }}</span>
    </div>
  </div>
</div>

<div class="p-2">
  <form @submit.prevent.stop="onProductAdd" v-if="isSuperUser">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <!-- ТУТ ПОДКЛЮЧИЛ productToAdd.name -->
          <input
            type="text"
            class="form-control"
            v-model="productToAdd.name"
            required
          />
          <label for="floatingInput">Название</label>
        </div>
      </div>

      <div class="col-auto">
        <div class="form-floating">
          <input type="number" class="form-control" v-model="productToAdd.price" required />
          <label>Цена (₽)</label>
        </div>
      </div>

      <div class="col-auto d-flex align-items-center gap-2">
          <input class="form-control" type="file" multiple ref="productPictureRef" @change="productsAddPictureChange">
          <img :src="productAddImageUrl" style="max-height: 60px;" alt="">
      </div>

      <div class="col-auto">
          <!-- А ТУТ ПОДКЛЮЧИЛ К select -->
        <div class="form-floating">
          <select class="form-select" v-model="productToAdd.group" required>
            <option :value="g.id" v-for="g in category">{{ g.name }}</option>
          </select>
          <label for="floatingInput">Категория</label>
        </div>
      </div>

      <div class="col-auto">
        <button class="btn btn-primary" >
          Добавить
        </button>
      </div>
    </div>
  </form>

  <div class="d-flex gap-4 mt-3 mb-4">
    
    <input 
      type="text" 
      class="form-control" 
      placeholder="Поиск по названию..." 
      v-model="filters.name" 
      @input="applyFilters"
    >
    
    <select 
      class="form-select" 
      style="max-width: 300px;" 
      v-model="filters.category" 
      @change="applyFilters"
    >
      <option :value="null">Все категории</option>
      <option :value="g.id" v-for="g in category" :key="g.id">
        {{ g.name }}
      </option>
    </select>
    
  </div>

  <div class="products-grid mt-4">

    <div v-for="item in products" :key="item.id" class="product-card shadow-sm border p-3 d-flex flex-column rounded-4">
    
      <div class="d-flex justify-content-start mb-2" style="min-height: 28px;" v-if="!isSuperUser">
        <span v-if="getQuantityInCart(item.id) > 0" class="badge rounded-pill bg-success shadow-sm px-3 py-2">
          В корзине
          <span v-if="getQuantityInCart(item.id) > 1">({{ getQuantityInCart(item.id) }})
          </span>
        </span>
      </div>
      
      <div class="text-center mb-3" style="min-height: 160px; display: flex; align-items: center; justify-content: center;">
        <img 
          v-if="item.image"
          :src="item.image" 
          style="max-height: 150px; max-width: 100%; cursor: pointer; object-fit: contain;" 
          alt="" 
          data-bs-toggle="modal" 
          data-bs-target="#carouselModal" 
          @click="openCarousel(item)"
        >
      </div>

      <div class="mb-auto text-center">
        <h6 class="fw-bold mb-1" style="font-size: 1.1rem;">{{ item.name }}</h6>
        <small class="text-muted">{{ item.group.name }}</small>
      </div>

      <div class="d-flex justify-content-between align-items-center mt-3 pt-3 border-top">
        <b class="text-success fs-5">{{ Number(item.price).toFixed(2) }} ₽</b>
        
        <div class="d-flex gap-1" v-if="isAuthenticated">
          <button class="btn btn-outline-success" @click="addToCart(item)" title="Добавить в корзину">
            <i class="bi bi-cart-plus"></i> +
          </button>
          <button class="btn btn-outline-danger" @click="removeFromCart(item)" title="Удалить из корзины">
            <i class="bi bi-cart-dash"></i> -
          </button>
        </div>
      </div>
      
      <div v-if="isSuperUser" class="d-flex gap-2 mt-3">
        <button class="btn btn-success btn-sm w-100" @click="onProductEditClick(item)" data-bs-toggle="modal" data-bs-target="#editProductModal">
          <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger btn-sm w-100" @click="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
    
    </div>
  </div> 

  <!-- <div>
    <div v-for="item in products" class="product-item">
      <b>{{ item.name }}</b> 
      <b>{{ item.price }} ₽</b>
      <b>{{ item.group.name }}</b>

      <div style="min-height: 60px; display: flex; align-items: center;">
        <img 
          v-if="item.image"
          :src="item.image" 
          style="max-height: 60px; cursor: pointer;" 
          alt="" 
          data-bs-toggle="modal" 
          data-bs-target="#carouselModal" 
          @click="openCarousel(item)"
        >
      </div>

      <div class="d-flex gap-1">
        <button class="btn btn-outline-success btn-sm" @click="addToCart(item)" title="Добавить в корзину">
          <i class="bi bi-cart-plus"></i> +
        </button>
        <button class="btn btn-outline-danger btn-sm" @click="removeFromCart(item)" title="Удалить из корзины">
          <i class="bi bi-cart-dash"></i> -
        </button>
      </div>
      
      <button
        v-if="isSuperUser"
        class="btn btn-success"
        @click="onProductEditClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#editProductModal">
        <i class="bi bi-pen-fill"></i>
      </button>

      <button v-if="isSuperUser" class="btn btn-danger" @click="onRemoveClick(item)">
        <i class="bi bi-x"></i>
      </button>
    
    </div>
  </div> -->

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
.product-item {
  padding: 0.5rem;
  margin: 0.5rem 0;
  border: 1px solid silver;
  border-radius: 8px;
  display: grid;
  grid-template-columns: 3fr 1fr 2fr 120px 105px 42px 42px;
  align-content: center;
  align-items: center; 
  gap: 16px;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); 
  gap: 24px;
}

.product-card {
  transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
}

.product-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 .5rem 1rem rgba(0,0,0,.15)!important;
}
</style>
