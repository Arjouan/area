<template>
  <section id="main-content" class="not-found" role="alert">
    <h1 class="page-title">Lost in automation space</h1>
    <p class="page-subtitle">The page you’re looking for doesn’t exist yet.</p>
    <router-link to="/" class="primary-button">Back to dashboard</router-link>
  </section>
</template>

<style scoped>
.not-found {
  display: grid;
  justify-items: center;
  gap: 1rem;
  padding: 3rem 0;
  text-align: center;
}
</style>
