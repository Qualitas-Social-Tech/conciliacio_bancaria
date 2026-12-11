<template>
  <div>
    <NavBar 
      :isLoggedIn="$auth.isLoggedIn" 
      :username="username ? username : ''"
      @logout="logout" 
    />
    <router-view />
  </div>
</template>

<script setup>
import { inject, onMounted, ref } from 'vue';
import axios from 'axios';
import NavBar from './components/NavBar.vue';

const $auth = inject('$auth');
const username = ref();

onMounted(async () => {
  if ($auth.isLoggedIn) {

    try {
        const response = await axios.get(
          '/api/method/conciliacio_bancaria.api.user_utils.get_user_name',
          {
            headers: {
              'X-Frappe-Site-Name': window.location.hostname,
              'X-Frappe-CSRF-Token': window.csrf_token,
              'Content-Type': 'multipart/form-data'
            }
          }
        );

        username.value = response.data.message.first_name;

      } catch (error) {
        console.error('Error retrieving the user\'s first name. ', error);
      }

     
      try {
        const response = await axios.get(
          '/api/method/conciliacio_bancaria.api.user_utils.get_csrf_token',
          {
            headers: {
              'X-Frappe-Site-Name': window.location.hostname,
              'Content-Type': 'application/json'
            }
          }
        );

        window.csrf_token = response.data.message.csrf_token; 
      } catch (error) {
        console.error('Error retrieving CSRF token: ', error);
      }
  }
});

const logout = () => {
  if ($auth && typeof $auth.logout === 'function') {
    $auth.logout();
  } else {
    console.error('Logout function not available');
  }
};
</script>
