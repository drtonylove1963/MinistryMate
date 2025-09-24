/**
 * Data mappers for converting between different object representations
 * Provides utilities for API responses, form data, and display formats
 */

// Member mappers
export {
  MemberMapper,
  MemberDisplayUtils,
  type MemberFormData,
} from './memberMapper'

// Donation mappers
export {
  DonationMapper,
  DonationAnalyticsMapper,
  type DonationFormData,
  type DonationFilterFormData,
} from './donationMapper'

// Common mapper utilities
export class MapperUtils {
  /**
   * Deep clone an object
   */
  static deepClone<T>(obj: T): T {
    return JSON.parse(JSON.stringify(obj))
  }

  /**
   * Clean undefined values from an object
   */
  static cleanUndefined<T extends Record<string, any>>(obj: T): Partial<T> {
    const cleaned: Partial<T> = {}

    for (const key in obj) {
      if (obj[key] !== undefined) {
        cleaned[key] = obj[key]
      }
    }

    return cleaned
  }

  /**
   * Convert snake_case to camelCase
   */
  static snakeToCamel(snake: string): string {
    return snake.replace(/(_[a-z])/g, (group) =>
      group.toUpperCase().replace('_', '')
    )
  }

  /**
   * Convert camelCase to snake_case
   */
  static camelToSnake(camel: string): string {
    return camel.replace(/([A-Z])/g, '_$1').toLowerCase()
  }

  /**
   * Transform object keys from snake_case to camelCase
   */
  static keysToCamel<T extends Record<string, any>>(obj: T): Record<string, any> {
    const camelObj: Record<string, any> = {}

    for (const key in obj) {
      camelObj[this.snakeToCamel(key)] = obj[key]
    }

    return camelObj
  }

  /**
   * Transform object keys from camelCase to snake_case
   */
  static keysToSnake<T extends Record<string, any>>(obj: T): Record<string, any> {
    const snakeObj: Record<string, any> = {}

    for (const key in obj) {
      snakeObj[this.camelToSnake(key)] = obj[key]
    }

    return snakeObj
  }

  /**
   * Safe parse JSON with error handling
   */
  static safeParse<T>(jsonString: string, defaultValue: T): T {
    try {
      return JSON.parse(jsonString)
    } catch {
      return defaultValue
    }
  }

  /**
   * Format date consistently
   */
  static formatDate(date: Date | string, format: 'short' | 'medium' | 'long' = 'medium'): string {
    const dateObj = typeof date === 'string' ? new Date(date) : date

    const options = {
      short: { year: 'numeric' as const, month: 'numeric' as const, day: 'numeric' as const },
      medium: { year: 'numeric' as const, month: 'short' as const, day: 'numeric' as const },
      long: { year: 'numeric' as const, month: 'long' as const, day: 'numeric' as const },
    }[format] as Intl.DateTimeFormatOptions

    return dateObj.toLocaleDateString('en-US', options)
  }

