import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card'
// import LoadingSpinner from '@/components/ui/LoadingSpinner'

const churchRegistrationSchema = z.object({
  // Church Information
  church: z.object({
    name: z.string().min(1, 'Church name is required'),
    subdomain: z.string().min(3, 'Subdomain must be at least 3 characters')
      .regex(/^[a-z0-9-]+$/, 'Subdomain can only contain lowercase letters, numbers, and hyphens'),
    address: z.string().min(1, 'Address is required'),
    city: z.string().min(1, 'City is required'),
    state: z.string().min(1, 'State is required'),
    postal_code: z.string().min(1, 'Postal code is required'),
    country: z.string().min(1, 'Country is required'),
    phone: z.string().min(1, 'Phone number is required'),
    email: z.string().email('Invalid email address'),
    website: z.string().url('Invalid website URL').optional().or(z.literal('')),
    description: z.string().optional(),
  }),
  // Admin Information
  admin: z.object({
    first_name: z.string().min(1, 'First name is required'),
    last_name: z.string().min(1, 'Last name is required'),
    email: z.string().email('Invalid email address'),
    password: z.string().min(8, 'Password must be at least 8 characters'),
    confirm_password: z.string().min(8, 'Please confirm your password'),
    phone: z.string().optional(),
  }).refine((data) => data.password === data.confirm_password, {
    message: "Passwords don't match",
    path: ['confirm_password'],
  }),
})

type ChurchRegistrationForm = z.infer<typeof churchRegistrationSchema>

const ChurchRegistrationPage: React.FC = () => {
  const navigate = useNavigate()
  const { registerChurch, isChurchRegistrationLoading, churchRegistrationError } = useAuth()
  const [showPassword, setShowPassword] = useState(false)

  const {
    register,
    handleSubmit,
    // control,
    formState: { errors },
  } = useForm<ChurchRegistrationForm>({
    resolver: zodResolver(churchRegistrationSchema),
    defaultValues: {
      church: {
        website: '',
        description: '',
      },
      admin: {
        phone: '',
      },
    },
  })

  const onSubmit = (data: ChurchRegistrationForm) => {
    const { admin: { confirm_password, ...adminData }, church } = data
    registerChurch({ church, admin: adminData })
  }

  React.useEffect(() => {
    if (!isChurchRegistrationLoading && !churchRegistrationError) {
      navigate('/dashboard')
    }
  }, [isChurchRegistrationLoading, churchRegistrationError, navigate])

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl w-full">
        <div className="text-center mb-8">
          <div className="mx-auto h-12 w-12 flex items-center justify-center rounded-full bg-primary">
            <span className="text-white font-bold text-xl">M</span>
          </div>
          <h2 className="mt-6 text-3xl font-extrabold text-gray-900">
            Register Your Church
          </h2>
          <p className="mt-2 text-sm text-gray-600">
            Already have an account?{' '}
            <Link
              to="/login"
              className="font-medium text-primary hover:text-primary/80"
            >
              Sign in here
            </Link>
          </p>
          {churchRegistrationError && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md max-w-md mx-auto">
              <p className="text-sm text-red-600">
                {churchRegistrationError.response?.data?.message || 'Church registration failed'}
              </p>
            </div>
          )}
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-8">
          {/* Church Information */}
          <Card>
            <CardHeader>
              <CardTitle>Church Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <Input
                  {...register('church.name')}
                  type="text"
                  label="Church name"
                  placeholder="Enter church name"
                  error={errors.church?.name?.message}
                  required
                />
                <Input
                  {...register('church.subdomain')}
                  type="text"
                  label="Subdomain"
                  placeholder="your-church"
                  error={errors.church?.subdomain?.message}
                  required
                />
              </div>

              <Input
                {...register('church.address')}
                type="text"
                label="Address"
                placeholder="Street address"
                error={errors.church?.address?.message}
                required
              />

              <div className="grid grid-cols-3 gap-4">
                <Input
                  {...register('church.city')}
                  type="text"
                  label="City"
                  placeholder="City"
                  error={errors.church?.city?.message}
                  required
                />
                <Input
                  {...register('church.state')}
                  type="text"
                  label="State/Province"
                  placeholder="State"
                  error={errors.church?.state?.message}
                  required
                />
                <Input
                  {...register('church.postal_code')}
                  type="text"
                  label="Postal code"
                  placeholder="ZIP/Postal code"
                  error={errors.church?.postal_code?.message}
                  required
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <Input
                  {...register('church.country')}
                  type="text"
                  label="Country"
                  placeholder="Country"
                  error={errors.church?.country?.message}
                  required
                />
                <Input
                  {...register('church.phone')}
                  type="tel"
                  label="Church phone"
                  placeholder="(555) 123-4567"
                  error={errors.church?.phone?.message}
                  required
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <Input
                  {...register('church.email')}
                  type="email"
                  label="Church email"
                  placeholder="church@example.com"
                  error={errors.church?.email?.message}
                  required
                />
                <Input
                  {...register('church.website')}
                  type="url"
                  label="Website (optional)"
                  placeholder="https://your-church.com"
                  error={errors.church?.website?.message}
                />
              </div>

              <Input
                {...register('church.description')}
                type="text"
                label="Description (optional)"
                placeholder="Tell us about your church..."
                error={errors.church?.description?.message}
              />
            </CardContent>
          </Card>

          {/* Admin Information */}
          <Card>
            <CardHeader>
              <CardTitle>Administrator Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <Input
                  {...register('admin.first_name')}
                  type="text"
                  label="First name"
                  placeholder="Enter first name"
                  error={errors.admin?.first_name?.message}
                  required
                />
                <Input
                  {...register('admin.last_name')}
                  type="text"
                  label="Last name"
                  placeholder="Enter last name"
                  error={errors.admin?.last_name?.message}
                  required
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <Input
                  {...register('admin.email')}
                  type="email"
                  label="Email address"
                  placeholder="admin@example.com"
                  error={errors.admin?.email?.message}
                  required
                />
                <Input
                  {...register('admin.phone')}
                  type="tel"
                  label="Phone number (optional)"
                  placeholder="(555) 123-4567"
                  error={errors.admin?.phone?.message}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <Input
                  {...register('admin.password')}
                  type={showPassword ? 'text' : 'password'}
                  label="Password"
                  placeholder="Create a password"
                  error={errors.admin?.password?.message}
                  required
                />
                <Input
                  {...register('admin.confirm_password')}
                  type={showPassword ? 'text' : 'password'}
                  label="Confirm password"
                  placeholder="Confirm your password"
                  error={errors.admin?.confirm_password?.message}
                  required
                />
              </div>

              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="show-password"
                  checked={showPassword}
                  onChange={(e) => setShowPassword(e.target.checked)}
                  className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
                />
                <label htmlFor="show-password" className="ml-2 block text-sm text-gray-900">
                  Show password
                </label>
              </div>
            </CardContent>
          </Card>

          {/* Submit Button */}
          <div className="text-center">
            <Button
              type="submit"
              className="w-full max-w-md"
              loading={isChurchRegistrationLoading}
              disabled={isChurchRegistrationLoading}
            >
              Register Church
            </Button>

            <div className="mt-4 text-sm text-gray-600">
              By registering, you agree to our{' '}
              <a href="#" className="text-primary hover:text-primary/80">
                Terms of Service
              </a>{' '}
              and{' '}
              <a href="#" className="text-primary hover:text-primary/80">
                Privacy Policy
              </a>
            </div>
          </div>
        </form>
      </div>
    </div>
  )
}

export default ChurchRegistrationPage