import { jwtDecode } from 'jwt-decode'

interface JwtPayload {
  sub: number
  email: string
  role: string
  church_id: number
  exp: number
  iat: number
}

export const storage = {
  // Token storage
  getToken: (): string | null => {
    return localStorage.getItem(import.meta.env.VITE_TOKEN_STORAGE_KEY || 'auth_token')
  },

  setToken: (token: string): void => {
    localStorage.setItem(import.meta.env.VITE_TOKEN_STORAGE_KEY || 'auth_token', token)
  },

  removeToken: (): void => {
    localStorage.removeItem(import.meta.env.VITE_TOKEN_STORAGE_KEY || 'auth_token')
  },

  // Refresh token storage
  getRefreshToken: (): string | null => {
    return localStorage.getItem(import.meta.env.VITE_REFRESH_TOKEN_STORAGE_KEY || 'refresh_token')
  },

  setRefreshToken: (token: string): void => {
    localStorage.setItem(import.meta.env.VITE_REFRESH_TOKEN_STORAGE_KEY || 'refresh_token', token)
  },

  removeRefreshToken: (): void => {
    localStorage.removeItem(import.meta.env.VITE_REFRESH_TOKEN_STORAGE_KEY || 'refresh_token')
  },

  // User data storage
  getUser: (): any => {
    const userStr = localStorage.getItem('user')
    return userStr ? JSON.parse(userStr) : null
  },

  setUser: (user: any): void => {
    localStorage.setItem('user', JSON.stringify(user))
  },

  removeUser: (): void => {
    localStorage.removeItem('user')
  },

  // Clear all auth data
  clearAuth: (): void => {
    storage.removeToken()
    storage.removeRefreshToken()
    storage.removeUser()
  },
}

export const jwt = {
  decode: (token: string): JwtPayload | null => {
    try {
      return jwtDecode<JwtPayload>(token)
    } catch (error) {
      console.error('Failed to decode JWT:', error)
      return null
    }
  },

  isExpired: (token: string): boolean => {
    const decoded = jwt.decode(token)
    if (!decoded) return true

    const now = Math.floor(Date.now() / 1000)
    return decoded.exp < now
  },

  getTimeUntilExpiry: (token: string): number => {
    const decoded = jwt.decode(token)
    if (!decoded) return 0

    const now = Math.floor(Date.now() / 1000)
    return Math.max(0, decoded.exp - now)
  },

  isValid: (token: string): boolean => {
    return !jwt.isExpired(token)
  },
}

export const authUtils = {
  // Check if user is authenticated
  isAuthenticated: (): boolean => {
    const token = storage.getToken()
    return !!token && jwt.isValid(token)
  },

  // Get user role from token
  getUserRole: (): string | null => {
    const token = storage.getToken()
    if (!token) return null

    const decoded = jwt.decode(token)
    return decoded?.role || null
  },

  // Get church ID from token
  getChurchId: (): number | null => {
    const token = storage.getToken()
    if (!token) return null

    const decoded = jwt.decode(token)
    return decoded?.church_id || null
  },

  // Get user ID from token
  getUserId: (): number | null => {
    const token = storage.getToken()
    if (!token) return null

    const decoded = jwt.decode(token)
    return decoded?.sub || null
  },

  // Check if user has required role
  hasRole: (requiredRole: string): boolean => {
    const userRole = authUtils.getUserRole()
    if (!userRole) return false

    // Role hierarchy
    const roleHierarchy = {
      super_admin: 4,
      church_admin: 3,
      pastor: 2,
      member: 1,
    }

    const userLevel = roleHierarchy[userRole as keyof typeof roleHierarchy] || 0
    const requiredLevel = roleHierarchy[requiredRole as keyof typeof roleHierarchy] || 0

    return userLevel >= requiredLevel
  },

  // Check if token needs refresh
  needsTokenRefresh: (): boolean => {
    const token = storage.getToken()
    if (!token) return false

    const timeUntilExpiry = jwt.getTimeUntilExpiry(token)
    const refreshThreshold = 5 * 60 * 1000 // 5 minutes

    return timeUntilExpiry * 1000 < refreshThreshold
  },

  // Format permissions for UI
  formatPermissions: (role: string): string[] => {
    const permissions: Record<string, string[]> = {
      super_admin: [
        'Manage all churches',
        'Manage users',
        'Manage settings',
        'View reports',
        'Manage donations',
        'Manage members',
      ],
      church_admin: [
        'Manage church',
        'Manage users',
        'Manage settings',
        'View reports',
        'Manage donations',
        'Manage members',
      ],
      pastor: [
        'Manage members',
        'View reports',
        'Manage donations',
        'Manage groups',
      ],
      member: [
        'View profile',
        'Make donations',
        'View donation history',
        'Join groups',
      ],
    }

    return permissions[role] || []
  },
}

export default {
  storage,
  jwt,
  utils: authUtils,
}