<template>
  <div class="glass-card p-6 animate-in">
    <div class="flex items-center justify-between mb-6">
      <div class="flex items-center gap-3">
        <Settings class="h-5 w-5 text-primary" />
        <h2 class="section-title">Seleção de Campos</h2>
      </div>

      <div class="flex gap-2">
        <button @click="selectAll" class="btn-modern-secondary flex items-center gap-2 text-sm">
          <CheckSquare class="h-4 w-4" />
          Selecionar Todos
        </button>
        <button @click="clearAll" class="btn-modern-ghost flex items-center gap-2 text-sm">
          <X class="h-4 w-4" />
          Limpar
        </button>
      </div>
    </div>

    <div v-if="loading" class="flex justify-center py-12">
      <div class="loading-spinner"></div>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <!-- Empresa Fields -->
      <div class="field-category modern-card bg-blue-500/5">
        <div class="flex items-center gap-2 mb-4 pb-3 border-b border-border">
          <Building2 class="h-4 w-4 text-blue-600 dark:text-blue-400" />
          <h4 class="font-semibold text-sm text-blue-600 dark:text-blue-400">Empresa</h4>
          <span class="ml-auto text-xs text-muted-foreground">
            {{ countSelected(availableFields.empresa) }}/{{ availableFields.empresa.length }}
          </span>
        </div>
        <div class="space-y-1 max-h-[400px] overflow-y-auto pr-2">
          <label
            v-for="field in availableFields.empresa"
            :key="field.name"
            class="flex items-start gap-2 p-2 rounded-lg cursor-pointer transition-all hover:bg-accent group"
          >
            <input
              type="checkbox"
              :value="field.name"
              v-model="selectedFieldsLocal"
              class="mt-0.5 h-4 w-4 rounded border-border text-primary focus:ring-2 focus:ring-primary focus:ring-offset-0 cursor-pointer"
            />
            <div class="flex-1 min-w-0">
              <div class="font-medium text-xs">{{ field.label }}</div>
              <div class="text-[10px] text-muted-foreground line-clamp-2">{{ field.description }}</div>
            </div>
          </label>
        </div>
      </div>

      <!-- Estabelecimento Fields -->
      <div class="field-category modern-card bg-green-500/5">
        <div class="flex items-center gap-2 mb-4 pb-3 border-b border-border">
          <MapPin class="h-4 w-4 text-green-600 dark:text-green-400" />
          <h4 class="font-semibold text-sm text-green-600 dark:text-green-400">Estabelecimento</h4>
          <span class="ml-auto text-xs text-muted-foreground">
            {{ countSelected(availableFields.estabelecimento) }}/{{ availableFields.estabelecimento.length }}
          </span>
        </div>
        <div class="space-y-1 max-h-[400px] overflow-y-auto pr-2">
          <label
            v-for="field in availableFields.estabelecimento"
            :key="field.name"
            class="flex items-start gap-2 p-2 rounded-lg cursor-pointer transition-all hover:bg-accent group"
          >
            <input
              type="checkbox"
              :value="field.name"
              v-model="selectedFieldsLocal"
              class="mt-0.5 h-4 w-4 rounded border-border text-primary focus:ring-2 focus:ring-primary focus:ring-offset-0 cursor-pointer"
            />
            <div class="flex-1 min-w-0">
              <div class="font-medium text-xs">{{ field.label }}</div>
              <div class="text-[10px] text-muted-foreground line-clamp-2">{{ field.description }}</div>
            </div>
          </label>
        </div>
      </div>

      <!-- Simples Fields -->
      <div class="field-category modern-card bg-purple-500/5">
        <div class="flex items-center gap-2 mb-4 pb-3 border-b border-border">
          <BadgeCheck class="h-4 w-4 text-purple-600 dark:text-purple-400" />
          <h4 class="font-semibold text-sm text-purple-600 dark:text-purple-400">Simples Nacional</h4>
          <span class="ml-auto text-xs text-muted-foreground">
            {{ countSelected(availableFields.simples) }}/{{ availableFields.simples.length }}
          </span>
        </div>
        <div class="space-y-1 max-h-[400px] overflow-y-auto pr-2">
          <label
            v-for="field in availableFields.simples"
            :key="field.name"
            class="flex items-start gap-2 p-2 rounded-lg cursor-pointer transition-all hover:bg-accent group"
          >
            <input
              type="checkbox"
              :value="field.name"
              v-model="selectedFieldsLocal"
              class="mt-0.5 h-4 w-4 rounded border-border text-primary focus:ring-2 focus:ring-primary focus:ring-offset-0 cursor-pointer"
            />
            <div class="flex-1 min-w-0">
              <div class="font-medium text-xs">{{ field.label }}</div>
              <div class="text-[10px] text-muted-foreground line-clamp-2">{{ field.description }}</div>
            </div>
          </label>
        </div>
      </div>

      <!-- CNAE Fields -->
      <div class="field-category modern-card bg-orange-500/5">
        <div class="flex items-center gap-2 mb-4 pb-3 border-b border-border">
          <Briefcase class="h-4 w-4 text-orange-600 dark:text-orange-400" />
          <h4 class="font-semibold text-sm text-orange-600 dark:text-orange-400">CNAE</h4>
          <span class="ml-auto text-xs text-muted-foreground">
            {{ countSelected(availableFields.cnae) }}/{{ availableFields.cnae.length }}
          </span>
        </div>
        <div class="space-y-1 max-h-[400px] overflow-y-auto pr-2">
          <label
            v-for="field in availableFields.cnae"
            :key="field.name"
            class="flex items-start gap-2 p-2 rounded-lg cursor-pointer transition-all hover:bg-accent group"
          >
            <input
              type="checkbox"
              :value="field.name"
              v-model="selectedFieldsLocal"
              class="mt-0.5 h-4 w-4 rounded border-border text-primary focus:ring-2 focus:ring-primary focus:ring-offset-0 cursor-pointer"
            />
            <div class="flex-1 min-w-0">
              <div class="font-medium text-xs">{{ field.label }}</div>
              <div class="text-[10px] text-muted-foreground line-clamp-2">{{ field.description }}</div>
            </div>
          </label>
        </div>
      </div>
    </div>

    <div class="mt-6 modern-card border-primary/20 bg-primary/5">
      <div class="flex items-start gap-3">
        <Info class="h-5 w-5 text-primary shrink-0 mt-0.5" />
        <div>
          <p class="text-sm font-medium">
            <strong>{{ selectedFieldsLocal.length || 'Todos os' }}</strong> campos selecionados
          </p>
          <p v-if="selectedFieldsLocal.length === 0" class="text-xs text-muted-foreground mt-1">
            Deixe em branco para retornar todos os campos disponíveis
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import {
  Settings,
  CheckSquare,
  X,
  Building2,
  MapPin,
  BadgeCheck,
  Briefcase,
  Info
} from 'lucide-vue-next'

