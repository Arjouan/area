<script setup lang="ts">
import { reactive, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = reactive({
  username: '',
  email: '',
  password: '',
  agree: false,
})

const isSubmitting = ref(false)
const errorMessage = ref('')

async function submit() {
  if (isSubmitting.value) return
  
  isSubmitting.value = true
  errorMessage.value = ''
  
  try {
    await authStore.register({
      username: form.username,
      email: form.email,
      password: form.password
    })

    router.push({ name: 'dashboard' })
  } catch (error: any) {
    errorMessage.value = error.message || 'Registration failed. Please try again.'
  } finally {
    isSubmitting.value = false
  }
}

onMounted(() => {
  authStore.clearError()
})
</script>

<template>
  <div class="auth-view">
    <header>
      <h1>Create your workspace</h1>
      <p>Set up your AREA account in a minute.</p>
    </header>

    <form @submit.prevent="submit">
      <div v-if="errorMessage" class="error-message">
        {{ errorMessage }}
      </div>
      
      <label>
        <span>Username</span>
        <input 
          v-model="form.username" 
          type="text" 
          autocomplete="username" 
          required 
          :disabled="isSubmitting"
        />
      </label>
      <label>
        <span>Email</span>
        <input 
          v-model="form.email" 
          type="email" 
          autocomplete="email" 
          required 
          :disabled="isSubmitting"
        />
      </label>
      <label>
        <span>Password</span>
        <input 
          v-model="form.password" 
          type="password" 
          autocomplete="new-password" 
          minlength="8" 
          required 
          :disabled="isSubmitting"
        />
      </label>
      <label class="terms">
        <input v-model="form.agree" type="checkbox" required :disabled="isSubmitting" />
        I agree to the acceptable use policy.
      </label>
      <button type="submit" class="primary-button" :disabled="isSubmitting">
        {{ isSubmitting ? 'Creating account...' : 'Sign up' }}
      </button>
    </form>

    <p class="hint">
      Already registered?
      <router-link to="/login">Sign in</router-link>
    </p>
  </div>
</template>

<style scoped>
.auth-view {
  display: grid;
  gap: 1.5rem;
  color: #f8fafc;
}

.auth-view header h1 {
  font-size: 1.75rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
  color: #f8fafc;
}

.auth-view header p {
  color: #cbd5e1;
  opacity: 0.9;
}

form {
  display: grid;
  gap: 1rem;
}

label span {
  display: block;
  font-weight: 600;
  margin-bottom: 0.35rem;
  color: #e2e8f0;
}

input[type='text'],
input[type='email'],
input[type='password'] {
  width: 100%;
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  font: inherit;
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

input[type='text']:focus,
input[type='email']:focus,
input[type='password']:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.15);
  box-shadow: 0 0 0 3px rgba(255, 215, 0, 0.1);
}

input[type='text']::placeholder,
input[type='email']::placeholder,
input[type='password']::placeholder {
  color: rgba(203, 213, 225, 0.6);
}

.terms {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  font-size: 0.9rem;
  color: #cbd5e1;
}

.terms input[type='checkbox'] {
  width: auto;
  margin: 0;
  margin-top: 0.1rem;
}

.primary-button {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  border: none;
  border-radius: 0.75rem;
  padding: 0.9rem 1.5rem;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
}

.primary-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(255, 215, 0, 0.4);
  background: linear-gradient(135deg, #ffed4e 0%, #ff8a80 100%);
}

.hint {
  text-align: center;
  font-size: 0.95rem;
  color: #cbd5e1;
}

.hint a {
  color: #ffd700;
  text-decoration: none;
  font-weight: 600;
}

.hint a:hover {
  text-decoration: underline;
}

.primary-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.error-message {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  color: #fca5a5;
  padding: 0.75rem 1rem;
  border-radius: 0.5rem;
  font-size: 0.9rem;
  margin-bottom: 1rem;
}

input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (prefers-contrast: high) {
  input[type='text'],
  input[type='email'],
  input[type='password'] {
    background: #000000;
    border: 2px solid #ffffff;
    color: #ffffff;
  }
  
  .primary-button {
    background: #ffff00;
    color: #000000;
    border: 2px solid #ffffff;
  }
}

input[type='text']:focus-visible,
input[type='email']:focus-visible,
input[type='password']:focus-visible,
.primary-button:focus-visible {
  outline: 3px solid #ffd700;
  outline-offset: 2px;
}
</style>
