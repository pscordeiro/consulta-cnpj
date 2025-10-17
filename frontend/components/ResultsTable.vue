<template>
  <div class="glass-card p-6 animate-in">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div class="flex items-center gap-3">
        <TableIcon class="h-5 w-5 text-primary" />
        <h2 class="section-title">Resultados da Consulta</h2>
      </div>
      <div class="flex gap-2">
        <button
          @click="exportToExcel"
          :disabled="!results || results.length === 0"
          class="btn-modern-secondary flex items-center gap-2 text-sm"
        >
          <Download class="h-4 w-4" />
          Exportar Excel
        </button>
        <button
          @click="copyToClipboard"
          :disabled="!results || results.length === 0"
          class="btn-modern-ghost flex items-center gap-2 text-sm"
        >
          <Copy class="h-4 w-4" />
          Copiar
        </button>
      </div>
    </div>

    <!-- Summary Cards -->
    <div v-if="summary" class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
      <div class="stat-card bg-gradient-to-br from-blue-500/10 to-blue-500/5 border-blue-500/20">
        <div class="flex items-center justify-between">
          <div>
            <div class="stat-card-label">Total de CNPJs</div>
            <div class="stat-card-value text-blue-600 dark:text-blue-400">{{ summary.total }}</div>
          </div>
          <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-500/20">
            <Hash class="h-6 w-6 text-blue-600 dark:text-blue-400" />
          </div>
        </div>
      </div>

      <div class="stat-card bg-gradient-to-br from-green-500/10 to-green-500/5 border-green-500/20">
        <div class="flex items-center justify-between">
          <div>
            <div class="stat-card-label">Encontrados</div>
            <div class="stat-card-value text-green-600 dark:text-green-400">
              {{ summary.successful }}
              <span class="text-base font-normal text-muted-foreground ml-2">
                ({{ ((summary.successful / summary.total) * 100).toFixed(1) }}%)
              </span>
            </div>
          </div>
          <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-green-500/20">
            <CheckCircle2 class="h-6 w-6 text-green-600 dark:text-green-400" />
          </div>
        </div>
      </div>

      <div class="stat-card bg-gradient-to-br from-red-500/10 to-red-500/5 border-red-500/20">
        <div class="flex items-center justify-between">
          <div>
            <div class="stat-card-label">Não Encontrados</div>
            <div class="stat-card-value text-red-600 dark:text-red-400">
              {{ summary.failed }}
              <span class="text-base font-normal text-muted-foreground ml-2">
                ({{ ((summary.failed / summary.total) * 100).toFixed(1) }}%)
              </span>
            </div>
          </div>
          <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-red-500/20">
            <XCircle class="h-6 w-6 text-red-600 dark:text-red-400" />
          </div>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-if="!results || results.length === 0" class="flex flex-col items-center justify-center py-16 text-center">
      <div class="flex h-16 w-16 items-center justify-center rounded-full bg-muted/50 mb-4">
        <FileQuestion class="h-8 w-8 text-muted-foreground" />
      </div>
      <h3 class="font-semibold text-lg mb-1">Nenhum resultado</h3>
      <p class="text-sm text-muted-foreground">
        Realize uma consulta para visualizar os resultados aqui
      </p>
    </div>

    <!-- Results Table -->
    <div v-else class="overflow-hidden rounded-xl border border-border">
      <div class="overflow-x-auto">
        <table class="table-modern">
          <thead class="bg-muted/50">
            <tr>
              <th class="sticky left-0 bg-muted/50 backdrop-blur-sm">
                <div class="flex items-center gap-2">
                  <Hash class="h-3.5 w-3.5" />
                  CNPJ
                </div>
              </th>
              <th>
                <div class="flex items-center gap-2">
                  <Activity class="h-3.5 w-3.5" />
                  Status
                </div>
              </th>
              <th v-for="column in displayColumns" :key="column">
                {{ formatColumnName(column) }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(result, index) in paginatedResults" :key="index" class="group">
              <td class="sticky left-0 bg-background/95 backdrop-blur-sm font-mono text-xs">
                {{ result.cnpj }}
              </td>
              <td>
                <span
                  class="status-badge"
                  :class="{
                    'status-success': result.status === 'Encontrado',
                    'status-error': result.status === 'Não Encontrado' || result.status === 'Erro',
                    'status-warning': result.status === 'CNPJ Inválido'
                  }"
                >
                  <CheckCircle2 v-if="result.status === 'Encontrado'" class="h-3 w-3" />
                  <XCircle v-else-if="result.status === 'Não Encontrado' || result.status === 'Erro'" class="h-3 w-3" />
                  <AlertTriangle v-else class="h-3 w-3" />
                  {{ result.status }}
                </span>
              </td>
              <td v-for="column in displayColumns" :key="column" class="text-sm">
                {{ result.data?.[column] || '-' }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Pagination -->
    <div v-if="totalPages > 1" class="flex items-center justify-between mt-6 pt-6 border-t border-border">
      <div class="text-sm text-muted-foreground">
        Mostrando {{ (currentPage - 1) * itemsPerPage + 1 }} a {{ Math.min(currentPage * itemsPerPage, results.length) }} de {{ results.length }} resultados
      </div>
      <div class="flex items-center gap-2">
        <button
          @click="currentPage--"
          :disabled="currentPage === 1"
          class="btn-modern-ghost flex items-center gap-1 text-sm disabled:opacity-50"
        >
          <ChevronLeft class="h-4 w-4" />
          Anterior
        </button>
        <div class="flex items-center gap-1">
          <template v-for="page in visiblePages" :key="page">
            <button
              v-if="page !== '...'"
              @click="currentPage = page"
              :class="cn(
                'flex h-8 w-8 items-center justify-center rounded-lg text-sm font-medium transition-all',
                currentPage === page
                  ? 'bg-primary text-primary-foreground shadow-lg'
                  : 'hover:bg-accent'
              )"
            >
              {{ page }}
            </button>
            <span v-else class="px-2 text-muted-foreground">...</span>
          </template>
        </div>
        <button
          @click="currentPage++"
          :disabled="currentPage === totalPages"
          class="btn-modern-ghost flex items-center gap-1 text-sm disabled:opacity-50"
        >
          Próxima
          <ChevronRight class="h-4 w-4" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import {
  TableIcon,
  Download,
  Copy,
  Hash,
  CheckCircle2,
  XCircle,
  FileQuestion,
  Activity,
  AlertTriangle,
  ChevronLeft,
  ChevronRight
} from 'lucide-vue-next'
import { cn } from '~/lib/utils'

