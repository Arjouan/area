<script setup lang="ts">
import ConfirmModal from '@/components/ConfirmModal.vue'
import { useDialog } from '@/composables/useDialog'

const { dialogState, handleConfirm, handleCancel } = useDialog()
</script>

<template>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <router-view v-slot="{ Component }">
    <Suspense>
      <component :is="Component" />
    </Suspense>
  </router-view>
  
  <!-- Global Confirmation/Alert Modal -->
  <ConfirmModal
    :show="dialogState.show"
    :title="dialogState.title"
    :message="dialogState.message"
    :type="dialogState.type"
    :confirm-text="dialogState.confirmText"
    :cancel-text="dialogState.cancelText"
    @confirm="handleConfirm"
    @cancel="handleCancel"
  />
</template>
