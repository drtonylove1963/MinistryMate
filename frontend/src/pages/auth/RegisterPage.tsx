import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
// import { Card, CardContent } from '@/components/ui/Card'
// import LoadingSpinner from '@/components/ui/LoadingSpinner'

const registerSchema = z.object({
  first_name: z.string().min(1, 'First name is required'),
  last_name: z.string().min(1, 'Last name is required'),
  email: z.string().email('Invalid email address'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
  confirm_password: z.string().min(8, 'Please confirm your password'),
  phone: z.string().optional(),
}).refine((data) => data.password === data.confirm_password, {
  message: "Passwords don't match",
  path: ['confirm_password'],
})

type RegisterForm = z.infer<typeof registerSchema>

const RegisterPage: React.FC = () => {
  const navigate = useNavigate()
  const { register, isRegisterLoading, registerError } = useAuth()

  const {
    register: registerField,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterForm>({
    resolver: zodResolver(registerSchema),
  })

  const onSubmit = (data: RegisterForm) => {
    const { confirm_password, ...registerData } = data
    register(registerData)
  }

  React.useEffect(() => {
    if (!isRegisterLoading && !registerError) {
      navigate('/dashboard')
    }
  }, [isRegisterLoading, registerError, navigate])

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div>
          <div className="mx-auto h-12 w-12 flex items-center justify-center rounded-full bg-primary">
            <span className="text-white font-bold text-xl">M</span>
          </div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            Create your account
          </h2>
          <p className="mt-2 text-center text-sm text-gray-600">
            Already have an account?{' '}
            <Link
              to="/login"
              className="font-medium text-primary hover:text-primary/80"
            >
              Sign in here
            </Link>
          </p>
          {registerError && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
              <p className="text-sm text-red-600">
                {registerError.response?.data?.message || 'Registration failed'}
              </p>
            </div>
          )}
        </div>

        <form className="mt-8 space-y-6" onSubmit={handleSubmit(onSubmit)}>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <Input
                {...registerField('first_name')}
                type="text"
                label="First name"
                placeholder="Enter your first name"
                error={errors.first_name?.message}
                autoComplete="given-name"
              />
              <Input
                {...registerField('last_name')}
                type="text"
                label="Last name"
                placeholder="Enter your last name"
                error={errors.last_name?.message}
                autoComplete="family-name"
              />
            </div>

            <Input
              {...registerField('email')}
              type="email"
              label="Email address"
              placeholder="Enter your email"
              error={errors.email?.message}
              autoComplete="email"
            />

            <Input
              {...registerField('phone')}
              type="tel"
              label="Phone number"
              placeholder="Enter your phone number"
              error={errors.phone?.message}
              autoComplete="tel"
            />

            <Input
              {...registerField('password')}
              type="password"
              label="Password"
              placeholder="Create a password"
              error={errors.password?.message}
              autoComplete="new-password"
            />

            <Input
              {...registerField('confirm_password')}
              type="password"
              label="Confirm password"
              placeholder="Confirm your password"
              error={errors.confirm_password?.message}
              autoComplete="new-password"
            />
          </div>

          <Button
            type="submit"
            className="w-full"
            loading={isRegisterLoading}
            disabled={isRegisterLoading}
          >
            Create account
          </Button>

          <div className="text-center">
            <p className="text-sm text-gray-600">
              By creating an account, you agree to our{' '}
              <a href="#" className="text-primary hover:text-primary/80">
                Terms of Service
              </a>{' '}
              and{' '}
              <a href="#" className="text-primary hover:text-primary/80">
                Privacy Policy
              </a>
            </p>
          </div>
        </form>
      </div>
    </div>
  )
}

export default RegisterPage