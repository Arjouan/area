<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const email = computed(() => route.query.email ?? 'your email')
</script>

<template>
  <div class="auth-view">
    <header>
      <h1>Confirm your account</h1>
      <p>We sent a verification link to <strong>{{ email }}</strong>.</p>
    </header>

    <section class="card">
      <ol class="steps">
        <li>Check your inbox and open the confirmation email.</li>
        <li>Click “Activate account” to validate your address.</li>
        <li>Return here and sign in to start building automations.</li>
      </ol>
      <button type="button" class="ghost">Resend email</button>
    </section>

    <p class="hint">
      All set?
      <router-link to="/login">Go to login</router-link>
    </p>
  </div>
</template>

<style scoped>
.auth-view {
  display: grid;
  gap: 1.5rem;
}

.steps {
  display: grid;
  gap: 0.75rem;
  padding-left: 1.25rem;
}

.steps li {
  line-height: 1.5;
}

.hint {
  text-align: center;
  font-size: 0.95rem;
}

.ghost {
  border: 1px solid var(--color-border);
  background: transparent;
  padding: 0.75rem 1.2rem;
  border-radius: 0.85rem;
  font-weight: 500;
}
</style>