const props = defineProps<{
  modelValue: string[]
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: string[]): void
}>()

const { getAvailableFields } = useReceitaApi()

const loading = ref(true)
const availableFields = ref<any>({
  empresa: [],
  estabelecimento: [],
  simples: [],
  cnae: []
})
const selectedFieldsLocal = ref<string[]>([...props.modelValue])

// Count selected fields in a category
const countSelected = (category: any[]) => {
  return category.filter(field => selectedFieldsLocal.value.includes(field.name)).length
}

// Load available fields from API
onMounted(async () => {
  try {
    availableFields.value = await getAvailableFields()
  } catch (error) {
    console.error('Error loading fields:', error)
  } finally {
    loading.value = false
  }
})

// Watch for changes and emit
watch(selectedFieldsLocal, (newValue) => {
  emit('update:modelValue', newValue)
}, { deep: true })

// Select all fields
const selectAll = () => {
  const allFields: string[] = []
  Object.values(availableFields.value).forEach((category: any) => {
    category.forEach((field: any) => {
      allFields.push(field.name)
    })
  })
  selectedFieldsLocal.value = allFields
}

// Clear all selections
const clearAll = () => {
  selectedFieldsLocal.value = []
}
</script>

<style scoped>
/* Custom scrollbar for field categories */
.field-category ::-webkit-scrollbar {
  width: 6px;
}

.field-category ::-webkit-scrollbar-track {
  background: transparent;
}

.field-category ::-webkit-scrollbar-thumb {
  background: hsl(var(--muted));
  border-radius: 3px;
}

.field-category ::-webkit-scrollbar-thumb:hover {
  background: hsl(var(--muted-foreground) / 0.5);
}
</style>