interface Result {
  cnpj: string
  status: string
  data?: Record<string, any>
  error?: string
}

interface Summary {
  total: number
  successful: number
  failed: number
}

const props = defineProps<{
  results: Result[]
  summary?: Summary
}>()

const currentPage = ref(1)
const itemsPerPage = 50

// Get all unique columns from results
const displayColumns = computed(() => {
  const columns = new Set<string>()
  props.results?.forEach(result => {
    if (result.data) {
      Object.keys(result.data).forEach(key => columns.add(key))
    }
  })
  return Array.from(columns).filter(col => col !== 'cnpj_basico')
})

// Pagination
const totalPages = computed(() => {
  if (!props.results) return 0
  return Math.ceil(props.results.length / itemsPerPage)
})

const paginatedResults = computed(() => {
  if (!props.results) return []
  const start = (currentPage.value - 1) * itemsPerPage
  const end = start + itemsPerPage
  return props.results.slice(start, end)
})

// Visible page numbers for pagination
const visiblePages = computed(() => {
  const total = totalPages.value
  const current = currentPage.value
  const pages: (number | string)[] = []

  if (total <= 7) {
    for (let i = 1; i <= total; i++) {
      pages.push(i)
    }
  } else {
    if (current <= 3) {
      for (let i = 1; i <= 5; i++) {
        pages.push(i)
      }
      pages.push('...')
      pages.push(total)
    } else if (current >= total - 2) {
      pages.push(1)
      pages.push('...')
      for (let i = total - 4; i <= total; i++) {
        pages.push(i)
      }
    } else {
      pages.push(1)
      pages.push('...')
      for (let i = current - 1; i <= current + 1; i++) {
        pages.push(i)
      }
      pages.push('...')
      pages.push(total)
    }
  }

  return pages
})

// Format column name for display
const formatColumnName = (column: string): string => {
  return column
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

// Export to Excel (placeholder)
const exportToExcel = () => {
  alert('Funcionalidade de exportação em desenvolvimento. Em breve você poderá exportar para Excel!')
}

// Copy to clipboard
const copyToClipboard = () => {
  if (!props.results) return

  const text = props.results.map(r => {
    const dataStr = r.data ? Object.values(r.data).join('\t') : ''
    return `${r.cnpj}\t${r.status}\t${dataStr}`
  }).join('\n')

  navigator.clipboard.writeText(text)
  alert('✓ Dados copiados para a área de transferência!')
}
</script>

<style scoped>
/* Sticky column shadow on scroll */
.table-modern tbody td.sticky {
  box-shadow: 2px 0 4px rgba(0, 0, 0, 0.05);
}

.dark .table-modern tbody td.sticky {
  box-shadow: 2px 0 4px rgba(0, 0, 0, 0.2);
}
</style>
