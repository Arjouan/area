<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const serviceId = computed(() => route.params.id as string)
</script>

<template>
  <div class="service-detail">
    <header>
      <h1 class="page-title">Service blueprint</h1>
      <p class="page-subtitle">Configure actions and reactions for {{ serviceId }}.</p>
    </header>

    <section class="grid grid-2">
      <article class="card">
        <h2 class="section-heading">Actions</h2>
        <ul>
          <li>Placeholder for actions streamed from backend</li>
          <li>Expose description, parameters, and throttling info</li>
        </ul>
      </article>
      <article class="card">
        <h2 class="section-heading">Reactions</h2>
        <ul>
          <li>Placeholder for reactions to configure</li>
          <li>Provide test harness to validate credentials</li>
        </ul>
      </article>
    </section>
  </div>
</template>

<style scoped>
.service-detail {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

ul {
  margin: 0;
  padding-left: 1.25rem;
  display: grid;
  gap: 0.5rem;
}
</style>
