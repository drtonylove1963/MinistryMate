import { Church, ChurchBranding, ChurchSettings } from '@/types/church'
import { api } from './api'
import { UserRole } from '@/types/church'

export interface TenantInfo {
  church: Church
  branding: ChurchBranding
  settings: ChurchSettings
}

// Note: ChurchBranding and ChurchSettings types are imported from @/types/church

class TenantManager {
  private currentTenant: TenantInfo | null = null
  private loading = false
  private brandingCache = new Map<string, { branding: ChurchBranding; expires: number }>()
  private settingsCache = new Map<string, { settings: ChurchSettings; expires: number }>()
  private readonly CACHE_TTL = 5 * 60 * 1000 // 5 minutes

  // Extract subdomain from current URL
  getSubdomain(): string | null {
    const hostname = window.location.hostname
    const parts = hostname.split('.')

    // Check if we have a subdomain (not localhost or IP)
    if (parts.length > 2 && !this.isIpAddress(hostname)) {
      return parts[0]
    }

    // For development, check environment variable
    if (import.meta.env.DEV && import.meta.env.VITE_DEFAULT_CHURCH_SUBDOMAIN) {
      return import.meta.env.VITE_DEFAULT_CHURCH_SUBDOMAIN
    }

    return null
  }

  // Check if hostname is an IP address
  private isIpAddress(hostname: string): boolean {
    const ipRegex = /^(\d{1,3}\.){3}\d{1,3}$/
    return ipRegex.test(hostname)
  }

  // Get church by subdomain
  async getChurchBySubdomain(subdomain: string): Promise<Church | null> {
    try {
      const response = await api.get<{ church: Church }>(`/churches/by-subdomain/${subdomain}`)
      return response.success ? response.data.church : null
    } catch (error) {
      console.error('Failed to fetch church by subdomain:', error)
      return null
    }
  }

  // Fetch church branding from server with caching
  async fetchChurchBranding(churchId: number): Promise<ChurchBranding | null> {
    try {
      // Check cache first
      const cacheKey = `church-${churchId}-branding`
      const cached = this.brandingCache.get(cacheKey)
      if (cached && Date.now() < cached.expires) {
        return cached.branding
      }

      const response = await api.get<{ branding: ChurchBranding }>(`/churches/${churchId}/branding`)
      if (response.success && response.data.branding) {
        // Cache the result
        this.brandingCache.set(cacheKey, {
          branding: response.data.branding,
          expires: Date.now() + this.CACHE_TTL
        })
        return response.data.branding
      }
      return null
    } catch (error) {
      console.error('Failed to fetch church branding:', error)
      // Return cached branding if available, even if expired
      const cacheKey = `church-${churchId}-branding`
      const cached = this.brandingCache.get(cacheKey)
      if (cached) {
        console.warn('Using expired cached branding for church', churchId)
        return cached.branding
      }
      return null
    }
  }

  // Fetch church settings from server with caching
  async fetchChurchSettings(churchId: number): Promise<ChurchSettings | null> {
    try {
      // Check cache first
      const cacheKey = `church-${churchId}-settings`
      const cached = this.settingsCache.get(cacheKey)
      if (cached && Date.now() < cached.expires) {
        return cached.settings
      }

      const response = await api.get<{ settings: ChurchSettings }>(`/churches/${churchId}/settings`)
      if (response.success && response.data.settings) {
        // Cache the result
        this.settingsCache.set(cacheKey, {
          settings: response.data.settings,
          expires: Date.now() + this.CACHE_TTL
        })
        return response.data.settings
      }
      return null
    } catch (error) {
      console.error('Failed to fetch church settings:', error)
      // Return cached settings if available, even if expired
      const cacheKey = `church-${churchId}-settings`
      const cached = this.settingsCache.get(cacheKey)
      if (cached) {
        console.warn('Using expired cached settings for church', churchId)
        return cached.settings
      }
      return null
    }
  }

