<script setup>
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
});

const categories = ref([]);
const categoryToAdd = ref({});
const categoryToEdit = ref({});

async function fetchCategories() {
  const r = await axios.get('/api/category/');
  categories.value = r.data;
}

onBeforeMount(async () => {
  await fetchCategories();
});

async function onCategoryAdd() {
  await axios.post('/api/category/', {
    ...categoryToAdd.value,
  })
  await fetchCategories();
}

async function onRemoveClick(category) {
  await axios.delete(`/api/category/${category.id}/`);
  await fetchCategories();
}

function onCategoryEditClick(category) {
  categoryToEdit.value = { ...category };
}

async function onUpdateCategory() {
  await axios.put(`/api/category/${categoryToEdit.value.id}/`, {
    name: categoryToEdit.value.name,
  });
  await fetchCategories();
}
</script>

<template>

  <div class="modal fade" id="editCategoryModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать</h1>
          <button 
            type="button"
            class="btn-close" 
            data-bs-dismiss="modal" 
            aria-label="Close"> </button>
        </div>
        <div class="modal-body">
          <div class="form-floating">
            <input type="text" class="form-control" v-model="categoryToEdit.name" required />
            <label>Название категории</label>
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

  <div class="p-2">

    <form @submit.prevent="onCategoryAdd">
      <div class="row g-2">
        <div class="col">
          <div class="form-floating">
            <input type="text" class="form-control" v-model="categoryToAdd.name" required />
            <label>Название категории</label>
          </div>
        </div>
        <div class="col-auto align-self-center">
          <button class="btn btn-primary">Добавить</button>
        </div>
      </div>
    </form>


    <div class="mt-3">
      <div v-for="item in categories" class="item-row">
        <b>{{ item.name }}</b>

        <button
          class="btn btn-success"
          @click="onCategoryEditClick(item)"
          data-bs-toggle="modal"
          data-bs-target="#editCategoryModal"
        >
          <i class="bi bi-pen-fill"></i>
        </button>

        <button class="btn btn-danger" @click="onRemoveClick(item)">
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
  grid-template-columns: 1fr auto auto;
  align-items: center;
  gap: 16px;
}
</style>