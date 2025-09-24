import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse, AxiosError } from 'axios'
import { toast } from 'react-hot-toast'
import { useAuthStore } from '@/store/authStore'
import { tenantManager } from '@/lib/tenant'

interface ApiResponse<T = any> {
  data: T
  message?: string
  success: boolean
}

interface ApiError {
  message: string
  code?: string
  details?: any
}

class ApiClient {
  private client: AxiosInstance
  private isRefreshing = false
  private refreshSubscribers: Array<(token: string) => void> = []
  private readonly isDevelopment: boolean

  constructor() {
    this.isDevelopment = import.meta.env.DEV
    const baseURL = this.isDevelopment
      ? '/api' // Use proxy in development
      : import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

    this.client = axios.create({
      baseURL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    this.setupInterceptors()
  }

  private setupInterceptors() {
    // Request interceptor to add auth token and tenant headers
    this.client.interceptors.request.use(
      (config: any) => {

        // Add auth token
        const token = useAuthStore.getState().token
        if (token) {
          config.headers = config.headers || {}
          config.headers.Authorization = `Bearer ${token}`
        }

        // Enhanced tenant header handling
        const subdomain = tenantManager.getSubdomain()
        const user = useAuthStore.getState().user
        const tenantId = user?.church_id

        // Always add subdomain header if available
        if (subdomain) {
          config.headers = config.headers || {}
          config.headers['X-Tenant-Subdomain'] = subdomain

          if (this.isDevelopment && import.meta.env.VITE_ENABLE_DEBUG_LOGGING === 'true') {
            console.log(`[API] Adding tenant subdomain header: ${subdomain}`)
          }
        }

        // Add tenant ID if available
        if (tenantId) {
          config.headers = config.headers || {}
          config.headers['X-Tenant-ID'] = tenantId.toString()

          if (this.isDevelopment && import.meta.env.VITE_ENABLE_DEBUG_LOGGING === 'true') {
            console.log(`[API] Adding tenant ID header: ${tenantId}`)
          }
        }

        // Add user context headers for better server-side handling
        if (user) {
          config.headers = config.headers || {}
          config.headers['X-User-ID'] = user.id.toString()
          config.headers['X-User-Role'] = user.role

          if (this.isDevelopment && import.meta.env.VITE_ENABLE_DEBUG_LOGGING === 'true') {
            console.log(`[API] Adding user context headers - ID: ${user.id}, Role: ${user.role}`)
          }
        }

        // Add request timestamp for debugging
        config.headers = config.headers || {}
        config.headers['X-Request-Timestamp'] = new Date().toISOString()
        config.headers['X-Request-ID'] = this.generateRequestId()

        if (this.isDevelopment && import.meta.env.VITE_ENABLE_DEBUG_LOGGING === 'true') {
          console.log(`[API] Request: ${config.method?.toUpperCase()} ${config.url}`, {
            headers: config.headers,
            params: config.params,
          })
        }

        return config
      },
      (error: AxiosError) => {
        console.error('[API] Request interceptor error:', error)
        return Promise.reject(error)
      }
    )

    // Response interceptor for error handling and logging
    this.client.interceptors.response.use(
      (response: AxiosResponse) => {

        // Log successful responses in development
        if (this.isDevelopment && import.meta.env.VITE_ENABLE_DEBUG_LOGGING === 'true') {
          const requestId = response.config.headers?.['X-Request-ID']
          console.log(`[API] Success: ${response.config.method?.toUpperCase()} ${response.config.url}`, {
            status: response.status,
            requestId,
            duration: response.headers['x-response-time'] ? `${response.headers['x-response-time']}ms` : 'N/A',
          })
        }

        return response
      },
      async (error: AxiosError) => {
        const originalRequest = error.config as any & { _retry?: boolean }

        // Log the error with request ID for tracking
        const requestId = originalRequest?.headers?.['X-Request-ID']
        if (this.isDevelopment) {
          console.error(`[API] Failed Request (${requestId}):`, {
            url: originalRequest?.url,
            method: originalRequest?.method,
            status: error.response?.status,
            message: error.message,
          })
        }

        // Handle 401 Unauthorized with token refresh
        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true

          // If a refresh is already in progress, wait for it
          if (this.isRefreshing) {
            return new Promise((resolve) => {
              this.addRefreshSubscriber((token: string) => {
                // Retry the original request with new token
                if (originalRequest.headers) {
                  originalRequest.headers.Authorization = `Bearer ${token}`
                  originalRequest.headers['X-Request-ID'] = this.generateRequestId()
                }
                resolve(this.client(originalRequest))
              })
            })
          }

          this.isRefreshing = true

          try {
            const authStore = useAuthStore.getState()
            const refreshToken = authStore.refreshToken

            // Check if we have a refresh token before attempting refresh
            if (!refreshToken) {
              console.warn(`[API] No refresh token available for request ${requestId}`)
              authStore.logout()
              this.isRefreshing = false
              return this.handleAuthRedirect(requestId, error)
            }

if (this.isDevelopment) {
              console.log(`[API] Attempting token refresh for request ${requestId}`)
            }

            const response = await this.post<{ access_token: string; refresh_token: string }>(
              '/auth/refresh',
              { refresh_token: refreshToken }
            )

            if (response.success) {
              // Update tokens in store
              const newToken = response.data.access_token
              authStore.setTokens(
                newToken,
                response.data.refresh_token
              )

              // Notify all waiting requests
              this.notifyRefreshSubscribers(newToken)
              this.isRefreshing = false

              // Retry the original request with new token
              if (originalRequest.headers) {
                originalRequest.headers.Authorization = `Bearer ${newToken}`
                // Update request ID for the retry
                originalRequest.headers['X-Request-ID'] = this.generateRequestId()
              }

if (this.isDevelopment) {
                console.log(`[API] Token refresh successful, retrying request ${requestId}`)
              }

              return this.client(originalRequest)
            } else {
              // Refresh endpoint returned success: false
              console.error(`[API] Token refresh failed for request ${requestId}: Invalid response`)
              authStore.logout()
              this.isRefreshing = false
              return this.handleAuthRedirect(requestId, error)
            }
          } catch (refreshError) {
            console.error(`[API] Token refresh failed for request ${requestId}:`, refreshError)

            // If refresh fails, clear auth and redirect to login
            const authStore = useAuthStore.getState()
            authStore.logout()
            this.isRefreshing = false

            return this.handleAuthRedirect(requestId, refreshError)
          }
        }

        // Handle tenant-specific errors
        const subdomain = tenantManager.getSubdomain()
        if (error.response?.status === 403 && subdomain) {
          console.error(`[API] Tenant access denied (${subdomain}):`, error.config?.url)
        }

        // Handle all other errors
        this.handleError(error)
        return Promise.reject(error)
      }
    )
  }

  private generateRequestId(): string {
    return Math.random().toString(36).substr(2, 9) + Date.now().toString(36)
  }

  private handleError(error: AxiosError) {
    let message = 'An unexpected error occurred'
    let details: any = null

    if (error.response?.data) {
      const errorData = error.response.data as ApiError
      message = errorData.message || message
      details = errorData.details || null
    } else if (error.message) {
      message = error.message
    }

    // Enhanced error logging
    const errorInfo = {
      message,
      status: error.response?.status,
      url: error.config?.url,
      method: error.config?.method,
      requestId: error.config?.headers?.['X-Request-ID'],
      timestamp: new Date().toISOString(),
      details,
    }

    if (this.isDevelopment && import.meta.env.VITE_ENABLE_DEBUG_LOGGING === 'true') {
      console.error('[API] Error Details:', errorInfo)
    }

    // Don't show toast for 401 errors (handled by auth store) or network errors
    const shouldShowToast = error.response?.status !== 401 && error.code !== 'ERR_NETWORK'

    if (shouldShowToast) {
      // Show more contextual error messages
      let toastMessage = message

      if (error.response?.status === 403) {
        toastMessage = 'You do not have permission to perform this action'
      } else if (error.response?.status === 404) {
        toastMessage = 'The requested resource was not found'
      } else if (error.response?.status === 422) {
        toastMessage = 'Validation error. Please check your input'
      } else if (error.response?.status && error.response.status >= 500) {
        toastMessage = 'Server error. Please try again later'
      } else if (error.code === 'ERR_NETWORK') {
        toastMessage = 'Network error. Please check your connection'
      }

      toast.error(toastMessage, {
        duration: 5000,
        position: 'top-right',
      })
    }

    // Track tenant-specific errors
    const subdomain = tenantManager.getSubdomain()
    if (subdomain && this.isDevelopment) {
      console.error(`[API] Tenant Error (${subdomain}):`, errorInfo)
    }
  }

  // Generic request methods
  async get<T = any>(url: string, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.get<ApiResponse<T>>(url, config)
      return response.data
    } catch (error) {
      throw error
    }
  }