  // Initialize tenant based on current subdomain with enhanced error handling
  async initializeTenant(): Promise<TenantInfo | null> {
    if (this.loading) return this.currentTenant

    this.loading = true

    try {
      const subdomain = this.getSubdomain()
      if (!subdomain) {
        console.warn('No subdomain found, using default configuration')
        this.loading = false
        return null
      }

      // Fetch church information with retry logic
      const church = await this.getChurchBySubdomain(subdomain)
      if (!church) {
        console.error(`No church found for subdomain: ${subdomain}`)
        this.loading = false
        return null
      }

      console.log(`Initializing tenant for church: ${church.name} (${church.id})`)

      // Fetch church branding and settings from server with parallel requests
      const [branding, settings] = await Promise.allSettled([
        this.fetchChurchBranding(church.id),
        this.fetchChurchSettings(church.id)
      ])

      const brandingData = branding.status === 'fulfilled' ? branding.value : this.getDefaultBranding()
      const settingsData = settings.status === 'fulfilled' ? settings.value : this.getDefaultSettings()

      if (branding.status === 'rejected') {
        console.error('Failed to fetch branding, using defaults:', branding.reason)
      }
      if (settings.status === 'rejected') {
        console.error('Failed to fetch settings, using defaults:', settings.reason)
      }

      // Create tenant info with fetched data
      this.currentTenant = {
        church,
        branding: brandingData || {} as any,
        settings: settingsData || {} as any,
      }

      console.log('Tenant initialized successfully, applying branding...')

      // Apply church branding with enhanced theming
      await this.applyBranding(church)

      // Store tenant info in localStorage for faster subsequent loads
      try {
        localStorage.setItem('currentTenant', JSON.stringify({
          church,
          branding: brandingData,
          settings: settingsData,
          timestamp: Date.now()
        }))
      } catch (storageError) {
        console.warn('Failed to store tenant info in localStorage:', storageError)
      }

      this.loading = false
      return this.currentTenant
    } catch (error) {
      console.error('Failed to initialize tenant:', error)
      this.loading = false

      // Try to load from localStorage as fallback
      try {
        const cachedTenant = localStorage.getItem('currentTenant')
        if (cachedTenant) {
          const parsed = JSON.parse(cachedTenant)
          // Check if cache is less than 1 hour old
          if (Date.now() - parsed.timestamp < 60 * 60 * 1000) {
            console.log('Using cached tenant data as fallback')
            this.currentTenant = {
              church: parsed.church,
              branding: parsed.branding,
              settings: parsed.settings,
            }
            await this.applyBranding(parsed.church)
            return this.currentTenant
          }
        }
      } catch (cacheError) {
        console.error('Failed to load cached tenant data:', cacheError)
      }

      return null
    }
  }

