<template>
  <div class="min-h-screen">
    <NuxtPage />
  </div>
</template>

<script setup>
// Global app configuration
useHead({
  htmlAttrs: {
    class: 'dark' // Default to dark mode
  }
})
</script>
