import { useEffect, useState } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import { useTenant } from '@/hooks/useTenant'
import { useBranding } from '@/hooks/useBranding'
import ProtectedRoute from '@/components/auth/ProtectedRoute'
import Layout from '@/components/layout/Layout'

// Auth Pages
import LoginPage from '@/pages/auth/LoginPage'
import RegisterPage from '@/pages/auth/RegisterPage'
import ChurchRegistrationPage from '@/pages/auth/ChurchRegistrationPage'

// Main Pages
import DashboardPage from '@/pages/DashboardPage'
import MembersPage from '@/pages/members/MembersPage'
import MemberDetailPage from '@/pages/members/MemberDetailPage'
import GivingPage from '@/pages/giving/GivingPage'
import DonationPage from '@/pages/giving/DonationPage'
import SettingsPage from '@/pages/settings/SettingsPage'

// Loading Component
import LoadingSpinner from '@/components/ui/LoadingSpinner'

function App() {
  const { isAuthenticated, initializeAuth, loading: authLoading } = useAuthStore()
  const { loading: tenantLoading } = useTenant()
  const [initialLoad, setInitialLoad] = useState(true)
  useBranding() // Apply branding to CSS custom properties

  useEffect(() => {
    const initializeApp = async () => {
      initializeAuth()

      // Give a brief moment for auth to initialize before removing loading state
      setTimeout(() => {
        setInitialLoad(false)
      }, 500)
    }

    initializeApp()
  }, [initializeAuth])

  // Check for redirect path on app load
  useEffect(() => {
    if (isAuthenticated && !initialLoad) {
      const redirectPath = sessionStorage.getItem('authRedirectPath')
      if (redirectPath && !window.location.pathname.includes(redirectPath)) {
        sessionStorage.removeItem('authRedirectPath')
        window.location.href = redirectPath
      }
    }
  }, [isAuthenticated, initialLoad])

  if (authLoading || (isAuthenticated && tenantLoading) || initialLoad) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="App">
      <Routes>
        {/* Public Routes */}
        <Route
          path="/login"
          element={!isAuthenticated ? <LoginPage /> : <Navigate to="/dashboard" replace />}
        />
        <Route
          path="/register"
          element={!isAuthenticated ? <RegisterPage /> : <Navigate to="/dashboard" replace />}
        />
        <Route
          path="/church-registration"
          element={!isAuthenticated ? <ChurchRegistrationPage /> : <Navigate to="/dashboard" replace />}
        />

        {/* Protected Routes */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="members" element={<MembersPage />} />
          <Route path="members/:id" element={<MemberDetailPage />} />
          <Route path="giving" element={<GivingPage />} />
          <Route path="donate" element={<DonationPage />} />
          <Route path="settings" element={<SettingsPage />} />
        </Route>

        {/* Catch all */}
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </div>
  )
}

export default App