  // Apply church branding to the application with enhanced theming
  private async applyBranding(church: Church): Promise<void> {
    const root = document.documentElement
    const branding = this.currentTenant?.branding || this.getDefaultBranding()
    const settings = this.currentTenant?.settings || this.getDefaultSettings()

    console.log('Applying branding for:', church.name, branding)

    // Set CSS custom properties for theming from server-provided values
    root.style.setProperty('--church-primary', branding.primary_color || null)
    root.style.setProperty('--church-secondary', branding.secondary_color || null)
    root.style.setProperty('--church-accent', branding.accent_color || null)

    // Calculate and set comprehensive color variants for better theming
    if (branding.primary_color) {
      root.style.setProperty('--church-primary-light', this.lightenColor(branding.primary_color, 20))
      root.style.setProperty('--church-primary-dark', this.darkenColor(branding.primary_color, 20))
      root.style.setProperty('--church-primary-lighter', this.lightenColor(branding.primary_color, 40))
      root.style.setProperty('--church-primary-darker', this.darkenColor(branding.primary_color, 40))
      root.style.setProperty('--church-primary-alpha', this.hexToRgba(branding.primary_color, 0.1))
      root.style.setProperty('--church-primary-alpha-dark', this.hexToRgba(branding.primary_color, 0.2))
    }

    if (branding.secondary_color) {
      root.style.setProperty('--church-secondary-light', this.lightenColor(branding.secondary_color, 20))
      root.style.setProperty('--church-secondary-dark', this.darkenColor(branding.secondary_color, 20))
      root.style.setProperty('--church-secondary-lighter', this.lightenColor(branding.secondary_color, 40))
      root.style.setProperty('--church-secondary-darker', this.darkenColor(branding.secondary_color, 40))
      root.style.setProperty('--church-secondary-alpha', this.hexToRgba(branding.secondary_color, 0.1))
      root.style.setProperty('--church-secondary-alpha-dark', this.hexToRgba(branding.secondary_color, 0.2))
    }

    if (branding.accent_color) {
      root.style.setProperty('--church-accent-light', this.lightenColor(branding.accent_color, 20))
      root.style.setProperty('--church-accent-dark', this.darkenColor(branding.accent_color, 20))
      root.style.setProperty('--church-accent-lighter', this.lightenColor(branding.accent_color, 40))
      root.style.setProperty('--church-accent-darker', this.darkenColor(branding.accent_color, 40))
      root.style.setProperty('--church-accent-alpha', this.hexToRgba(branding.accent_color, 0.1))
      root.style.setProperty('--church-accent-alpha-dark', this.hexToRgba(branding.accent_color, 0.2))
    }

    // Apply font family if provided
    if (branding.font_family && branding.font_family !== 'Inter, sans-serif') {
      root.style.setProperty('--church-font-family', branding.font_family)
      document.body.style.fontFamily = branding.font_family

      // Load font if it's a custom font
      await this.loadCustomFont(branding.font_family)
    }

    // Apply custom CSS if provided
    if (branding.custom_css) {
      this.applyCustomCSS(branding.custom_css)
    }

    // Update favicon if available
    this.updateFavicon(branding.favicon_url)

    // Update page title with church name
    document.title = `${church.name} - MinistryMate`

    // Apply theme color meta tag for mobile browsers
    this.updateThemeColor(branding.primary_color || '#000000')

    // Apply logo if available
    this.updateLogo(branding.logo_url)

    // Apply timezone settings
    if (settings.timezone) {
      try {
        // Store timezone in localStorage for components that need it
        localStorage.setItem('church-timezone', settings.timezone)
      } catch (error) {
        console.warn('Failed to store timezone in localStorage:', error)
      }
    }

    // Apply language settings
    if (settings.language) {
      try {
        localStorage.setItem('church-language', settings.language)
        // Update HTML lang attribute
        document.documentElement.lang = settings.language
      } catch (error) {
        console.warn('Failed to store language in localStorage:', error)
      }
    }

    // Emit custom event for components that need to react to branding changes
    try {
      const event = new CustomEvent('churchBrandingApplied', {
        detail: {
          church,
          branding,
          settings
        }
      })
      window.dispatchEvent(event)
    } catch (error) {
      console.warn('Failed to dispatch branding event:', error)
    }

    console.log('Branding applied successfully')
  }

  // Load custom font dynamically
  private async loadCustomFont(fontFamily: string): Promise<void> {
    try {
      // Handle Google Fonts
      if (fontFamily.includes('Google') || fontFamily.includes('fonts.googleapis.com')) {
        const fontName = fontFamily.includes('Google')
          ? fontFamily.split('=')[1]?.split('&')[0] || 'Inter'
          : fontFamily.split(',')[0]

        const link = document.createElement('link')
        link.href = `https://fonts.googleapis.com/css2?family=${fontName.replace(' ', '+')}:wght@300;400;500;600;700&display=swap`
        link.rel = 'stylesheet'
        document.head.appendChild(link)
        return
      }

      // Handle custom font URLs
      if (fontFamily.startsWith('http')) {
        const link = document.createElement('link')
        link.href = fontFamily
        link.rel = 'stylesheet'
        document.head.appendChild(link)
        return
      }

      // Handle font family names - try to load from common CDNs
      const fontName = fontFamily.split(',')[0].trim()
      if (fontName !== 'Inter' && fontName !== 'sans-serif') {
        const link = document.createElement('link')
        link.href = `https://fonts.googleapis.com/css2?family=${fontName.replace(' ', '+')}:wght@300;400;500;600;700&display=swap`
        link.rel = 'stylesheet'
        document.head.appendChild(link)
      }
    } catch (error) {
      console.error('Failed to load custom font:', error)
    }
  }

  // Apply custom CSS from server
  private applyCustomCSS(customCSS: string): void {
    // Remove existing custom CSS
    const existingStyle = document.getElementById('church-custom-css')
    if (existingStyle) {
      existingStyle.remove()
    }

    // Add new custom CSS
    const style = document.createElement('style')
    style.id = 'church-custom-css'
    style.textContent = customCSS
    document.head.appendChild(style)
  }

  // Update theme color for mobile browsers
  private updateThemeColor(color: string): void {
    let metaThemeColor = document.querySelector('meta[name="theme-color"]') as HTMLMetaElement
    if (!metaThemeColor) {
      metaThemeColor = document.createElement('meta')
      metaThemeColor.name = 'theme-color'
      document.head.appendChild(metaThemeColor)
    }
    metaThemeColor.content = color
  }

