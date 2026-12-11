<template>
  <nav class="bg-white shadow-lg">
    <div class="container mx-auto">
      <div class="flex justify-between items-center">
        <div class="w-1/4 h-20"></div>
        <div class="w-1/2 flex justify-center">
          <div class="text-gray-800 font-bold text-3xl text-center">
            Harmonització de dades bancàries
          </div>
        </div>
        <div class="w-1/4 flex justify-end items-center">
          <a href="/app" class="text-gray-800 mx-2 hover:text-blue-600 transition-colors duration-200" v-if="isLoggedIn">Administració</a>
          <div class="relative" v-if="isLoggedIn">
            <button @click="toggleDropdown" class="text-gray-800 mx-2 hover:text-blue-600 transition-colors duration-200 flex items-center">
              {{ username || 'User' }} 
              <!-- Icon: Heroicons v1 "chevron-down" (MIT), see THIRD-PARTY-NOTICES.md -->
              <svg class="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
            </button>
            <div v-if="showDropdown" class="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg py-1 z-10">
              <a href="#" @click.prevent="handleLogout" class="block px-4 py-2 text-sm text-gray-700 hover:bg-blue-100 transition-colors duration-200">
                Logout
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const showDropdown = ref(false)

const props = defineProps({
  isLoggedIn: {
    type: Boolean,
    default: false
  },
  username: {
    type: String,
    default: ''
  }
});


const emit = defineEmits(['logout'])

const handleLogout = () => {
  emit('logout')
  showDropdown.value = false
}

const toggleDropdown = () => {
  showDropdown.value = !showDropdown.value
}

const closeDropdown = (event) => {
  if (!event.target.closest('.relative')) {
    showDropdown.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', closeDropdown)
})

onUnmounted(() => {
  document.removeEventListener('click', closeDropdown)
})
</script>

<style scoped>
.relative {
  position: relative;
}
</style>
