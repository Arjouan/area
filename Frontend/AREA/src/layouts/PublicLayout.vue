<template>
  <div class="public-layout">
    <header class="public-header">
      <router-link to="/" class="brand">
        <span class="brand__dot" aria-hidden="true"></span>
        AREA Platform
      </router-link>
      <nav aria-label="Public navigation">
        <router-link to="/welcome">Overview</router-link>
        <router-link to="/login">Sign in</router-link>
        <router-link to="/register">Get started</router-link>
      </nav>
    </header>
    <main id="main-content" class="public-main" role="main">
      <router-view />
    </main>
    <footer class="public-footer">
      <p>© {{ new Date().getFullYear() }} AREA Automation Platform.</p>
    </footer>
  </div>
</template>

<style scoped>
.public-layout {
  min-height: 100vh;
  display: grid;
  grid-template-rows: auto 1fr auto;
}

.public-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: clamp(1rem, 4vw, 2.5rem);
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 700;
  color: inherit;
}

.brand__dot {
  width: 0.8rem;
  height: 0.8rem;
  border-radius: 50%;
  background: linear-gradient(135deg, #2563eb, #9333ea);
}

nav {
  display: flex;
  gap: 1rem;
}

.public-main {
  padding: clamp(1.5rem, 5vw, 4rem);
}

.public-footer {
  padding: clamp(1rem, 4vw, 2rem);
  font-size: 0.9rem;
  color: rgba(15, 23, 42, 0.55);
}
</style>
