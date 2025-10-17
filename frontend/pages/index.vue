<template>
  <div class="min-h-screen gradient-bg">
    <!-- Header with Dark Mode Toggle -->
    <header class="relative overflow-hidden border-b border-border/40 backdrop-blur-xl">
      <div class="absolute inset-0 bg-gradient-to-r from-primary/10 via-transparent to-primary/10 opacity-50"></div>
      <div class="relative max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-4">
            <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/20 backdrop-blur-sm">
              <Database class="h-6 w-6 text-primary" />
            </div>
            <div>
              <h1 class="text-3xl font-bold tracking-tight bg-gradient-to-r from-primary to-primary/60 bg-clip-text text-transparent animate-in">
                CNPJ Receita Federal
              </h1>
              <p class="text-sm text-muted-foreground">
                Consulta moderna e eficiente de empresas
              </p>
            </div>
          </div>

          <!-- Dark Mode Toggle -->
          <button
            @click="toggleDarkMode"
            class="btn-modern-ghost flex items-center gap-2"
          >
            <Sun v-if="colorMode === 'dark'" class="h-5 w-5" />
            <Moon v-else class="h-5 w-5" />
          </button>
        </div>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8 space-y-8">
      <!-- Input Method Selection -->
      <div class="glass-card p-6 animate-in">
        <div class="flex items-center gap-3 mb-6">
          <FileSpreadsheet class="h-5 w-5 text-primary" />
          <h2 class="section-title">Método de Entrada</h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button
            @click="inputMethod = 'manual'"
            :class="cn(
              'relative overflow-hidden rounded-xl border-2 p-6 text-left transition-all duration-200',
              inputMethod === 'manual'
                ? 'border-primary bg-primary/10 shadow-lg shadow-primary/20'
                : 'border-border hover:border-primary/50 hover:bg-accent'
            )"
          >
            <div class="flex items-start gap-4">
              <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/20">
                <Edit3 class="h-5 w-5 text-primary" />
              </div>
              <div>
                <h3 class="font-semibold mb-1">Entrada Manual</h3>
                <p class="text-sm text-muted-foreground">
                  Digite os CNPJs diretamente no campo de texto
                </p>
              </div>
            </div>
          </button>

          <button
            @click="inputMethod = 'file'"
            :class="cn(
              'relative overflow-hidden rounded-xl border-2 p-6 text-left transition-all duration-200',
              inputMethod === 'file'
                ? 'border-primary bg-primary/10 shadow-lg shadow-primary/20'
                : 'border-border hover:border-primary/50 hover:bg-accent'
            )"
          >
            <div class="flex items-start gap-4">
              <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/20">
                <Upload class="h-5 w-5 text-primary" />
              </div>
              <div>
                <h3 class="font-semibold mb-1">Upload de Planilha</h3>
                <p class="text-sm text-muted-foreground">
                  Faça upload de arquivo Excel com CNPJs
                </p>
              </div>
            </div>
          </button>
        </div>

        <!-- Manual Input -->
        <div v-if="inputMethod === 'manual'" class="mt-6 space-y-3 animate-in">
          <label class="text-sm font-medium">
            Digite os CNPJs (um por linha ou separados por vírgula):
          </label>
          <textarea
            v-model="cnpjInput"
            class="textarea-modern"
            rows="6"
            placeholder="01.761.981/0001-52&#10;09.376.370/0001-00&#10;04219324000176"
          ></textarea>
          <p class="text-xs text-muted-foreground flex items-center gap-2">
            <Info class="h-3 w-3" />
            Formatos aceitos: 14 dígitos com ou sem formatação, ou 8 dígitos (CNPJ básico)
          </p>
        </div>

        <!-- File Upload -->
        <div v-else class="mt-6 space-y-4 animate-in">
          <label
            class="flex flex-col items-center justify-center w-full h-32 border-2 border-dashed border-border rounded-xl cursor-pointer hover:border-primary/50 hover:bg-accent/50 transition-all group"
          >
            <div class="flex flex-col items-center justify-center pt-5 pb-6">
              <Upload class="h-8 w-8 mb-2 text-muted-foreground group-hover:text-primary transition-colors" />
              <p class="text-sm text-muted-foreground">
                <span class="font-semibold">Clique para fazer upload</span> ou arraste o arquivo
              </p>
              <p class="text-xs text-muted-foreground mt-1">.xlsx ou .xls</p>
            </div>
            <input
              type="file"
              @change="handleFileUpload"
              accept=".xlsx,.xls"
              class="hidden"
            />
          </label>

          <div v-if="uploadedFile" class="modern-card border-green-500/50 bg-green-500/10 animate-in">
            <div class="flex items-start gap-3">
              <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-green-500/20">
                <CheckCircle2 class="h-5 w-5 text-green-600 dark:text-green-400" />
              </div>
              <div class="flex-1">
                <p class="font-semibold text-green-700 dark:text-green-400">
                  {{ uploadedFile.filename }}
                </p>
                <p class="text-sm text-muted-foreground mt-1">
                  {{ uploadedFile.total_rows }} linhas · Coluna: {{ uploadedFile.cnpj_column }}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Query Method Selection -->
      <div class="glass-card p-6 animate-in">
        <div class="flex items-center gap-3 mb-6">
          <Zap class="h-5 w-5 text-primary" />
          <h2 class="section-title">Método de Consulta</h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <label
            :class="cn(
              'relative cursor-pointer overflow-hidden rounded-xl border-2 p-6 transition-all duration-200',
              queryMethod === 'batch'
                ? 'border-primary bg-primary/10 shadow-lg shadow-primary/20'
                : 'border-border hover:border-primary/50 hover:bg-accent'
            )"
          >
            <input
              type="radio"
              value="batch"
              v-model="queryMethod"
              class="sr-only"
            />
            <div class="flex items-start gap-4">
              <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/20">
                <Zap class="h-5 w-5 text-primary" />
              </div>
              <div class="flex-1">
                <div class="flex items-center gap-2 mb-1">
                  <h3 class="font-semibold">Batch Query</h3>
                  <span class="px-2 py-0.5 text-xs font-semibold rounded-full bg-green-500/20 text-green-600 dark:text-green-400 border border-green-500/30">
                    Recomendado
                  </span>
                </div>
                <p class="text-sm text-muted-foreground">
                  Consulta todos os CNPJs em uma única query. Até 100x mais rápido!
                </p>
              </div>
            </div>
          </label>

          <label
            :class="cn(
              'relative cursor-pointer overflow-hidden rounded-xl border-2 p-6 transition-all duration-200',
              queryMethod === 'individual'
                ? 'border-primary bg-primary/10 shadow-lg shadow-primary/20'
                : 'border-border hover:border-primary/50 hover:bg-accent'
            )"
          >
            <input
              type="radio"
              value="individual"
              v-model="queryMethod"
              class="sr-only"
            />
            <div class="flex items-start gap-4">
              <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-secondary/20">
                <Clock class="h-5 w-5 text-secondary-foreground" />
              </div>
              <div class="flex-1">
                <h3 class="font-semibold mb-1">Consulta Individual</h3>
                <p class="text-sm text-muted-foreground">
                  Consulta um CNPJ por vez. Use para debugging ou pequenos volumes.
                </p>
              </div>
            </div>
          </label>
        </div>
      </div>

      <!-- Field Selection -->
      <FieldSelector v-model="selectedFields" />

      <!-- Action Button -->
      <div class="flex justify-center animate-in">
        <button
          @click="executeQuery"
          :disabled="loading"
          class="btn-modern-primary gap-2 px-8 py-4 text-base"
        >
          <Search v-if="!loading" class="h-5 w-5" />
          <Loader2 v-else class="h-5 w-5 animate-spin" />
          <span v-if="loading">Processando Consulta...</span>
          <span v-else>Consultar CNPJs</span>
        </button>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="glass-card p-12 text-center animate-in">
        <div class="flex flex-col items-center gap-4">
          <div class="loading-spinner"></div>
          <div>
            <p class="font-semibold">Processando sua consulta...</p>
            <p class="text-sm text-muted-foreground mt-1">
              Método: {{ queryMethod === 'batch' ? 'Batch Query (Rápido)' : 'Consulta Individual' }}
            </p>
          </div>
        </div>
      </div>

      <!-- Results -->
      <ResultsTable
        v-if="results && !loading"
        :results="results.results"
        :summary="results"
      />
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import {
  Database,
  Sun,
  Moon,
  FileSpreadsheet,
  Edit3,
  Upload,
  Info,
  CheckCircle2,
  Zap,
  Clock,
  Search,
  Loader2,
} from 'lucide-vue-next'
import { cn } from '~/lib/utils'

