<template>
  <div class="auth-layout">
    <header class="auth-header" role="banner">
      <router-link to="/" class="auth-brand">
        <span class="auth-brand__monogram">AR</span>
        <span class="auth-brand__label">AREA</span>
      </router-link>
      <router-link class="auth-back" to="/welcome">Explore platform</router-link>
    </header>

    <main id="main-content" class="auth-main" role="main">
      <div class="auth-card card">
        <router-view />
      </div>
    </main>
  </div>
</template>

<style scoped>
.auth-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
}

.auth-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: clamp(1rem, 4vw, 2.5rem);
}

.auth-brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-weight: 600;
  color: #f8fafc;
  text-decoration: none;
}

.auth-brand__monogram {
  width: 2.25rem;
  height: 2.25rem;
  display: grid;
  place-items: center;
  border-radius: 0.75rem;
  background: linear-gradient(135deg, #ffd700, #ff6b6b);
  color: #1a202c;
  font-weight: 700;
}

.auth-back {
  padding: 0.6rem 1rem;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  font-size: 0.9rem;
  color: #cbd5e1;
  text-decoration: none;
  transition: all 0.3s ease;
}

.auth-back:hover {
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
}

.auth-main {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: clamp(1rem, 4vw, 4rem);
}

.auth-card {
  width: min(100%, 420px);
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1rem;
  padding: 1.5rem;
  box-shadow: 0 25px 80px rgba(0, 0, 0, 0.3);
}
</style>
