/**
 * Composable for Receita Federal API interactions
 */

export const useReceitaApi = () => {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase

  /**
   * Fetch available fields
   */
  const getAvailableFields = async () => {
    try {
      const response = await $fetch(`${apiBase}/api/cnpj/fields`)
      return response
    } catch (error) {
      console.error('Error fetching available fields:', error)
      throw error
    }
  }

  /**
   * Query single CNPJ
   */
  const querySingleCNPJ = async (cnpj: string, fields: string[] = []) => {
    try {
      const response = await $fetch(`${apiBase}/api/cnpj/query`, {
        method: 'POST',
        body: {
          cnpj,
          fields
        }
      })
      return response
    } catch (error) {
      console.error('Error querying CNPJ:', error)
      throw error
    }
  }

  /**
   * Query batch CNPJs
   */
  const queryBatchCNPJs = async (
    cnpjs: string[],
    fields: string[] = [],
    method: 'batch' | 'individual' = 'batch'
  ) => {
    try {
      const response = await $fetch(`${apiBase}/api/cnpj/query-batch`, {
        method: 'POST',
        body: {
          cnpjs,
          fields,
          method
        }
      })
      return response
    } catch (error) {
      console.error('Error querying batch CNPJs:', error)
      throw error
    }
  }

  /**
   * Upload Excel file
   */
  const uploadFile = async (file: File) => {
    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await $fetch(`${apiBase}/api/cnpj/upload`, {
        method: 'POST',
        body: formData
      })
      return response
    } catch (error) {
      console.error('Error uploading file:', error)
      throw error
    }
  }

  /**
   * Process uploaded file
   */
  const processFile = async (
    filename: string,
    fields: string[] = [],
    method: 'batch' | 'individual' = 'batch'
  ) => {
    try {
      const response = await $fetch(`${apiBase}/api/cnpj/process-file`, {
        method: 'POST',
        body: {
          filename,
          fields,
          method
        }
      })
      return response
    } catch (error) {
      console.error('Error processing file:', error)
      throw error
    }
  }

  /**
   * Check API health
   */
  const checkHealth = async () => {
    try {
      const response = await $fetch(`${apiBase}/health`)
      return response
    } catch (error) {
      console.error('Error checking health:', error)
      throw error
    }
  }

  return {
    getAvailableFields,
    querySingleCNPJ,
    queryBatchCNPJs,
    uploadFile,
    processFile,
    checkHealth
  }
}
