<template>
  <section class="landing">
    <div class="landing__intro">
      <h1>Build powerful automations without the glue work</h1>
      <p>
        The AREA platform lets you connect actions and reactions across your SaaS stack. Prototype fast, deploy
        safely, and keep humans in the loop.
      </p>
      <div class="landing__cta">
        <router-link to="/register" class="primary-button">Create account</router-link>
        <router-link to="/login" class="ghost">Sign in</router-link>
      </div>
    </div>

    <aside class="landing__panel" aria-label="Highlights">
      <div class="card">
        <h2>What you can do</h2>
        <ul>
          <li>Subscribe to ready-made actions and reactions</li>
          <li>Create custom automations with the builder</li>
          <li>Monitor execution health and retry hooks</li>
          <li>Manage workspace members and access</li>
        </ul>
      </div>
    </aside>
  </section>
</template>

<style scoped>
.landing {
  display: grid;
  gap: 3rem;
  align-items: center;
  padding: 3rem 0;
}

.landing__intro {
  display: grid;
  gap: 1.5rem;
}

.landing__intro h1 {
  font-size: clamp(2.5rem, 6vw, 3.75rem);
  line-height: 1.1;
}

.landing__intro p {
  font-size: 1.1rem;
  opacity: 0.8;
  max-width: 40ch;
}

.landing__cta {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.landing__panel .card ul {
  margin: 0;
  padding-left: 1.25rem;
  display: grid;
  gap: 0.75rem;
}

.ghost {
  border: 1px solid var(--color-border);
  padding: 0.75rem 1.2rem;
  border-radius: 0.85rem;
  font-weight: 500;
}

@media (min-width: 960px) {
  .landing {
    grid-template-columns: 1.4fr 1fr;
  }
}
</style>