  // Update favicon
  private updateFavicon(faviconUrl?: string): void {
    let favicon = document.querySelector("link[rel='icon']") as HTMLLinkElement
    if (!favicon) {
      favicon = document.createElement('link')
      favicon.rel = 'icon'
      document.head.appendChild(favicon)
    }
    favicon.href = faviconUrl || '/favicon.ico'
  }

  // Update logo in the application
  private updateLogo(logoUrl?: string): void {
    // Update logo in the header if it exists
    const logoElements = document.querySelectorAll('.church-logo')
    logoElements.forEach(element => {
      const imgElement = element as HTMLImageElement
      if (logoUrl) {
        imgElement.src = logoUrl
        imgElement.style.display = 'block'
      } else {
        imgElement.style.display = 'none'
      }
    })
  }

  // Helper functions to lighten and darken colors
  private lightenColor(hex: string, percent: number): string {
    const num = parseInt(hex.replace('#', ''), 16)
    const amt = Math.round(2.55 * percent)
    const R = (num >> 16) + amt
    const G = (num >> 8 & 0x00FF) + amt
    const B = (num & 0x0000FF) + amt
    return '#' + (0x1000000 + (R < 255 ? R < 1 ? 0 : R : 255) * 0x10000 +
      (G < 255 ? G < 1 ? 0 : G : 255) * 0x100 +
      (B < 255 ? B < 1 ? 0 : B : 255))
      .toString(16).slice(1)
  }

  private darkenColor(hex: string, percent: number): string {
    const num = parseInt(hex.replace('#', ''), 16)
    const amt = Math.round(2.55 * percent)
    const R = (num >> 16) - amt
    const G = (num >> 8 & 0x00FF) - amt
    const B = (num & 0x0000FF) - amt
    return '#' + (0x1000000 + (R < 255 ? R < 1 ? 0 : R : 255) * 0x10000 +
      (G < 255 ? G < 1 ? 0 : G : 255) * 0x100 +
      (B < 255 ? B < 1 ? 0 : B : 255))
      .toString(16).slice(1)
  }

  // Convert hex color to RGBA format
  private hexToRgba(hex: string, alpha: number): string {
    const num = parseInt(hex.replace('#', ''), 16)
    const R = (num >> 16) & 255
    const G = (num >> 8) & 255
    const B = num & 255
    return `rgba(${R}, ${G}, ${B}, ${alpha})`
  }

  // Get default branding
  private getDefaultBranding(): ChurchBranding {
    return {
      primary_color: '#2563eb',
      secondary_color: '#7c3aed',
      accent_color: '#06b6d4',
      font_family: 'Inter, sans-serif',
    }
  }