  async post<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.post<ApiResponse<T>>(url, data, config)
      return response.data
    } catch (error) {
      throw error
    }
  }

  async put<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.put<ApiResponse<T>>(url, data, config)
      return response.data
    } catch (error) {
      throw error
    }
  }

  async patch<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.patch<ApiResponse<T>>(url, data, config)
      return response.data
    } catch (error) {
      throw error
    }
  }

  async delete<T = any>(url: string, config?: AxiosRequestConfig): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.delete<ApiResponse<T>>(url, config)
      return response.data
    } catch (error) {
      throw error
    }
  }

  // Upload method for file uploads
  async upload<T = any>(url: string, file: File, onProgress?: (progress: number) => void): Promise<ApiResponse<T>> {
    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await this.client.post<ApiResponse<T>>(url, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (onProgress && progressEvent.total) {
            const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
            onProgress(progress)
          }
        },
      })
      return response.data
    } catch (error) {
      throw error
    }
  }

  // Paginated requests
  async getPaginated<T = any>(
    url: string,
    params?: Record<string, any>
  ): Promise<{
    items: T[]
    total: number
    page: number
    size: number
    pages: number
  }> {
    const response = await this.get(url, { params })
    return response.data
  }

  /**
   * Add a subscriber to wait for token refresh
   */
  private addRefreshSubscriber(callback: (token: string) => void): void {
    this.refreshSubscribers.push(callback)
  }

  /**
   * Notify all subscribers that token has been refreshed
   */
  private notifyRefreshSubscribers(token: string): void {
    this.refreshSubscribers.forEach(callback => callback(token))
    this.refreshSubscribers = []
  }

  /**
   * Handle authentication redirect with proper logic to avoid loops
   */
  private handleAuthRedirect(_requestId: string, error: any): Promise<never> {
    // Only redirect if not already on auth pages to avoid redirect loops
    const currentPath = window.location.pathname
    const authPaths = ['/login', '/register', '/church-registration', '/forgot-password', '/verify-email']
    const isOnAuthPage = authPaths.some(path => currentPath.startsWith(path))

    if (!isOnAuthPage) {
      // Store the current path for redirect after login
      const redirectPath = currentPath === '/' ? '/dashboard' : currentPath

      // Don't store if it's the same as the default redirect
      if (redirectPath !== '/dashboard' || currentPath !== '/') {
        sessionStorage.setItem('authRedirectPath', redirectPath)
      }

      if (this.isDevelopment) {
        console.log(`[API] Redirecting to login from ${currentPath}, will redirect back to ${redirectPath}`)
      }

      // Use setTimeout to avoid blocking the error handling
      setTimeout(() => {
        window.location.href = '/login'
      }, 100)
    } else {
      if (this.isDevelopment) {
        console.log(`[API] Already on auth page (${currentPath}), skipping redirect`)
      }
    }

    return Promise.reject(error)
  }
}

// Export singleton instance
export const apiClient = new ApiClient()

// Export typed API methods for better type safety
export const api = {
  get: <T = any>(url: string, config?: AxiosRequestConfig) => apiClient.get<T>(url, config),
  post: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) => apiClient.post<T>(url, data, config),
  put: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) => apiClient.put<T>(url, data, config),
  patch: <T = any>(url: string, data?: any, config?: AxiosRequestConfig) => apiClient.patch<T>(url, data, config),
  delete: <T = any>(url: string, config?: AxiosRequestConfig) => apiClient.delete<T>(url, config),
  upload: <T = any>(url: string, file: File, onProgress?: (progress: number) => void) =>
    apiClient.upload<T>(url, file, onProgress),
  getPaginated: <T = any>(url: string, params?: Record<string, any>) =>
    apiClient.getPaginated<T>(url, params),
}

export default api