<template>
  <div class="min-h-screen bg-gray-100">
    <div v-if="errorMessage" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative" role="alert">
      <span class="block sm:inline">{{ errorMessage }}</span>
    </div>
    <div v-else class="bg-gray-100 border border-gray-100 px-4 py-3 rounded relative select-none">
      <span class="block sm:inline select-none">&nbsp;</span>
    </div>
    <div class="container mx-auto mt-8">
      <FileUpload 
        @file-uploaded="handleUploadedFile" 
        @bank-selected="resetTableData"
      />
      <TransactionsTable 
        :tableData="tableData"
        :selectedBank="selectedBank"
      />
    </div>
  </div>
</template>

<script>
import { ref, inject } from 'vue'
import FileUpload from './FileUpload.vue'
import TransactionsTable from './TransactionsTable.vue'

export default {
  name: 'BankReconciliationApp',
  components: {
    FileUpload,
    TransactionsTable
  },
  setup() {
    const tableData = ref([]);
    const selectedBank = ref('');
    const errorMessage = ref('');
    const $call = inject('$call');
    
    const handleUploadedFile = async ({ file, bank }) => {
      selectedBank.value = bank;
      errorMessage.value = ''; // Clear any previous error message
      tableData.value = []; // Clear the table data before processing the new file

      // Convert file to base64
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = async () => {
        const base64File = reader.result.split(',')[1];

        const body = {
          file: base64File,
          bank: bank
        };
        
        try {
          const data = await $call('conciliacio_bancaria.api.excel_manager.extract_excel_data', body);

          if (data.operation_result === 'success') {
            tableData.value = data.extracted_table;
          } else {
            throw new Error(data.error || 'Unknown error');
          }
        } catch (error) {
          errorMessage.value = `Error al processar arxiu Excel pel banc "${selectedBank.value}". Si us plau reviseu que el format d'arxiu és el correcte.`;
          console.error('Error processing file:', error.message);
          // tableData.value is already empty, so we don't need to clear it again here
        }
      };
    }

    const resetTableData = () => {
      tableData.value = [];
    }

    return {
      tableData,
      selectedBank,
      handleUploadedFile,
      errorMessage,
      resetTableData
    }
  }
}
</script>
