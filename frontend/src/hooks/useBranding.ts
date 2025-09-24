import { useEffect, useState, useCallback } from 'react'
import { useTenantStore } from '@/store/tenantStore'
import { tenantManager } from '@/lib/tenant'

export const useBranding = () => {
  const { branding, church, settings } = useTenantStore()
  const [isBrandingApplied, setIsBrandingApplied] = useState(false)

  useEffect(() => {
    const applyBranding = async () => {
      if (branding && church) {
        try {
          // Apply comprehensive branding through tenant manager
          await tenantManager.initializeTenant()
          setIsBrandingApplied(true)
        } catch (error) {
          console.error('Failed to apply branding:', error)
        }
      }
    }

    applyBranding()
  }, [branding, church])

  // Listen for branding change events
  useEffect(() => {
    const handleBrandingChange = (event: CustomEvent) => {
      console.log('Branding change event received:', event.detail)
      setIsBrandingApplied(true)
    }

    window.addEventListener('churchBrandingApplied', handleBrandingChange as EventListener)

    return () => {
      window.removeEventListener('churchBrandingApplied', handleBrandingChange as EventListener)
    }
  }, [])

  const resetBranding = useCallback(() => {
    tenantManager.clearTenant()
    setIsBrandingApplied(false)
  }, [])

  // Enhanced utility functions for color manipulation
  const getColorVariants = useCallback((baseColor: string) => {
    return {
      lighter: tenantManager['lightenColor'](baseColor, 40),
      light: tenantManager['lightenColor'](baseColor, 20),
      base: baseColor,
      dark: tenantManager['darkenColor'](baseColor, 20),
      darker: tenantManager['darkenColor'](baseColor, 40),
      alpha: tenantManager['hexToRgba'](baseColor, 0.1),
      alphaDark: tenantManager['hexToRgba'](baseColor, 0.2),
    }
  }, [])

  const getContrastColor = useCallback((hexColor: string) => {
    // Convert hex to RGB
    const r = parseInt(hexColor.slice(1, 3), 16)
    const g = parseInt(hexColor.slice(3, 5), 16)
    const b = parseInt(hexColor.slice(5, 7), 16)

    // Calculate luminance
    const luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255

    // Return black or white based on luminance
    return luminance > 0.5 ? '#000000' : '#ffffff'
  }, [])

  const generateColorPalette = useCallback(() => {
    if (!branding) return null

    return {
      primary: getColorVariants(branding.primary_color || '#2563eb'),
      secondary: getColorVariants(branding.secondary_color || '#7c3aed'),
      accent: getColorVariants(branding.accent_color || '#06b6d4'),
      primaryContrast: getContrastColor(branding.primary_color || '#2563eb'),
      secondaryContrast: getContrastColor(branding.secondary_color || '#7c3aed'),
      accentContrast: getContrastColor(branding.accent_color || '#06b6d4'),
    }
  }, [branding, getColorVariants, getContrastColor])

  // Get church-specific formatting functions
  const formatCurrency = useCallback((amount: number) => {
    return tenantManager.formatCurrency(amount)
  }, [])

  const formatDate = useCallback((date: Date | string) => {
    return tenantManager.formatDate(date)
  }, [])

  // Get cache statistics for debugging
  const getCacheStats = useCallback(() => {
    return tenantManager.getCacheStats()
  }, [])

  // Clear tenant cache
  const clearCache = useCallback((churchId: number, type: 'branding' | 'settings' | 'both' = 'both') => {
    tenantManager.clearCache(churchId, type)
  }, [])

  // Refresh branding data
  const refreshBranding = useCallback(async () => {
    if (church) {
      clearCache(church.id, 'branding')
      // The tenant store should handle refetching
    }
  }, [church, clearCache])

  return {
    branding,
    church,
    settings,
    isBrandingApplied,
    resetBranding,
    getColorVariants,
    getContrastColor,
    generateColorPalette,
    formatCurrency,
    formatDate,
    getCacheStats,
    clearCache,
    refreshBranding,
  }
}

export default useBranding