const { querySingleCNPJ, queryBatchCNPJs, uploadFile, processFile } = useReceitaApi()
const colorMode = useColorMode()

// State
const inputMethod = ref<'manual' | 'file'>('manual')
const cnpjInput = ref('')
const uploadedFile = ref<any>(null)
const queryMethod = ref<'batch' | 'individual'>('batch')
const selectedFields = ref<string[]>([])
const loading = ref(false)
const results = ref<any>(null)

// Toggle dark mode
const toggleDarkMode = () => {
  colorMode.preference = colorMode.value === 'dark' ? 'light' : 'dark'
}

// Handle file upload
const handleFileUpload = async (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return

  loading.value = true
  try {
    uploadedFile.value = await uploadFile(file)
  } catch (error) {
    console.error('Error uploading file:', error)
    alert('Erro ao fazer upload do arquivo. Verifique o formato e tente novamente.')
  } finally {
    loading.value = false
  }
}

// Execute query
const executeQuery = async () => {
  results.value = null
  loading.value = true

  try {
    if (inputMethod.value === 'manual') {
      // Parse manual input
      const cnpjs = cnpjInput.value
        .split(/[\n,]+/)
        .map(c => c.trim())
        .filter(c => c.length > 0)

      if (cnpjs.length === 0) {
        alert('Por favor, digite pelo menos um CNPJ.')
        loading.value = false
        return
      }

      if (cnpjs.length === 1) {
        // Single CNPJ
        const result = await querySingleCNPJ(cnpjs[0], selectedFields.value)
        results.value = {
          total: 1,
          successful: result.status === 'Encontrado' ? 1 : 0,
          failed: result.status === 'Encontrado' ? 0 : 1,
          results: [result]
        }
      } else {
        // Multiple CNPJs
        results.value = await queryBatchCNPJs(cnpjs, selectedFields.value, queryMethod.value)
      }
    } else {
      // File input
      if (!uploadedFile.value) {
        alert('Por favor, faça upload de um arquivo primeiro.')
        loading.value = false
        return
      }

      results.value = await processFile(
        uploadedFile.value.filename,
        selectedFields.value,
        queryMethod.value
      )
    }
  } catch (error) {
    console.error('Error executing query:', error)
    alert('Erro ao executar consulta. Verifique sua conexão e tente novamente.')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* Component-specific animations */
.animate-in {
  animation: fade-in 0.5s ease-out;
}
</style>