  // Get default settings
  private getDefaultSettings(): ChurchSettings {
    return {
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
  }

  // Get current tenant
  getCurrentTenant(): TenantInfo | null {
    return this.currentTenant
  }

  // Get current church
  getCurrentChurch(): Church | null {
    return this.currentTenant?.church || null
  }

  // Get church branding
  getBranding(): ChurchBranding {
    return this.currentTenant?.branding || this.getDefaultBranding()
  }

  // Get church settings
  getSettings(): ChurchSettings {
    return this.currentTenant?.settings || this.getDefaultSettings()
  }

  // Update church settings
  async updateSettings(settings: Partial<ChurchSettings>): Promise<boolean> {
    try {
      if (!this.currentTenant) return false

      const response = await api.put(`/churches/${this.currentTenant.church.id}/settings`, settings)
      if (response.success) {
        this.currentTenant.settings = { ...this.currentTenant.settings, ...settings }
        return true
      }
      return false
    } catch (error) {
      console.error('Failed to update church settings:', error)
      return false
    }
  }

  // Update church branding
  async updateBranding(branding: Partial<ChurchBranding>): Promise<boolean> {
    try {
      if (!this.currentTenant) return false

      const response = await api.put(`/churches/${this.currentTenant.church.id}/branding`, branding)
      if (response.success) {
        this.currentTenant.branding = { ...this.currentTenant.branding, ...branding }
        await this.applyBranding(this.currentTenant.church)
        return true
      }
      return false
    } catch (error) {
      console.error('Failed to update church branding:', error)
      return false
    }
  }

  // Check if church registration is enabled
  isRegistrationEnabled(): boolean {
    return import.meta.env.VITE_ENABLE_CHURCH_REGISTRATION === 'true'
  }

  // Format currency based on church settings
  formatCurrency(amount: number): string {
    const settings = this.getSettings()
    const currency = settings.currency

    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
    }).format(amount)
  }

  // Format date based on church settings
  formatDate(date: Date | string): string {
    const settings = this.getSettings()
    const dateObj = typeof date === 'string' ? new Date(date) : date

    const options: Intl.DateTimeFormatOptions = {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    }

    return dateObj.toLocaleDateString(settings.language, options)
  }

  // Get church URL
  getChurchUrl(): string {
    const church = this.getCurrentChurch()
    if (!church) return ''

    const protocol = window.location.protocol
    const host = window.location.host
    const subdomain = church.subdomain

    return `${protocol}//${subdomain}.${host.split('.').slice(-2).join('.')}`
  }

  // Clear current tenant and caches
  clearTenant(): void {
    this.currentTenant = null
    this.loading = false

    // Clear caches
    this.brandingCache.clear()
    this.settingsCache.clear()

    // Clear localStorage
    try {
      localStorage.removeItem('currentTenant')
      localStorage.removeItem('church-timezone')
      localStorage.removeItem('church-language')
    } catch (error) {
      console.warn('Failed to clear localStorage:', error)
    }

    // Reset branding to defaults
    const root = document.documentElement
    root.style.setProperty('--church-primary', '#2563eb')
    root.style.setProperty('--church-secondary', '#7c3aed')
    root.style.setProperty('--church-accent', '#06b6d4')
    root.style.setProperty('--church-primary-light', '#60a5fa')
    root.style.setProperty('--church-primary-dark', '#1d4ed8')
    root.style.setProperty('--church-secondary-light', '#a78bfa')
    root.style.setProperty('--church-secondary-dark', '#6d28d9')
    root.style.setProperty('--church-accent-light', '#22d3ee')
    root.style.setProperty('--church-accent-dark', '#0891b2')

    // Reset font family
    root.style.setProperty('--church-font-family', 'Inter, sans-serif')
    document.body.style.fontFamily = 'Inter, sans-serif'

    // Reset page title and language
    document.title = 'MinistryMate - Church Management System'
    document.documentElement.lang = 'en'

    // Remove custom CSS
    const customStyle = document.getElementById('church-custom-css')
    if (customStyle) {
      customStyle.remove()
    }

    // Reset favicon
    this.updateFavicon()

    // Reset theme color
    this.updateThemeColor('#2563eb')

    // Clear any custom logos
    const logoElements = document.querySelectorAll('.church-logo')
    logoElements.forEach(element => {
      const imgElement = element as HTMLImageElement
      imgElement.style.display = 'none'
    })

    console.log('Tenant cleared successfully')
  }

  // Clear specific cache entries
  clearCache(churchId: number, type: 'branding' | 'settings' | 'both' = 'both'): void {
    if (type === 'branding' || type === 'both') {
      this.brandingCache.delete(`church-${churchId}-branding`)
    }
    if (type === 'settings' || type === 'both') {
      this.settingsCache.delete(`church-${churchId}-settings`)
    }
  }

  // Clear all caches
  clearAllCaches(): void {
    this.brandingCache.clear()
    this.settingsCache.clear()
    console.log('All tenant caches cleared')
  }

  // Get cache statistics for debugging
  getCacheStats(): {
    brandingCacheSize: number
    settingsCacheSize: number
    totalCacheSize: number
    cacheEntries: Array<{ key: string; type: string; expires: number }>
  } {
    const now = Date.now()
    const brandingEntries = Array.from(this.brandingCache.entries()).map(([key, value]) => ({
      key,
      type: 'branding',
      expires: value.expires,
      isExpired: now > value.expires
    }))

    const settingsEntries = Array.from(this.settingsCache.entries()).map(([key, value]) => ({
      key,
      type: 'settings',
      expires: value.expires,
      isExpired: now > value.expires
    }))

    return {
      brandingCacheSize: this.brandingCache.size,
      settingsCacheSize: this.settingsCache.size,
      totalCacheSize: this.brandingCache.size + this.settingsCache.size,
      cacheEntries: [...brandingEntries, ...settingsEntries]
    }
  }
}

// Export singleton instance
export const tenantManager = new TenantManager()

export default tenantManager