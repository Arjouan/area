import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '@/services/api'
import type { Area } from '@/types'

export interface AreaDisplay extends Area {
  status?: 'active' | 'paused' | 'inactive'
  created_at?: string
  updated_at?: string
  last_run?: string
  run_count?: number
  success_rate?: number
}

export interface AreaCreateData {
  action: string
  action_config: Record<string, any>
  reaction: string
  reaction_config: Record<string, any>
}


export const useAreasStore = defineStore('areas', () => {
  // State
  const areas = ref<AreaDisplay[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  // Getters
  const activeAreas = computed(() => areas.value.filter(a => a.status === 'active'))
  const pausedAreas = computed(() => areas.value.filter(a => a.status === 'paused'))
  const totalRuns = computed(() => areas.value.reduce((sum, a) => sum + (a.run_count || 0), 0))
  const averageSuccessRate = computed(() => {
    if (areas.value.length === 0) return 0
    return Math.round(areas.value.reduce((sum, a) => sum + (a.success_rate || 0), 0) / areas.value.length)
  })

  function convertToDisplayArea(backendArea: Area, metadata?: Partial<AreaDisplay>): AreaDisplay {
    const actionLabel = backendArea.action.replace('/', ' → ')
    const reactionLabel = backendArea.reaction.replace('/', ' → ')

    return {
      ...backendArea,
      status: metadata?.status || 'active',
      created_at: metadata?.created_at,
      updated_at: metadata?.updated_at,
      last_run: metadata?.last_run,
      run_count: metadata?.run_count || 0,
      success_rate: metadata?.success_rate || 100
    }
  }

  async function fetchAreas(): Promise<void> {
    loading.value = true
    error.value = null

    try {
      const fetchedAreas = await api.areas.getAreas()
      areas.value = fetchedAreas.map(area => convertToDisplayArea(area))
    } catch (err: any) {
      error.value = err.message || 'Failed to fetch areas'
      console.error('Fetch areas failed:', err)
    } finally {
      loading.value = false
    }
  }

  async function fetchArea(areaId: number): Promise<AreaDisplay> {
    loading.value = true
    error.value = null

    try {
      const area = await api.areas.getArea(areaId)
      const displayArea = convertToDisplayArea(area)
      
      const index = areas.value.findIndex(a => a.id === areaId)
      if (index !== -1) {
        areas.value[index] = displayArea
      } else {
        areas.value.push(displayArea)
      }
      
      return displayArea
    } catch (err: any) {
      error.value = err.message || 'Failed to fetch area'
      console.error('Fetch area failed:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function createArea(areaData: AreaCreateData): Promise<AreaDisplay> {
    loading.value = true
    error.value = null

    try {
      const backendAreaData: Omit<Area, 'id' | 'user_id'> = {
        action: areaData.action,
        action_config: areaData.action_config,
        reaction: areaData.reaction,
        reaction_config: areaData.reaction_config
      }

      const newBackendArea = await api.areas.createArea(backendAreaData)

      const newDisplayArea = convertToDisplayArea(newBackendArea, {
        status: 'active',
        created_at: new Date().toISOString(),
        run_count: 0,
        success_rate: 100
      })

      areas.value.push(newDisplayArea)
      return newDisplayArea
    } catch (err: any) {
      error.value = err.message || 'Failed to create area'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function updateArea(areaId: number, areaData: Partial<AreaDisplay>): Promise<void> {
    loading.value = true
    error.value = null

    try {
      const backendFields: Partial<Omit<Area, 'id' | 'user_id'>> = {}
      
      if (areaData.action !== undefined) backendFields.action = areaData.action
      if (areaData.action_config !== undefined) backendFields.action_config = areaData.action_config
      if (areaData.reaction !== undefined) backendFields.reaction = areaData.reaction
      if (areaData.reaction_config !== undefined) backendFields.reaction_config = areaData.reaction_config
      
      if (Object.keys(backendFields).length > 0) {
        await api.areas.updateArea(areaId, backendFields)
      }

      const index = areas.value.findIndex(a => a.id === areaId)
      if (index !== -1) {
        areas.value[index] = { ...areas.value[index], ...areaData }
      }
    } catch (err: any) {
      error.value = err.message || 'Failed to update area'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function deleteArea(areaId: number): Promise<void> {
    loading.value = true
    error.value = null

    try {
      await api.areas.deleteArea(areaId)
      areas.value = areas.value.filter(a => a.id !== areaId)
    } catch (err: any) {
      error.value = err.message || 'Failed to delete area'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function toggleAreaStatus(areaId: number): Promise<void> {
    const area = areas.value.find(a => a.id === areaId)
    if (!area) return

    const newStatus = area.status === 'active' ? 'paused' : 'active'
    await updateArea(areaId, { status: newStatus })
  }

  function getAreaById(areaId: number): AreaDisplay | undefined {
    return areas.value.find(a => a.id === areaId)
  }

  function clearError(): void {
    error.value = null
  }

  return {
    areas,
    loading,
    error,
    activeAreas,
    pausedAreas,
    totalRuns,
    averageSuccessRate,
    fetchAreas,
    fetchArea,
    createArea,
    updateArea,
    deleteArea,
    toggleAreaStatus,
    getAreaById,
    clearError
  }
})
