import { defineStore } from 'pinia';
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';
import Cookie from 'js-cookie';

const useProfileStore = defineStore('profileStore', () => {
    
    const isAuthenticated = ref(false);
    const userName = ref(null);
    const isSuperUser = ref(false);
    const otpGood = ref(false);

    async function fetchMe(){
        const r = await axios.get('/api/profile/me/');
        axios.defaults.headers.common['X-CSRFToken'] = Cookie.get('csrftoken');
        isAuthenticated.value = r.data.is_authenticated;
        userName.value = r.data.is_authenticated ? r.data.username : null;
        isSuperUser.value = r.data.is_superuser;
        otpGood.value = Boolean(r.data.otp_good);
    }

    async function fetchOtpStatus() {
        const r = await axios.get('/api/profile/otp-status/');
        otpGood.value = r.data.otp_good;
    }

    async function otpLogin(key) {
        const r = await axios.post('/api/profile/otp-login/', {
            key: key,
        });

        otpGood.value = r.data.success;
        return r.data.success;
    }

    async function login(username, password) {
        const r = await axios.post('/api/profile/login/', {
            username: username,
            password: password,
        });
        fetchMe();
    }

    async function logout() {
        await axios.post('/api/profile/logout/');
        otpGood.value = false;
        fetchMe();
    }

    onBeforeMount(() => {
        fetchMe();
    })

    return {
        isAuthenticated,
        userName,
        isSuperUser,
        otpGood,
        fetchMe,
        fetchOtpStatus,
        otpLogin,
        login,
        logout,
    }

})

export default useProfileStore