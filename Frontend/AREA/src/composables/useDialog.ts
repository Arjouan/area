import { ref } from 'vue'

interface DialogOptions {
  title?: string
  message: string
  type?: 'confirm' | 'alert' | 'error' | 'success'
  confirmText?: string
  cancelText?: string
}

interface DialogState extends DialogOptions {
  show: boolean
  resolve?: (value: boolean) => void
}

const dialogState = ref<DialogState>({
  show: false,
  message: '',
  type: 'confirm'
})

export function useDialog() {
  function showDialog(options: DialogOptions): Promise<boolean> {
    return new Promise((resolve) => {
      dialogState.value = {
        ...options,
        show: true,
        resolve
      }
    })
  }

  function confirm(message: string, title = 'Confirm'): Promise<boolean> {
    return showDialog({
      message,
      title,
      type: 'confirm',
      confirmText: 'Yes',
      cancelText: 'No'
    })
  }

  function alert(message: string, title = 'Notice'): Promise<boolean> {
    return showDialog({
      message,
      title,
      type: 'alert',
      confirmText: 'OK'
    })
  }

  function success(message: string, title = 'Success'): Promise<boolean> {
    return showDialog({
      message,
      title,
      type: 'success',
      confirmText: 'OK'
    })
  }

  function error(message: string, title = 'Error'): Promise<boolean> {
    return showDialog({
      message,
      title,
      type: 'error',
      confirmText: 'OK'
    })
  }

  function handleConfirm() {
    if (dialogState.value.resolve) {
      dialogState.value.resolve(true)
    }
    dialogState.value.show = false
  }

  function handleCancel() {
    if (dialogState.value.resolve) {
      dialogState.value.resolve(false)
    }
    dialogState.value.show = false
  }

  return {
    dialogState,
    confirm,
    alert,
    success,
    error,
    handleConfirm,
    handleCancel
  }
}
