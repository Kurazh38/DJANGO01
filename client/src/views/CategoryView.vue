<script setup>
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';
import useProfileStore from '../stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
  isSuperUser,
  otpGood,
} = storeToRefs(profileStore);

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
});

const categories = ref([]);
const categoryToAdd = ref({});
const categoryToEdit = ref({});
const categoryPictureRef = ref({});
const categoryAddImageUrl = ref({});

const editCategoryPictureRef = ref({});
const categoryEditImageUrl = ref({});
const imageToView = ref({});

const stats = ref(null);

const filters = ref({
  name: ''
});

async function fetchCategories() {
  const r = await axios.get('/api/category/', {
    params: {
      name: filters.value.name || undefined
    }
  });
  categories.value = r.data;
}

async function fetchStats() {
    const r = await axios.get('/api/category/stats/');
    stats.value = r.data;
}

onBeforeMount(async () => {
  await fetchStats();
  await fetchCategories();
});

async function onCategoryAdd() {

  const formData = new FormData();

  formData.append('image', categoryPictureRef.value.files[0]);

  formData.set('name', categoryToAdd.value.name)

  await axios.post("/api/category/", formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  await fetchCategories();
}

async function onRemoveClick(category) {
  await axios.delete(`/api/category/${category.id}/`);
  await fetchCategories();
}

function onCategoryEditClick(category) {
  categoryToEdit.value = { ...category };
  categoryEditImageUrl.value = category.image;
}

async function onUpdateCategory() {
  const formData = new FormData();

  if (editCategoryPictureRef.value.files[0]) {
    formData.append('image', editCategoryPictureRef.value.files[0]);
  }

  formData.set('name', categoryToEdit.value.name);

  await axios.patch(`/api/category/${categoryToEdit.value.id}/`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  await fetchCategories();
}


async function categoriesAddPictureChange() {
  categoryAddImageUrl.value = URL.createObjectURL(categoryPictureRef.value.files[0])
}

async function categoriesEditPictureChange() {
  categoryEditImageUrl.value = URL.createObjectURL(editCategoryPictureRef.value.files[0])
}

async function applyFilters() {
  fetchCategories();
}

</script>

<template>

  <div class="modal fade" id="imageViewerModal">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Картинка</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body text-center">
          <img :src="imageToView" class="img-fluid" alt="">
        </div>
      </div>
    </div>
  </div>

  <div class="modal fade" id="editCategoryModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать</h1>
          <button 
            type="button"
            class="btn-close" 
            data-bs-dismiss="modal" 
            aria-label="Close"> 
          </button>
        </div>

        <div class="modal-body">
          <div class="row g-2">
            <div class="col-12">
              <div class="form-floating">
                <input type="text" class="form-control" v-model="categoryToEdit.name" required />
                <label>Название категории</label>
              </div>
            </div>

            <div class="col-12 mt-2">
              <div class="d-flex align-items-center gap-2">
                <input class="form-control" type="file" ref="editCategoryPictureRef" @change="categoriesEditPictureChange">
                <img :src="categoryEditImageUrl" style="max-height: 60px;" alt="">
              </div>
            </div>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="onUpdateCategory">
              Сохранить
            </button>
          </div>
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
        <span><b>Всего записей:</b> {{ stats.count }}</span>
        <span><b>Среднее значение:</b> {{ stats.avg }}</span>
        <span><b>Максимум:</b> {{ stats.max }}</span>
        <span><b>Минимум:</b> {{ stats.min }}</span>
      </div>
    </div>
  </div>

  <div class="p-2">

    <form @submit.prevent="onCategoryAdd">
      <div class="row g-2">
        <div class="col">
          <div class="form-floating">
            <input type="text" class="form-control" v-model="categoryToAdd.name" required />
            <label>Название категории</label>
          </div>
        </div>
        <div class="col-auto d-flex align-items-center gap-2">
          <input class="form-control" type="file" ref="categoryPictureRef" @change="categoriesAddPictureChange">
          <img :src="categoryAddImageUrl" style="max-height: 60px;" alt="">
        </div>
        <div class="col-auto align-self-center">
          <button class="btn btn-primary">Добавить</button>
        </div>
      </div>
    </form>

    <div class="mt-3" style="max-width: 300px;">
      <input type="text" class="form-control" placeholder="Поиск категории..." v-model="filters.name" @input="applyFilters">
    </div>

    <div class="mt-3">
      <div v-for="item in categories" class="item-row">
        <b>{{ item.name }}</b>

        <div style="min-height: 60px; display: flex; align-items: center;">
          <img v-if="item.image" :src="item.image" style="max-height: 60px;" alt="" data-bs-toggle="modal" data-bs-target="#imageViewerModal" @click="imageToView = item.image">
        </div>

        <button
          class="btn btn-success"
          @click="onCategoryEditClick(item)"
          data-bs-toggle="modal"
          data-bs-target="#editCategoryModal"
          v-if="otpGood"
        >
          <i class="bi bi-pen-fill"></i>
        </button>

        <button class="btn btn-danger" @click="onRemoveClick(item)" v-if="otpGood">
          <i class="bi bi-x"></i>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.item-row {
  padding: 0.5rem;
  margin: 0.5rem 0;
  border: 1px solid silver;
  border-radius: 8px;
  display: grid;
  grid-template-columns: 1fr 100px 42px 42px;
  align-items: center;
  gap: 16px;
}
</style>