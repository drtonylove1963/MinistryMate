import React, { useState, useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Eye, EyeOff, Mail, Lock, Church, AlertCircle, Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Checkbox } from '@/components/ui/Checkbox'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'
import { useTenant } from '@/hooks/useTenant'
import { useBranding } from '@/hooks/useBranding'

const loginSchema = z.object({
  email: z.string().email('Please enter a valid email address'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
  rememberMe: z.boolean().default(false),
})

type LoginForm = z.infer<typeof loginSchema>

interface LoginFormProps {
  onSuccess?: () => void
  onError?: (error: string) => void
  showRegisterLink?: boolean
  showForgotPasswordLink?: boolean
  showChurchRegistrationLink?: boolean
  className?: string
  redirectPath?: string
}

const LoginForm: React.FC<LoginFormProps> = ({
  onSuccess,
  onError,
  showRegisterLink = true,
  showForgotPasswordLink = true,
  showChurchRegistrationLink = true,
  className = '',
  redirectPath,
}) => {
  const [showPassword, setShowPassword] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const navigate = useNavigate()
  const {
    login,
    isLoginLoading,
    loginError,
    isAuthenticated,
    user
  } = useAuth()
  const { church } = useTenant()
  const { branding, isBrandingApplied } = useBranding()

  const {
    register,
    handleSubmit,
    formState: { errors, isValid },
    watch,
  } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
    mode: 'onChange',
  })

  const watchedEmail = watch('email')
  const watchedPassword = watch('password')

  // Handle authentication state changes
  useEffect(() => {
    if (isAuthenticated && user) {
      // Auto-redirect to dashboard or specified path
      if (redirectPath) {
        navigate(redirectPath)
      } else if (user.role === 'church_admin' || user.role === 'super_admin') {
        navigate('/admin/dashboard')
      } else {
        navigate('/dashboard')
      }
      onSuccess?.()
    }
  }, [isAuthenticated, user, navigate, redirectPath, onSuccess])

  // Handle login errors from useAuth hook
  useEffect(() => {
    if (loginError) {
      const errorMessage = loginError.response?.data?.message ||
                          loginError.response?.data?.error ||
                          loginError.message ||
                          'Login failed. Please try again.'
      setError(errorMessage)
      onError?.(errorMessage)
    }
  }, [loginError, onError])

  const onSubmit = async (data: LoginForm) => {
    setIsSubmitting(true)
    setError(null)

    try {
      // Store redirect path for after login
      if (redirectPath) {
        sessionStorage.setItem('authRedirectPath', redirectPath)
      }

      await login({
        email: data.email,
        password: data.password,
        remember_me: data.rememberMe,
      })
    } catch (err: any) {
      // Error is handled by the useEffect above
    } finally {
      setIsSubmitting(false)
    }
  }

  // Handle keyboard shortcuts
  useEffect(() => {
    const handleKeyPress = (event: KeyboardEvent) => {
      // Clear error on Escape key
      if (event.key === 'Escape' && error) {
        setError(null)
      }
    }

    document.addEventListener('keydown', handleKeyPress)
    return () => {
      document.removeEventListener('keydown', handleKeyPress)
    }
  }, [error])

  const handleSocialLogin = (provider: 'google' | 'facebook' | 'apple') => {
    // Store redirect path for after social login
    if (redirectPath) {
      sessionStorage.setItem('authRedirectPath', redirectPath)
    }
    // Handle social login redirection
    window.location.href = `/api/auth/${provider}`
  }

  return (
    <Card className={`w-full max-w-md mx-auto ${className}`} role="main" aria-label="Login form">
      <CardHeader className="text-center">
        <div className="mx-auto mb-4">
          {branding?.logo_url ? (
            <img
              src={branding.logo_url}
              alt={church?.name || 'Church Logo'}
              className="h-16 w-16 mx-auto rounded-lg object-contain"
            />
          ) : (
            <div
              className="h-16 w-16 mx-auto rounded-lg flex items-center justify-center"
              style={{ backgroundColor: branding?.primary_color || '#2563eb' }}
            >
              <Church className="h-8 w-8 text-white" />
            </div>
          )}
        </div>

        <CardTitle className="text-2xl font-bold">
          Welcome Back
        </CardTitle>

        {church && (
          <p className="text-gray-600 mt-2">
            Sign in to {church.name}
          </p>
        )}
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Error Display */}
        {error && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-md flex items-start space-x-2">
            <AlertCircle className="h-4 w-4 text-red-600 mt-0.5 flex-shrink-0" />
            <p className="text-sm text-red-600">{error}</p>
          </div>
        )}

        {/* Login Form */}
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <Input
            {...register('email')}
            type="email"
            label="Email Address"
            placeholder="Enter your email"
            error={errors.email?.message}
            autoComplete="email"
            disabled={isLoginLoading || isSubmitting}
            required
            leftIcon={<Mail className="h-4 w-4 text-gray-400" />}
            aria-invalid={!!errors.email}
            aria-describedby={errors.email ? "email-error" : undefined}
          />
          {errors.email && (
            <p id="email-error" className="text-sm text-red-600 mt-1">
              {errors.email.message}
            </p>
          )}

          <Input
            {...register('password')}
            type={showPassword ? 'text' : 'password'}
            label="Password"
            placeholder="Enter your password"
            error={errors.password?.message}
            autoComplete="current-password"
            disabled={isLoginLoading || isSubmitting}
            required
            leftIcon={<Lock className="h-4 w-4 text-gray-400" />}
            rightIcon={
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="text-gray-400 hover:text-gray-600 focus:outline-none"
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? (
                  <EyeOff className="h-4 w-4" />
                ) : (
                  <Eye className="h-4 w-4" />
                )}
              </button>
            }
            aria-invalid={!!errors.password}
            aria-describedby={errors.password ? "password-error" : undefined}
          />
          {errors.password && (
            <p id="password-error" className="text-sm text-red-600 mt-1">
              {errors.password.message}
            </p>
          )}

          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Checkbox
                {...register('rememberMe')}
                id="rememberMe"
                disabled={isLoginLoading || isSubmitting}
              />
              <label
                htmlFor="rememberMe"
                className="text-sm text-gray-700 cursor-pointer select-none"
              >
                Remember me
              </label>
            </div>

            {showForgotPasswordLink && (
              <Link
                to="/forgot-password"
                className="text-sm text-primary hover:text-primary/80 font-medium"
              >
                Forgot password?
              </Link>
            )}
          </div>

          <Button
            type="submit"
            className="w-full"
            loading={isLoginLoading || isSubmitting}
            disabled={!isValid || !watchedEmail || !watchedPassword || (isLoginLoading || isSubmitting)}
          >
            {isLoginLoading || isSubmitting ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Signing in...
              </>
            ) : (
              'Sign In'
            )}
          </Button>
        </form>

        {/* Social Login */}
        <div className="relative">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t border-gray-300" />
          </div>
          <div className="relative flex justify-center text-sm">
            <span className="px-2 bg-white text-gray-500">Or continue with</span>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-3">
          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={() => handleSocialLogin('google')}
            disabled={isLoginLoading || isSubmitting}
          >
            <svg className="w-4 h-4" viewBox="0 0 24 24">
              <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
              <path fill="currentColor" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
              <path fill="currentColor" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
              <path fill="currentColor" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
            </svg>
          </Button>

          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={() => handleSocialLogin('facebook')}
            disabled={isLoginLoading || isSubmitting}
          >
            <svg className="w-4 h-4" viewBox="0 0 24 24" fill="currentColor">
              <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/>
            </svg>
          </Button>

          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={() => handleSocialLogin('apple')}
            disabled={isLoginLoading || isSubmitting}
          >
            <svg className="w-4 h-4" viewBox="0 0 24 24" fill="currentColor">
              <path d="M17.05 20.28c-.98.95-2.05.8-3.08.35-1.09-.46-2.09-.48-3.24 0-1.44.62-2.2.44-3.06-.35C5.28 17.75 4 14.29 4 10.27 4 4.84 7.8 1.39 12.44 1.39c1.66 0 3.35.73 4.5 1.91 1.18-1.14 2.97-1.93 4.7-1.86 3.84.15 6.75 2.67 6.88 7.26.06 2.01-.25 3.97-.85 5.88-.25.82-.56 1.64-.92 2.43-.25.53-.55 1.05-.87 1.55-.25.4-.59.76-.99 1.06-.25.2-.56.35-.89.35zm-5.03-18.1c.09 1.3-.36 2.39-1.11 3.33-.87 1.08-2.05 1.56-3.21 1.48-.15-1.34.38-2.47 1.15-3.34.85-.97 1.99-1.53 3.17-1.47z"/>
            </svg>
          </Button>
        </div>

        {/* Additional Links */}
        <div className="space-y-3 text-center">
          {showRegisterLink && (
            <p className="text-sm text-gray-600">
              Don't have an account?{' '}
              <Link
                to="/register"
                className="font-medium text-primary hover:text-primary/80"
              >
                Create account
              </Link>
            </p>
          )}

          {showChurchRegistrationLink && (
            <p className="text-sm text-gray-600">
              Are you a church administrator?{' '}
              <Link
                to="/church-registration"
                className="font-medium text-primary hover:text-primary/80"
              >
                Register your church
              </Link>
            </p>
          )}

          <div className="flex items-center justify-center space-x-4 text-xs text-gray-500">
            <Link
              to="/privacy"
              className="hover:text-gray-700"
            >
              Privacy Policy
            </Link>
            <span>•</span>
            <Link
              to="/terms"
              className="hover:text-gray-700"
            >
              Terms of Service
            </Link>
          </div>
        </div>

        {/* Loading State */}
        {isLoginLoading && (
          <div className="flex items-center justify-center space-x-2 text-sm text-gray-600">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>Authenticating...</span>
          </div>
        )}

        {/* Quick Access */}
        {church && (
          <div className="border-t pt-4">
            <p className="text-xs text-gray-500 text-center">
              Signing in as member of {church.name}
            </p>
          </div>
        )}

        {/* Session Info */}
        {isBrandingApplied && (
          <div className="text-xs text-gray-500 text-center">
            Secure connection to {church?.name || 'your church'}
          </div>
        )}
      </CardContent>
    </Card>
  )
}

export default LoginForm