<script setup>
import {computed, ref, onBeforeMount } from 'vue';
import axios from "axios"
import Cookies from 'js-cookie';
import _ from 'lodash';

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
})

const products = ref([]);
const loading = ref(false);
const productToAdd = ref({});
const productToEdit = ref({});

const productPictureRef = ref({});
const productAddImageUrl = ref({});
const editProductPictureRef = ref({});
const productEditImageUrl = ref({});
const imageToView = ref({});

const category = ref([]);

async function fetchCategory() {
  const r = await axios.get("/api/category/");
  category.value = r.data;
}

async function fetchProducts() {
    loading.value = true;
    const r = await axios.get("/api/coffehouse/");
    console.log(r.data)
    products.value = r.data;
    loading.value = false;
}

onBeforeMount(async () => {
    await fetchProducts();
    await fetchCategory();
})

async function onProductAdd() {
  const formData = new FormData();

  formData.append('image', productPictureRef.value.files[0]);

  formData.set('name', productToAdd.value.name)
  formData.set('group', productToAdd.value.group)

  await axios.post("/api/coffehouse/", formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  await fetchProducts();
}

async function onRemoveClick(product) {
  await axios.delete(`/api/coffehouse/${product.id}/`);
  await fetchProducts();
}

async function onProductEditClick(product) {
  productToEdit.value = { ...product,
    group: product.group?.id ?? null,
  };
  productEditImageUrl.value = product.image;
}

async function onUpdateProduct() {
  
  const formData = new FormData();

  if (editProductPictureRef.value?.files?.[0]) {
    formData.append('image', editProductPictureRef.value.files[0]);
  }

  formData.set('name', productToEdit.value.name);
  formData.set('group', productToEdit.value.group);

  await axios.put(`/api/coffehouse/${productToEdit.value.id}/`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  await fetchProducts();
}

async function productsAddPictureChange() {
  productAddImageUrl.value = URL.createObjectURL(productPictureRef.value.files[0])
}

async function productsEditPictureChange() {
  productEditImageUrl.value = URL.createObjectURL(editProductPictureRef.value.files[0])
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
                  <input class="form-control" type="file" ref="editProductPictureRef" @change="productsEditPictureChange">
                  <img :src="productEditImageUrl" style="max-height: 60px;" alt="">
              </div>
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

<div class="p-2">
  <form @submit.prevent.stop="onProductAdd">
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
      <div class="col-auto d-flex align-items-center gap-2">
          <input class="form-control" type="file" ref="productPictureRef" @change="productsAddPictureChange">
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

  <div>
    <div v-for="item in products" class="product-item">
      <b>{{ item.name }}</b> 
      <b>{{ item.group.name }}</b>
      <div v-show="item.image">
        <img :src="item.image" style="max-height: 60px;" alt="" data-bs-toggle="modal" data-bs-target="#imageViewerModal" @click="imageToView = item.image">
      </div>
      
      <button
        class="btn btn-success"
        @click="onProductEditClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#editProductModal">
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
.product-item {
  padding: 0.5rem;
  margin: 0.5rem 0;
  border: 1px solid silver;
  border-radius: 8px;
  display: grid;
  grid-template-columns: 1fr auto auto auto auto;
  align-content: center;
  align-items: center; 
  gap: 16px;
}
</style>
