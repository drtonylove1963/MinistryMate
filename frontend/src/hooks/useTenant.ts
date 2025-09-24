import { useQuery } from '@tanstack/react-query'
import { useTenantStore } from '@/store/tenantStore'
import { useAuthStore } from '@/store/authStore'
import { tenantManager } from '@/lib/tenant'


export const useTenant = () => {
  const {
    church,
    branding,
    settings,
    loading,
    error,
    setChurch,
    setBranding,
    setSettings,
    setLoading,
    setError,
    clearTenant,
  } = useTenantStore()

  // Initialize tenant query - only when user might be authenticated
  const { isAuthenticated } = useAuthStore()
  const { data: tenantData, isLoading: isInitializing } = useQuery({
    queryKey: ['tenant'],
    queryFn: async () => {
      setLoading(true)
      try {
        const tenant = await tenantManager.initializeTenant()
        if (tenant) {
          setChurch(tenant.church)
          setBranding(tenant.branding)
          setSettings(tenant.settings)
          return tenant
        }
        return null
      } catch (error) {
        setError(error instanceof Error ? error.message : 'Failed to initialize tenant')
        return null
      } finally {
        setLoading(false)
      }
    },
    enabled: isAuthenticated && !church && !loading,
    retry: 1,
  })

  // Get church by subdomain query
  const useChurchBySubdomain = (subdomain: string) => {
    return useQuery({
      queryKey: ['church', 'by-subdomain', subdomain],
      queryFn: async () => {
        return await tenantManager.getChurchBySubdomain(subdomain)
      },
      enabled: !!subdomain,
    })
  }

  // Update settings mutation
  const updateSettings = async (newSettings: Partial<any>) => {
    try {
      const success = await tenantManager.updateSettings(newSettings)
      if (success) {
        setSettings({ 
          ...settings, 
          ...newSettings,
          timezone: newSettings.timezone || settings?.timezone || 'UTC',
          currency: newSettings.currency || settings?.currency || 'USD',
          language: newSettings.language || settings?.language || 'en',
          date_format: newSettings.date_format || settings?.date_format || 'MM/DD/YYYY'
        } as any)
        return true
      }
      return false
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Failed to update settings')
      return false
    }
  }

  // Update branding mutation
  const updateBranding = async (newBranding: Partial<any>) => {
    try {
      const success = await tenantManager.updateBranding(newBranding)
      if (success) {
        setBranding({ ...branding, ...newBranding })
        return true
      }
      return false
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Failed to update branding')
      return false
    }
  }

  // Utility functions
  const formatCurrency = (amount: number) => {
    return tenantManager.formatCurrency(amount)
  }

  const formatDate = (date: Date | string) => {
    return tenantManager.formatDate(date)
  }

  const getChurchUrl = () => {
    return tenantManager.getChurchUrl()
  }

  const isRegistrationEnabled = () => {
    return tenantManager.isRegistrationEnabled()
  }

  const clearCurrentTenant = () => {
    tenantManager.clearTenant()
    clearTenant()
  }

  return {
    // State
    church,
    branding,
    settings,
    loading: loading || isInitializing,
    error,
    tenantData,

    // Actions
    updateSettings,
    updateBranding,
    clearCurrentTenant,

    // Queries
    useChurchBySubdomain,

    // Utilities
    formatCurrency,
    formatDate,
    getChurchUrl,
    isRegistrationEnabled,

    // Derived state
    isAuthenticated: !!church,
    churchName: church?.name || '',
    churchSubdomain: church?.subdomain || '',
    churchId: church?.id || 0,
    primaryColor: branding?.primary_color || '#2563eb',
    secondaryColor: branding?.secondary_color || '#7c3aed',
    accentColor: branding?.accent_color || '#06b6d4',
    currency: settings?.currency || 'USD',
    timezone: settings?.timezone || 'UTC',
    language: settings?.language || 'en',
    dateFormat: settings?.date_format || 'MM/DD/YYYY',
    enableOnlineGiving: settings?.enable_online_giving ?? true,
    enableMemberPortal: settings?.enable_member_portal ?? true,
    enableCheckIn: settings?.enable_check_in ?? false,
    requireEmailVerification: settings?.require_email_verification ?? true,
    enableTwoFactor: settings?.enable_two_factor ?? false,
    sessionTimeout: settings?.session_timeout ?? 3600,
  }
}