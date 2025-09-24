import { create } from 'zustand'
import { devtools, persist } from 'zustand/middleware'
import { User, Token } from '@/types/auth'
import { storage, jwt } from '@/lib/auth'

interface AuthState {
  // State
  user: User | null
  token: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  loading: boolean
  error: string | null
  initialized: boolean

  // Actions
  setUser: (user: User) => void
  setTokens: (accessToken: string, refreshToken?: string) => void
  login: (user: User, token: Token) => void
  logout: () => void
  clearError: () => void
  setLoading: (loading: boolean) => void
  setError: (error: string) => void
  initializeAuth: () => void
  updateUser: (userData: Partial<User>) => void
}

export const useAuthStore = create<AuthState>()(
  devtools(
    persist(
      (set, get) => ({
        // Initial state
        user: null,
        token: null,
        refreshToken: null,
        isAuthenticated: false,
        loading: false,
        error: null,
        initialized: false,

        // Actions
        setUser: (user: User) => {
          set({ user })
          storage.setUser(user)
        },

        setTokens: (accessToken: string, refreshToken?: string) => {
          set({
            token: accessToken,
            refreshToken: refreshToken || null,
            isAuthenticated: true
          })
          storage.setToken(accessToken)
          if (refreshToken) {
            storage.setRefreshToken(refreshToken)
          }
        },

        login: (user: User, token: Token, church?: any) => {
          set({
            user,
            token: token.access_token,
            refreshToken: token.refresh_token,
            isAuthenticated: true,
            error: null,
            initialized: true,
          })
          storage.setUser(user)
          storage.setToken(token.access_token)
          storage.setRefreshToken(token.refresh_token)

          // If church data is provided, it should be handled by the tenant store
          if (church) {
            console.log('Church data received during login:', church)
            // The tenant store should handle this data separately
          }
        },

        logout: () => {
          set({
            user: null,
            token: null,
            refreshToken: null,
            isAuthenticated: false,
            error: null,
            initialized: true,
          })
          storage.clearAuth()
        },

        clearError: () => set({ error: null }),

        setLoading: (loading: boolean) => set({ loading }),

        setError: (error: string) => set({ error }),

        initializeAuth: () => {
          const token = storage.getToken()
          const refreshToken = storage.getRefreshToken()
          const user = storage.getUser()

          if (token && jwt.isValid(token) && user) {
            set({
              user,
              token,
              refreshToken,
              isAuthenticated: true,
              loading: false,
              initialized: true,
            })
          } else {
            // Clear invalid auth data
            storage.clearAuth()
            set({
              user: null,
              token: null,
              refreshToken: null,
              isAuthenticated: false,
              loading: false,
              initialized: true,
            })
          }
        },

        updateUser: (userData: Partial<User>) => {
          const currentUser = get().user
          if (currentUser) {
            const updatedUser = { ...currentUser, ...userData }
            set({ user: updatedUser })
            storage.setUser(updatedUser)
          }
        },
      }),
      {
        name: 'auth-storage',
        partialize: (state) => ({
          user: state.user,
          token: state.token,
          refreshToken: state.refreshToken,
          isAuthenticated: state.isAuthenticated,
        }),
      }
    ),
    {
      name: 'auth-store',
    }
  )
)