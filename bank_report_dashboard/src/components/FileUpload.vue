<template>
  <div class="flex items-center mb-8 bg-white p-6 rounded-lg shadow-md">
    <select v-model="selectedBank" @change="handleBankChange" class="mr-4 p-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all duration-200">
      <option value="" disabled>Banc no sel·leccionat</option>
      <option v-for="bank in banks" :key="bank.name" :value="bank.name">{{ bank.name }}</option>
    </select>
    <label :class="[
      'p-3 rounded-md cursor-pointer ml-10 mr-4 transition-all duration-200',
      selectedBank ? 'bg-blue-500 text-white hover:bg-blue-600' : 'bg-gray-300 text-gray-500 cursor-not-allowed'
    ]">
      <span class="flex items-center">
        <!-- Icon: Heroicons v1 "cloud-upload" (MIT), see THIRD-PARTY-NOTICES.md -->
        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"></path></svg>
        Pujar arxiu Excel
      </span>
      <input 
        ref="fileInput"
        type="file" 
        accept=".xls,.xlsx" 
        @change="handleFileUpload" 
        class="hidden" 
        :disabled="!selectedBank"
      >
    </label>
    <span v-if="fileName" class="text-gray-700">{{ fileName }}</span>
    <span v-else class="text-gray-500 italic">Cap arxiu sel·leccionat</span>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'FileUpload',
  emits: ['file-uploaded', 'bank-selected'],
  setup(props, { emit }) {
    const selectedBank = ref('')
    const fileName = ref('')
    const banks = ref([])
    const fileInput = ref(null)

    const fetchBanks = async () => {
      try {
        const response = await fetch('/api/resource/Banking Entity?limit_page_length=None')
        const data = await response.json()
        banks.value = data.data
      } catch (error) {
        console.error('Error fetching banks:', error)
      }
    }

    onMounted(() => {
      fetchBanks()
    })

    const handleFileUpload = (event) => {
      if (!selectedBank.value) return // Prevent upload if no bank is selected

      const file = event.target.files[0]
      if (file) {
        fileName.value = file.name
        emit('file-uploaded', { file, bank: selectedBank.value })
      }
    }

    const handleBankChange = () => {
      fileName.value = ''
      if (fileInput.value) {
        fileInput.value.value = ''  // Reset the file input
      }
      emit('bank-selected')
    }

    return {
      selectedBank,
      fileName,
      banks,
      fileInput,
      handleFileUpload,
      handleBankChange
    }
  }
}
</script>
