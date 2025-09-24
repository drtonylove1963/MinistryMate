import { create } from 'zustand'
import { devtools } from 'zustand/middleware'
import { Church, ChurchBranding, ChurchSettings, UserRole } from '@/types/church'

interface TenantState {
  // State
  church: Church | null
  branding: ChurchBranding | null
  settings: ChurchSettings | null
  loading: boolean
  error: string | null

  // Actions
  setChurch: (church: Church) => void
  setBranding: (branding: ChurchBranding) => void
  setSettings: (settings: ChurchSettings) => void
  setLoading: (loading: boolean) => void
  setError: (error: string) => void
  clearError: () => void
  clearTenant: () => void
  updateChurch: (churchData: Partial<Church>) => void
}

const defaultBranding: ChurchBranding = {
  primary_color: '#2563eb',
  secondary_color: '#7c3aed',
  accent_color: '#06b6d4',
  font_family: 'Inter, sans-serif',
}

const defaultSettings: ChurchSettings = {
  timezone: 'UTC',
  currency: 'USD',
  language: 'en',
  date_format: 'MM/DD/YYYY',
  enable_online_giving: true,
  enable_member_portal: true,
  enable_check_in: false,
  default_role: UserRole.MEMBER,
  require_email_verification: true,
  enable_two_factor: false,
  session_timeout: 3600,
  custom_settings: {},
}

export const useTenantStore = create<TenantState>()(
  devtools(
    (set, get) => ({
      // Initial state
      church: null,
      branding: defaultBranding,
      settings: defaultSettings,
      loading: false,
      error: null,

      // Actions
      setChurch: (church: Church) => set({ church }),

      setBranding: (branding: ChurchBranding) => {
        const currentBranding = get().branding || defaultBranding
        set({ branding: { ...currentBranding, ...branding } })
      },

      setSettings: (settings: ChurchSettings) => {
        const currentSettings = get().settings || defaultSettings
        set({ settings: { ...currentSettings, ...settings } })
      },

      setLoading: (loading: boolean) => set({ loading }),

      setError: (error: string) => set({ error }),

      clearError: () => set({ error: null }),

      clearTenant: () => {
        set({
          church: null,
          branding: defaultBranding,
          settings: defaultSettings,
          loading: false,
          error: null,
        })
      },

      updateChurch: (churchData: Partial<Church>) => {
        const currentChurch = get().church
        if (currentChurch) {
          set({
            church: { ...currentChurch, ...churchData }
          })
        }
      },
    }),
    {
      name: 'tenant-store',
    }
  )
)