  /**
   * Format currency consistently
   */
  static formatCurrency(amount: number, currency: string = 'USD'): string {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
    }).format(amount)
  }

  /**
   * Format number with separators
   */
  static formatNumber(num: number): string {
    return new Intl.NumberFormat('en-US').format(num)
  }

  /**
   * Format percentage
   */
  static formatPercentage(value: number, decimals: number = 1): string {
    return `${value.toFixed(decimals)}%`
  }

  /**
   * Truncate text with ellipsis
   */
  static truncate(text: string, maxLength: number): string {
    if (text.length <= maxLength) return text
    return text.slice(0, maxLength - 3) + '...'
  }

  /**
   * Generate a unique ID
   */
  static generateId(prefix: string = ''): string {
    const timestamp = Date.now().toString(36)
    const random = Math.random().toString(36).substr(2, 5)
    return `${prefix}${timestamp}${random}`
  }

  /**
   * Debounce function
   */
  static debounce<T extends (...args: any[]) => any>(
    func: T,
    wait: number
  ): (...args: Parameters<T>) => void {
    let timeout: number | null = null

    return (...args: Parameters<T>) => {
      if (timeout) {
        clearTimeout(timeout)
      }

      timeout = setTimeout(() => {
        func(...args)
      }, wait)
    }
  }

  /**
   * Throttle function
   */
  static throttle<T extends (...args: any[]) => any>(
    func: T,
    limit: number
  ): (...args: Parameters<T>) => void {
    let inThrottle: boolean = false

    return (...args: Parameters<T>) => {
      if (!inThrottle) {
        func(...args)
        inThrottle = true
        setTimeout(() => (inThrottle = false), limit)
      }
    }
  }

  /**
   * Validate email format
   */
  static isValidEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(email)
  }

  /**
   * Validate phone number format
   */
  static isValidPhone(phone: string): boolean {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/
    return phoneRegex.test(phone.replace(/[\s\-\(\)]/g, ''))
  }

  /**
   * Validate URL format
   */
  static isValidUrl(url: string): boolean {
    try {
      new URL(url)
      return true
    } catch {
      return false
    }
  }

  /**
   * Calculate age from birth date
   */
  static calculateAge(birthDate: string): number {
    const birth = new Date(birthDate)
    const today = new Date()

    let age = today.getFullYear() - birth.getFullYear()
    const monthDiff = today.getMonth() - birth.getMonth()

    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
      age--
    }

    return age
  }

  /**
   * Calculate duration between two dates
   */
  static calculateDuration(startDate: string, endDate: string): string {
    const start = new Date(startDate)
    const end = new Date(endDate)
    const diffMs = Math.abs(end.getTime() - start.getTime())
    const diffDays = Math.ceil(diffMs / (1000 * 60 * 60 * 24))
    const diffMonths = Math.floor(diffDays / 30)
    const diffYears = Math.floor(diffDays / 365)

    if (diffYears > 0) {
      return `${diffYears} year${diffYears > 1 ? 's' : ''}`
    }
    if (diffMonths > 0) {
      return `${diffMonths} month${diffMonths > 1 ? 's' : ''}`
    }
    return `${diffDays} day${diffDays > 1 ? 's' : ''}`
  }

  /**
   * Get file extension from file name
   */
  static getFileExtension(filename: string): string {
    return filename.slice((filename.lastIndexOf('.') - 1 >>> 0) + 2)
  }

  /**
   * Format file size
   */
  static formatFileSize(bytes: number): string {
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    if (bytes === 0) return '0 Bytes'

    const i = Math.floor(Math.log(bytes) / Math.log(1024))
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i]
  }

  /**
   * Convert base64 to blob
   */
  static base64ToBlob(base64: string, mimeType: string): Blob {
    const byteCharacters = atob(base64.split(',')[1])
    const byteNumbers = new Array(byteCharacters.length)

    for (let i = 0; i < byteCharacters.length; i++) {
      byteNumbers[i] = byteCharacters.charCodeAt(i)
    }

    const byteArray = new Uint8Array(byteNumbers)
    return new Blob([byteArray], { type: mimeType })
  }

  /**
   * Convert blob to base64
   */
  static blobToBase64(blob: Blob): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = () => resolve(reader.result as string)
      reader.onerror = reject
      reader.readAsDataURL(blob)
    })
  }

  /**
   * Sanitize HTML to prevent XSS
   */
  static sanitizeHtml(html: string): string {
    const div = document.createElement('div')
    div.textContent = html
    return div.innerHTML
  }

  /**
   * Generate a color from a string (hash-based)
   */
  static stringToColor(str: string): string {
    let hash = 0
    for (let i = 0; i < str.length; i++) {
      hash = str.charCodeAt(i) + ((hash << 5) - hash)
    }

    const color = (hash & 0x00FFFFFF).toString(16).toUpperCase()
    return '#' + '00000'.substring(0, 6 - color.length) + color
  }

  /**
   * Generate CSV content from headers and rows
   */
  static generateCSV(headers: string[], rows: any[][]): string {
    const escapeCSV = (value: any): string => {
      if (value === null || value === undefined) return ''
      const stringValue = String(value)
      // Escape quotes and wrap in quotes if contains comma, newline, or quotes
      if (stringValue.includes(',') || stringValue.includes('\n') || stringValue.includes('"')) {
        return `"${stringValue.replace(/"/g, '""')}"`
      }
      return stringValue
    }

    const headerRow = headers.map(escapeCSV).join(',')
    const dataRows = rows.map(row => row.map(escapeCSV).join(','))

    return [headerRow, ...dataRows].join('\n')
  }

  /**
   * Check if a value is empty (null, undefined, empty string, empty array, empty object)
   */
  static isEmpty(value: any): boolean {
    if (value == null) return true
    if (typeof value === 'string') return value.trim() === ''
    if (Array.isArray(value)) return value.length === 0
    if (typeof value === 'object') return Object.keys(value).length === 0
    return false
  }

  /**
   * Get nested object value safely
   */
  static getNestedValue(obj: any, path: string, defaultValue?: any): any {
    const keys = path.split('.')
    let current = obj

    for (const key of keys) {
      if (current === null || current === undefined) {
        return defaultValue
      }
      current = current[key]
    }

    return current ?? defaultValue
  }

  /**
   * Set nested object value safely
   */
  static setNestedValue(obj: any, path: string, value: any): void {
    const keys = path.split('.')
    let current = obj

    for (let i = 0; i < keys.length - 1; i++) {
      const key = keys[i]
      if (!(key in current) || typeof current[key] !== 'object') {
        current[key] = {}
      }
      current = current[key]
    }

    current[keys[keys.length - 1]] = value
  }

  /**
   * Merge objects deeply
   */
  static deepMerge<T extends Record<string, any>>(target: T, source: Partial<T>): T {
    const result = { ...target }

    for (const key in source) {
      if (source[key] && typeof source[key] === 'object' && !Array.isArray(source[key])) {
        result[key] = this.deepMerge(result[key] || {} as any, source[key] as any)
      } else {
        result[key] = source[key] as any
      }
    }

    return result
  }

  /**
   * Pick specific properties from an object
   */
  static pick<T extends Record<string, any>, K extends keyof T>(
    obj: T,
    keys: K[]
  ): Pick<T, K> {
    const result = {} as Pick<T, K>

    for (const key of keys) {
      if (key in obj) {
        result[key] = obj[key]
      }
    }

    return result
  }

  /**
   * Omit specific properties from an object
   */
  static omit<T extends Record<string, any>, K extends keyof T>(
    obj: T,
    keys: K[]
  ): Omit<T, K> {
    const result = { ...obj }

    for (const key of keys) {
      delete result[key]
    }

    return result
  }

  /**
   * Group array elements by a key
   */
  static groupBy<T extends Record<string, any>>(
    array: T[],
    key: keyof T
  ): Record<string, T[]> {
    return array.reduce((groups, item) => {
      const groupKey = String(item[key])
      if (!groups[groupKey]) {
        groups[groupKey] = []
      }
      groups[groupKey].push(item)
      return groups
    }, {} as Record<string, T[]>)
  }

  /**
   * Sort array by multiple criteria
   */
  static sortBy<T extends Record<string, any>>(
    array: T[],
    criteria: Array<{ key: keyof T; order: 'asc' | 'desc' }>
  ): T[] {
    return [...array].sort((a, b) => {
      for (const { key, order } of criteria) {
        const valueA = a[key]
        const valueB = b[key]

        if (valueA < valueB) return order === 'asc' ? -1 : 1
        if (valueA > valueB) return order === 'asc' ? 1 : -1
      }
      return 0
    })
  }

  /**
   * Paginate array
   */
  static paginate<T>(array: T[], page: number, size: number): {
    data: T[]
    total: number
    page: number
    size: number
    totalPages: number
    hasNext: boolean
    hasPrev: boolean
  } {
    const startIndex = (page - 1) * size
    const endIndex = startIndex + size
    const data = array.slice(startIndex, endIndex)
    const totalPages = Math.ceil(array.length / size)

    return {
      data,
      total: array.length,
      page,
      size,
      totalPages,
      hasNext: page < totalPages,
      hasPrev: page > 1,
    }
  }

  /**
   * Retry async function with exponential backoff
   */
  static async retry<T>(
    fn: () => Promise<T>,
    maxRetries: number = 3,
    delayMs: number = 1000
  ): Promise<T> {
    for (let i = 0; i < maxRetries; i++) {
      try {
        return await fn()
      } catch (error) {
        if (i === maxRetries - 1) {
          throw error
        }
        await new Promise(resolve => setTimeout(resolve, delayMs * Math.pow(2, i)))
      }
    }
    throw new Error('Max retries reached')
  }

  /**
   * Cache utility with TTL
   */
  static createCache<T>(ttlMs: number = 5 * 60 * 1000) {
    const cache = new Map<string, { value: T; expires: number }>()

    return {
      set(key: string, value: T): void {
        cache.set(key, {
          value,
          expires: Date.now() + ttlMs,
        })
      },

      get(key: string): T | null {
        const item = cache.get(key)
        if (!item || Date.now() > item.expires) {
          cache.delete(key)
          return null
        }
        return item.value
      },

      has(key: string): boolean {
        const item = cache.get(key)
        if (!item || Date.now() > item.expires) {
          cache.delete(key)
          return false
        }
        return true
      },

      clear(): void {
        cache.clear()
      },

      delete(key: string): void {
        cache.delete(key)
      },
    }
  }
}

// Re-export commonly used types and utilities
export type {
  Member,
  MemberCreate,
  MemberUpdate,
  MemberList,
  MemberProfile,
  MemberStatus,
  GivingSummary,
  Group,
  Ministry,
} from '@/types/member'

export type {
  Donation,
  DonationCreate,
  DonationUpdate,
  DonationAnalytics,
  DonationCampaign,
  RecurringDonation,
  PaymentMethod,
  PaymentTransaction,
  TaxReceipt,
  DonationCategory,
  DonationStatus,
  DonationType,
  PaymentMethodType,
  PaymentMethodStatus,
} from '@/types/donation'

export type {
  Gender,
  MaritalStatus,
  Church,
  ChurchBranding,
  ChurchSettings,
} from '@/types/church'