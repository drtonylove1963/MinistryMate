import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useAuthStore } from '@/store/authStore'
import { useTenantStore } from '@/store/tenantStore'
import { api } from '@/lib/api'
import { LoginRequest, RegisterRequest, ChurchRegistrationRequest } from '@/types/auth'
import toast from 'react-hot-toast'

export const useAuth = () => {
  const queryClient = useQueryClient()
  const {
    user,
    token,
    refreshToken,
    isAuthenticated,
    login: storeLogin,
    logout: storeLogout,
    setUser,
    setTokens,
    loading,
  } = useAuthStore()
  const { setChurch } = useTenantStore()

  // Login mutation
  const loginMutation = useMutation({
    mutationFn: async (credentials: LoginRequest) => {
      const response = await api.post('/auth/login', credentials)
      return response.data
    },
    onSuccess: (data) => {
      storeLogin(data.user, { 
        access_token: data.token, 
        refresh_token: data.refresh_token,
        token_type: 'Bearer',
        expires_in: 3600
      })
      if (data.church) {
        setChurch(data.church)
      }
      toast.success('Welcome back!')
      queryClient.invalidateQueries({ queryKey: ['user'] })

      // Handle redirect after login
      const redirectPath = sessionStorage.getItem('authRedirectPath')
      if (redirectPath) {
        sessionStorage.removeItem('authRedirectPath')
        // Navigate to the stored path instead of default dashboard
        window.location.href = redirectPath
      }
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Login failed')
    },
  })

  // Register mutation
  const registerMutation = useMutation({
    mutationFn: async (data: RegisterRequest) => {
      const response = await api.post('/auth/register', data)
      return response.data
    },
    onSuccess: (data) => {
      storeLogin(data.user, { 
        access_token: data.token, 
        refresh_token: data.refresh_token,
        token_type: 'Bearer',
        expires_in: 3600
      })
      if (data.church) {
        setChurch(data.church)
      }
      toast.success('Registration successful!')
      queryClient.invalidateQueries({ queryKey: ['user'] })

      // Handle redirect after registration
      const redirectPath = sessionStorage.getItem('authRedirectPath')
      if (redirectPath) {
        sessionStorage.removeItem('authRedirectPath')
        window.location.href = redirectPath
      }
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Registration failed')
    },
  })

  // Church registration mutation
  const churchRegistrationMutation = useMutation({
    mutationFn: async (data: ChurchRegistrationRequest) => {
      const response = await api.post('/auth/church-registration', data)
      return response.data
    },
    onSuccess: (data) => {
      storeLogin(data.user, { 
        access_token: data.token, 
        refresh_token: data.refresh_token,
        token_type: 'Bearer',
        expires_in: 3600
      })
      if (data.church) {
        setChurch(data.church)
      }
      toast.success('Church registration successful!')
      queryClient.invalidateQueries({ queryKey: ['user'] })

      // Handle redirect after church registration
      const redirectPath = sessionStorage.getItem('authRedirectPath')
      if (redirectPath) {
        sessionStorage.removeItem('authRedirectPath')
        window.location.href = redirectPath
      }
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Church registration failed')
    },
  })

  // Logout mutation
  const logoutMutation = useMutation({
    mutationFn: async () => {
      await api.post('/auth/logout')
    },
    onSuccess: () => {
      storeLogout()
      toast.success('Logged out successfully')
      queryClient.clear()
    },
    onError: () => {
      storeLogout() // Still logout even if API call fails
      toast.success('Logged out successfully')
      queryClient.clear()
    },
  })

  // Password reset request mutation
  const passwordResetRequestMutation = useMutation({
    mutationFn: async (email: string) => {
      const response = await api.post('/auth/password-reset-request', { email })
      return response.data
    },
    onSuccess: () => {
      toast.success('Password reset email sent!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to send reset email')
    },
  })

  // Password reset confirm mutation
  const passwordResetConfirmMutation = useMutation({
    mutationFn: async (data: { token: string; new_password: string; confirm_password: string }) => {
      const response = await api.post('/auth/password-reset-confirm', data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Password reset successful!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to reset password')
    },
  })

  // Email verification request mutation
  const emailVerificationRequestMutation = useMutation({
    mutationFn: async (email: string) => {
      const response = await api.post('/auth/email-verification-request', { email })
      return response.data
    },
    onSuccess: () => {
      toast.success('Verification email sent!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to send verification email')
    },
  })

  // Email verification confirm mutation
  const emailVerificationConfirmMutation = useMutation({
    mutationFn: async (token: string) => {
      const response = await api.post('/auth/email-verification-confirm', { token })
      return response.data
    },
    onSuccess: () => {
      toast.success('Email verified successfully!')
      queryClient.invalidateQueries({ queryKey: ['user'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to verify email')
    },
  })

  // Password change mutation
  const passwordChangeMutation = useMutation({
    mutationFn: async (data: { current_password: string; new_password: string; confirm_password: string }) => {
      const response = await api.post('/auth/change-password', data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Password changed successfully!')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to change password')
    },
  })

  // Refresh token mutation - simplified to avoid conflicts with API interceptor
  const refreshTokenMutation = useMutation({
    mutationFn: async (refreshToken: string) => {
      const response = await api.post('/auth/refresh', { refresh_token: refreshToken })
      return response.data
    },
    onSuccess: (data) => {
      setTokens(data.access_token, data.refresh_token)
    },
    onError: (error: any) => {
      console.error('Failed to refresh token:', error)
      // Note: The API interceptor handles the logout and redirect logic
      // to avoid duplicate redirects and ensure consistent behavior
    },
  })

  // Update profile mutation
  const updateProfileMutation = useMutation({
    mutationFn: async (data: Partial<any>) => {
      const response = await api.put('/users/profile', data)
      return response.data
    },
    onSuccess: (data) => {
      setUser(data)
      toast.success('Profile updated successfully!')
      queryClient.invalidateQueries({ queryKey: ['user'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to update profile')
    },
  })

  return {
    // State
    user,
    token,
    refreshToken,
    isAuthenticated,
    loading,

    // Actions
    login: loginMutation.mutate,
    register: registerMutation.mutate,
    registerChurch: churchRegistrationMutation.mutate,
    logout: logoutMutation.mutate,
    requestPasswordReset: passwordResetRequestMutation.mutate,
    confirmPasswordReset: passwordResetConfirmMutation.mutate,
    requestEmailVerification: emailVerificationRequestMutation.mutate,
    confirmEmailVerification: emailVerificationConfirmMutation.mutate,
    changePassword: passwordChangeMutation.mutate,
    refreshTokenAction: refreshTokenMutation.mutate,
    updateProfile: updateProfileMutation.mutate,

    // Loading states
    isLoginLoading: loginMutation.isPending,
    isRegisterLoading: registerMutation.isPending,
    isChurchRegistrationLoading: churchRegistrationMutation.isPending,
    isLogoutLoading: logoutMutation.isPending,
    isPasswordResetLoading: passwordResetRequestMutation.isPending,
    isPasswordResetConfirmLoading: passwordResetConfirmMutation.isPending,
    isEmailVerificationLoading: emailVerificationRequestMutation.isPending,
    isEmailVerificationConfirmLoading: emailVerificationConfirmMutation.isPending,
    isPasswordChangeLoading: passwordChangeMutation.isPending,
    isRefreshTokenLoading: refreshTokenMutation.isPending,
    isProfileUpdateLoading: updateProfileMutation.isPending,

    // Error states
    loginError: loginMutation.error,
    registerError: registerMutation.error,
    churchRegistrationError: churchRegistrationMutation.error,
    logoutError: logoutMutation.error,
    passwordResetError: passwordResetRequestMutation.error,
    passwordResetConfirmError: passwordResetConfirmMutation.error,
    emailVerificationError: emailVerificationRequestMutation.error,
    emailVerificationConfirmError: emailVerificationConfirmMutation.error,
    passwordChangeError: passwordChangeMutation.error,
    refreshTokenError: refreshTokenMutation.error,
    profileUpdateError: updateProfileMutation.error,
  }
}