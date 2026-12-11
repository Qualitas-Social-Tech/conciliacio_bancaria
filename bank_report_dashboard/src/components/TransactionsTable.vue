<template>
  <div class="bg-white p-6 rounded-lg shadow-md">
    <!-- Toast message -->
    <div v-if="errorMessage" class="bg-red-100 border-l-4 border-red-500 text-red-700 p-4 rounded-md mb-6" role="alert">
      <p class="font-bold">Error</p>
      <p>{{ errorMessage }}</p>
    </div>

    <!-- Row for counter and export button -->
    <div class="flex justify-between items-center mb-6">
      <p v-if="discrepancyCount > 0" class="text-red-500 font-semibold">{{ discrepancyCount }} accions requerides</p>
      <p v-else class="text-red-500 font-semibold">&nbsp;</p>
      
      <button 
        @click="exportToExcel" 
        :disabled="!canExport"
        :class="[
          'px-4 py-2 rounded-md transition-all duration-200',
          canExport ? 'bg-blue-500 text-white hover:bg-blue-600' : 'bg-gray-300 text-gray-500 cursor-not-allowed'
        ]"
      >
        <span class="flex items-center">
          <!-- Icon: Heroicons v1 "document-download" (MIT), see THIRD-PARTY-NOTICES.md -->
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path></svg>
          Exportar Excel
        </span>
      </button>
    </div>

    <div class="overflow-x-auto">
      <table class="w-full bg-white shadow-md rounded-lg overflow-hidden">
        <thead>
          <tr class="bg-gray-200 text-gray-700">
            <th class="p-3 text-left cursor-pointer" @click="sortTable('CONCEPT')">
              <span>CONCEPT 🠓🠑</span>
            </th>
            <th class="p-3 text-left cursor-pointer" @click="sortTable('OPDATE')">
              <span>OPDATE 🠓🠑</span>
            </th>
            <th class="p-3 text-left">DESCRIPTION</th>
            <th class="p-3 text-right">AMOUNT</th>
            <th class="p-3 text-right">FINALBALANCE</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in localTableData" :key="row.ID" class="border-b hover:bg-gray-50 transition-colors duration-200">
            <td class="p-3">
              <select 
                v-if="isEditable(row)" 
                v-model="row.CONCEPT" 
                @change="updateConcept(row, $event.target.value)" 
                class="w-full p-2 border rounded-md focus:outline-none transition-all duration-200 discrepancy-select" 
                :class="{
                  'text-green-500 ring-2 ring-red-500': !row.manuallyUpdated && 'discrepancy',
                  'text-red-500 focus:ring-2 focus:ring-red-500': row.CONCEPT === 'discrepancy',
                  'text-green-500': row.manuallyUpdated
                }"
              >
                <option value="discrepancy" disabled hidden>acció requerida</option>
                <option v-for="concept in concepts" :key="concept.name" :value="concept.name">
                  {{ concept.name }}
                </option>
              </select>
              <span v-else :class="{ 'text-blue-500': row.manuallyUpdated, 'discrepancy-value': row.CONCEPT === 'discrepancy' }">{{ row.CONCEPT }}</span>
            </td>
            <td class="p-3">{{ row.OPDATE }}</td>
            <td class="p-3">{{ row.DESCRIPTION }}</td>
            <td class="p-3 text-right">{{ row.AMOUNT }}</td>
            <td class="p-3 text-right">{{ row.FINALBALANCE }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
export default {
  name: 'TransactionsTable',
  props: {
    tableData: Array,
    selectedBank: String
  },
  
  data() {
    return {
      discrepancyCount: 0,
      concepts: [],
      editableCells: new Set(),
      localTableData: [],
      originalOrder: [],
      errorMessage: '',
      sortedColumn: 'OPDATE',
      sortOrder: 'desc',
    };
  },

  computed: {
    canExport() {
      return this.localTableData.length > 0;
    }
  },

  created() {
    this.fetchConcepts();
  },

  methods: {
    showError(message) {
      this.errorMessage = message;
      setTimeout(() => {
        this.errorMessage = '';
      }, 5000); // Hide the message after 5 seconds
    },

    isEditable(row) {
      return row.CONCEPT === 'discrepancy' || this.editableCells.has(row.ID);
    },

    initializeEditableCells() {
      this.localTableData.forEach(row => {
        if (row.CONCEPT === 'discrepancy') this.editableCells.add(row.ID);
      });
    },

    updateDiscrepancyCount() {
      this.discrepancyCount = this.localTableData.filter(row => row.CONCEPT === 'discrepancy').length;
    },

    updateConcept(row, newValue) {
      row.CONCEPT = newValue;
      row.manuallyUpdated = true; // Mark the row as manually updated
      this.editableCells.add(row.ID);
      this.updateDiscrepancyCount();
      this.$emit('update-concept', row.ID, newValue);
    },

    async fetchConcepts() {
      try {
        const response = await fetch('/api/resource/Standard Concept?limit_page_length=None');
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        const data = await response.json();
        this.concepts = data.data;
      } catch (error) {
        console.error('Backend connection error: unable to fetch Standard Concepts:', error);
        this.showError('Error de connexió amb el backend: no s\'han pogut carregar dades [Standard Concept].');
      }
    },

    async fetchConceptEquivalences() {
      try {
        const response = await fetch(`/api/resource/Concept Equivalence?limit_page_length=None&fields=["name","banking_entity","original_concept","standard_concept"]&filters=[["banking_entity","=","${this.selectedBank}"]]`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        const data = await response.json();
        this.updateConceptsFromEquivalences(data.data);
      } catch (error) {
        console.error('Backend connection error: unable to fetch Concept Equivalences:', error);
        this.showError('Error de connexió amb el backend: no s\'han pogut carregar dades [Concept Equivalence].');
      }
    },

    updateConceptsFromEquivalences(conceptEquivalences) {
      const conceptMap = new Map(
        conceptEquivalences.map(eq => [
          eq.original_concept.trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""),
          eq.standard_concept
        ])
      );
      
      this.localTableData = this.localTableData.map(row => {
        const normalizedDescription = row.DESCRIPTION.trim().toLowerCase()
          .normalize("NFD").replace(/[\u0300-\u036f]/g, "");
        
        if (conceptMap.has(normalizedDescription)) {
          this.editableCells.delete(row.ID);
          return { ...row, CONCEPT: conceptMap.get(normalizedDescription), manuallyUpdated: false };
        } else {
          this.editableCells.add(row.ID);
          return { ...row, CONCEPT: 'discrepancy', manuallyUpdated: false };
        }
      });
      this.updateDiscrepancyCount();
    },

    async exportToExcel() {
      if (!this.canExport) return; // Prevent export if there's no data

      try {
        const response = await fetch('/api/method/conciliacio_bancaria.api.excel_manager.export_to_excel', {
          method: 'POST',
          body: JSON.stringify({ updated_data: this.localTableData }),
          headers: {
                'X-Frappe-Site-Name': window.location.hostname,
                'X-Frappe-CSRF-Token': window.csrf_token,
                'Content-Type': 'application/json'
          },
        });

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;

        // Get current date and time in DD-MM-YYYY HH:mm format
        const now = new Date();
        const currentDate = now.toLocaleDateString('ca-ES', {
          day: '2-digit',
          month: '2-digit',
          year: 'numeric'
        }).replace(/\//g, '-');

        const hours = String(now.getHours()).padStart(2, '0');
        const minutes = String(now.getMinutes()).padStart(2, '0');
        const currentTime = `${hours}:${minutes}`;

        // Create the filename with the selected bank, current date, and current time
        a.download = `Extracte ${this.selectedBank} ${currentDate} ${currentTime}.xlsx`;
        
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
      } catch (error) {
        console.error('Backend connection error: unable to export Excel file:', error);
        this.showError('Error de connexió amb backend: no s\'ha pogut exportar l\'arxiu Excel.');
      }
    },

    sortTable(column) {
      if (this.sortedColumn === column) {
        this.sortOrder = this.sortOrder === 'asc' ? 'desc' : 'asc';
      } else {
        this.sortedColumn = column;
        this.sortOrder = 'asc';
      }

      if (column === 'OPDATE') {
        const currentConcepts = new Map(this.localTableData.map(row => [row.ID, row.CONCEPT]));
        if (this.sortOrder === 'asc') {
          // For ascending order, reverse the original order
          this.localTableData = [...this.originalOrder].reverse().map(row => ({
            ...row,
            CONCEPT: currentConcepts.get(row.ID) || row.CONCEPT
          }));
        } else {
          // For descending order, revert to the original order
          this.localTableData = this.originalOrder.map(row => ({
            ...row,
            CONCEPT: currentConcepts.get(row.ID) || row.CONCEPT
          }));
        }
      } else if (column === 'CONCEPT') {
        this.localTableData.sort((a, b) => {
          let result = 0;
          if (a[column] === 'discrepancy' && b[column] !== 'discrepancy') result = -1;
          else if (a[column] !== 'discrepancy' && b[column] === 'discrepancy') result = 1;
          else if (a.manuallyUpdated && !b.manuallyUpdated) result = -1;
          else if (!a.manuallyUpdated && b.manuallyUpdated) result = 1;
          else if (a[column] < b[column]) result = -1;
          else if (a[column] > b[column]) result = 1;
          return this.sortOrder === 'asc' ? result : -result;
        });
      }
    },
  },
  watch: {
    tableData: {
      immediate: true,
      deep: true,
      handler(newData) {
        this.localTableData = newData.map((row, index) => ({ 
          ...row, 
          manuallyUpdated: false,
          originalIndex: row.originalIndex || index
        }));
        // Store a deep copy of the original data
        this.originalOrder = JSON.parse(JSON.stringify(this.localTableData));
        this.initializeEditableCells();
        this.updateDiscrepancyCount();
        if (this.selectedBank) {
          this.fetchConceptEquivalences();
        }
      }
    },
    selectedBank: {
      immediate: true,
      handler(newBank) {
        if (newBank && this.localTableData.length > 0) {
          this.fetchConceptEquivalences();
        }
      }
    }
  },
  emits: ['update-concept']
};
</script>

<style scoped>
.discrepancy-select {
  color: inherit;
}

.discrepancy-select option {
  color: black;
}

.discrepancy-value {
  color: #EF4444;
}

button:disabled {
  opacity: 0.5;
}

.text-green-500 {
  color: #349b15;
}

.text-red-500 {
  color: #e70909;
}

th.p-3.text-left.cursor-pointer.font-bold {
  font-weight: bold;
}
</style>
