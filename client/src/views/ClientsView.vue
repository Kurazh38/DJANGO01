<script setup>
import {onBeforeMount, ref, computed, watch} from 'vue';
import axios from 'axios';

const clients = ref([])
const totalCount = ref(0)

const page = ref(1);
const pageItemsCount = ref(10);
const loading = ref(false)

async function fetchClients() {
    loading.value = true;
    let r = await axios.get(`/api/clients/`, {
        params: {
            page: page.value,
        }
    })
    clients.value = r.data.results;
    totalCount.value = r.data.count;
    loading.value = false;
}

const pagesCount = computed(() => {
    return Math.trunc(totalCount.value / pageItemsCount.value + 1)
})

const clientsFiltered = computed(() => {
    return clients.value;
})

watch(page, () => {
    fetchClients();
})

onBeforeMount(() => {
    fetchClients();
})
</script>

<template>
<div v-if="loading">Гружу данные</div>
<table class="table">
  <thead>
    <tr>
      <th scope="col">#</th>
      <th scope="col">ФИО</th>
      <th scope="col">Роль (ID)</th>
      <th scope="col">username</th>
    </tr>
  </thead>
  <tbody>
    <tr v-for="c in clientsFiltered" :key="c.id">
      <th scope="row">{{c.id}}</th>
      <td>{{c.last_name}} {{ c.first_name }}</td>
      <td>{{c.role_id}}</td>
      <td>{{c.username}}</td>
      <td></td>
    </tr>
  </tbody>
</table>
<nav aria-label="Page navigation example">
  <ul class="pagination justify-content-center">
    <li class="page-item" @click="page -= 1">
      <a class="page-link" href="#">Previous</a>
    </li>
    <li @click="page = page - 1" class="page-item" v-if="page - 1 > 0"><a class="page-link" >{{ page - 1 }}</a></li>
    <li class="page-item" v-if="page > 0"><span href="" class="page-link">{{ page  }}</span></li>
    <li @click="page = page + 1" class="page-item" v-if="page + 1 < pagesCount"><a class="page-link" >{{ page + 1 }}</a></li>
    <li @click="page = page + 2" class="page-item" v-if="page + 2 < pagesCount"><a class="page-link" >{{ page + 2 }}</a></li>
    <li @click="page = page + 3" class="page-item" v-if="page + 3 < pagesCount"><a class="page-link" >{{ page + 3 }}</a></li>
    <li class="page-item">
      <a class="page-link" href="#" @click="page += 1">Next</a>
    </li>
  </ul>
</nav>
</template>

<style></style>