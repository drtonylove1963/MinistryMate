import React, { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import {
  Church,
  MapPin,
  Phone,
  Mail,
  Globe,
  Upload,
  Check,
  X
} from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Modal, ModalHeader, ModalBody, ModalFooter } from '@/components/ui/Modal'
import { api } from '@/lib/api'
import { useAuthStore } from '@/store/authStore'
import { useNavigate } from 'react-router-dom'

const churchRegistrationSchema = z.object({
  church_name: z.string().min(2, 'Church name is required'),
  church_subdomain: z.string().min(2, 'Church subdomain is required')
    .regex(/^[a-z0-9-]+$/, 'Subdomain can only contain lowercase letters, numbers, and hyphens'),
  description: z.string().min(10, 'Description must be at least 10 characters'),
  address: z.string().min(5, 'Address is required'),
  city: z.string().min(2, 'City is required'),
  state: z.string().min(2, 'State is required'),
  zip_code: z.string().min(5, 'ZIP code is required'),
  country: z.string().min(2, 'Country is required'),
  phone: z.string().min(10, 'Phone number is required'),
  email: z.string().email('Valid email is required'),
  website: z.string().url('Valid website URL is required').optional().or(z.literal('')),
  denomination: z.string().min(2, 'Denomination is required'),
  church_size: z.enum(['small', 'medium', 'large', 'mega']),
  service_times: z.array(z.string()).min(1, 'At least one service time is required'),
  senior_pastor: z.string().min(2, 'Senior pastor name is required'),
  social_media: z.object({
    facebook: z.string().url().optional().or(z.literal('')),
    twitter: z.string().url().optional().or(z.literal('')),
    instagram: z.string().url().optional().or(z.literal('')),
    youtube: z.string().url().optional().or(z.literal('')),
  }).optional(),
  logo: z.string().optional(),
  agree_to_terms: z.boolean().refine(val => val === true, 'You must agree to the terms and conditions'),
})

type ChurchRegistrationData = z.infer<typeof churchRegistrationSchema>

interface ChurchRegistrationFormProps {
  isOpen: boolean
  onClose: () => void
  onSuccess?: () => void
  className?: string
}

const ChurchRegistrationForm: React.FC<ChurchRegistrationFormProps> = ({
  isOpen,
  onClose,
  onSuccess,
  className,
}) => {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [serviceTime, setServiceTime] = useState('')
  const [serviceTimes, setServiceTimes] = useState<string[]>([])
  const [logoPreview, setLogoPreview] = useState<string | null>(null)
  const { user } = useAuthStore()
  const navigate = useNavigate()

  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
    setValue,
  } = useForm<ChurchRegistrationData>({
    resolver: zodResolver(churchRegistrationSchema),
    defaultValues: {
      service_times: [],
      social_media: {
        facebook: '',
        twitter: '',
        instagram: '',
        youtube: '',
      },
    },
  })


  const addServiceTime = () => {
    if (serviceTime.trim() && !serviceTimes.includes(serviceTime.trim())) {
      const newTimes = [...serviceTimes, serviceTime.trim()]
      setServiceTimes(newTimes)
      setValue('service_times', newTimes)
      setServiceTime('')
    }
  }

  const removeServiceTime = (time: string) => {
    const newTimes = serviceTimes.filter(t => t !== time)
    setServiceTimes(newTimes)
    setValue('service_times', newTimes)
  }

  const handleLogoUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = (e) => {
        setLogoPreview(e.target?.result as string)
        setValue('logo', e.target?.result as string)
      }
      reader.readAsDataURL(file)
    }
  }

  const onSubmit = async (data: ChurchRegistrationData) => {
    try {
      setLoading(true)
      setError(null)

      const response = await api.post('/churches/register', {
        ...data,
        admin_user_id: user?.id,
      })

      const { access_token, refresh_token } = response.data

      if (access_token && refresh_token && user) {
        useAuthStore.getState().login(user, {
          access_token,
          refresh_token,
          token_type: 'Bearer',
          expires_in: 3600
        })
      }

      reset()
      setServiceTimes([])
      setLogoPreview(null)
      onSuccess?.()
      onClose()
      navigate('/dashboard')
    } catch (err: any) {
      setError(err.response?.data?.message || 'Church registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal isOpen={isOpen} onClose={onClose} className={className}>
      <ModalHeader>
        Register Your Church
      </ModalHeader>
      <ModalBody>
        <div className="max-h-96 overflow-y-auto">
          {error && (
            <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-sm text-red-600">{error}</p>
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Church Name *
              </label>
              <div className="relative">
                <Church className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                <input
                  {...register('church_name')}
                  type="text"
                  className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                  placeholder="First Community Church"
                />
              </div>
              {errors.church_name && (
                <p className="mt-1 text-sm text-red-600">{errors.church_name.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Church Subdomain *
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <span className="text-gray-500 text-sm">https://</span>
                </div>
                <input
                  {...register('church_subdomain')}
                  type="text"
                  className="w-full pl-20 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                  placeholder="yourchurch"
                />
                <div className="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none">
                  <span className="text-gray-500 text-sm">.ministrymate.com</span>
                </div>
              </div>
              {errors.church_subdomain && (
                <p className="mt-1 text-sm text-red-600">{errors.church_subdomain.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Description *
              </label>
              <textarea
                {...register('description')}
                rows={3}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                placeholder="Tell us about your church's mission, vision, and community..."
              />
              {errors.description && (
                <p className="mt-1 text-sm text-red-600">{errors.description.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Church Address *
              </label>
              <div className="space-y-3">
                <div className="relative">
                  <MapPin className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                  <input
                    {...register('address')}
                    type="text"
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="123 Main Street"
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <input
                    {...register('city')}
                    type="text"
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="City"
                  />
                  <input
                    {...register('state')}
                    type="text"
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="State"
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <input
                    {...register('zip_code')}
                    type="text"
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="ZIP Code"
                  />
                  <input
                    {...register('country')}
                    type="text"
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="Country"
                  />
                </div>
              </div>
              {errors.address && (
                <p className="mt-1 text-sm text-red-600">{errors.address.message}</p>
              )}
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Phone *
                </label>
                <div className="relative">
                  <Phone className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                  <input
                    {...register('phone')}
                    type="tel"
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="+1 (555) 123-4567"
                  />
                </div>
                {errors.phone && (
                  <p className="mt-1 text-sm text-red-600">{errors.phone.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email *
                </label>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                  <input
                    {...register('email')}
                    type="email"
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="church@example.com"
                  />
                </div>
                {errors.email && (
                  <p className="mt-1 text-sm text-red-600">{errors.email.message}</p>
                )}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Website
                </label>
                <div className="relative">
                  <Globe className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                  <input
                    {...register('website')}
                    type="url"
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="https://yourchurch.com"
                  />
                </div>
                {errors.website && (
                  <p className="mt-1 text-sm text-red-600">{errors.website.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Denomination *
                </label>
                <input
                  {...register('denomination')}
                  type="text"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                  placeholder="Non-Denominational"
                />
                {errors.denomination && (
                  <p className="mt-1 text-sm text-red-600">{errors.denomination.message}</p>
                )}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Church Size *
                </label>
                <select
                  {...register('church_size')}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                >
                  <option value="">Select size</option>
                  <option value="small">Small (&lt;100)</option>
                  <option value="medium">Medium (100-500)</option>
                  <option value="large">Large (500-2000)</option>
                  <option value="mega">Mega (&gt;2000)</option>
                </select>
                {errors.church_size && (
                  <p className="mt-1 text-sm text-red-600">{errors.church_size.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Senior Pastor *
                </label>
                <input
                  {...register('senior_pastor')}
                  type="text"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                  placeholder="Dr. John Smith"
                />
                {errors.senior_pastor && (
                  <p className="mt-1 text-sm text-red-600">{errors.senior_pastor.message}</p>
                )}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Service Times *
              </label>
              <div className="flex gap-2 mb-2">
                <input
                  type="text"
                  value={serviceTime}
                  onChange={(e) => setServiceTime(e.target.value)}
                  placeholder="Sunday 10:00 AM"
                  className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                  onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addServiceTime())}
                />
                <Button
                  type="button"
                  onClick={addServiceTime}
                  className="px-4 py-2"
                >
                  Add
                </Button>
              </div>
              <div className="flex flex-wrap gap-2">
                {serviceTimes.map((time, index) => (
                  <div
                    key={index}
                    className="flex items-center gap-1 bg-primary/10 text-primary px-3 py-1 rounded-full text-sm"
                  >
                    <span>{time}</span>
                    <button
                      type="button"
                      onClick={() => removeServiceTime(time)}
                      className="hover:text-primary/80"
                    >
                      <X className="h-3 w-3" />
                    </button>
                  </div>
                ))}
              </div>
              {errors.service_times && (
                <p className="mt-1 text-sm text-red-600">{errors.service_times.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Church Logo
              </label>
              <div className="flex items-center gap-4">
                <div className="w-20 h-20 bg-gray-100 rounded-lg flex items-center justify-center">
                  {logoPreview ? (
                    <img
                      src={logoPreview}
                      alt="Logo preview"
                      className="w-full h-full object-cover rounded-lg"
                    />
                  ) : (
                    <Church className="h-8 w-8 text-gray-400" />
                  )}
                </div>
                <div>
                  <label className="cursor-pointer">
                    <div className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50">
                      <Upload className="h-4 w-4" />
                      <span className="text-sm">Upload Logo</span>
                    </div>
                    <input
                      type="file"
                      accept="image/*"
                      onChange={handleLogoUpload}
                      className="hidden"
                    />
                  </label>
                  <p className="text-xs text-gray-500 mt-1">
                    PNG, JPG up to 5MB
                  </p>
                </div>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Social Media (Optional)
              </label>
              <div className="space-y-3">
                <input
                  {...register('social_media.facebook')}
                  type="url"
                  placeholder="Facebook URL"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                />
                <input
                  {...register('social_media.instagram')}
                  type="url"
                  placeholder="Instagram URL"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                />
                <input
                  {...register('social_media.youtube')}
                  type="url"
                  placeholder="YouTube URL"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                />
              </div>
            </div>

            <div>
              <label className="flex items-start">
                <input
                  type="checkbox"
                  {...register('agree_to_terms')}
                  className="mt-1 h-4 w-4 text-primary border-gray-300 rounded focus:ring-primary"
                />
                <span className="ml-2 text-sm text-gray-600">
                  I agree to the{' '}
                  <a href="/terms" className="text-primary hover:text-primary/80">
                    Terms of Service
                  </a>{' '}
                  and{' '}
                  <a href="/privacy" className="text-primary hover:text-primary/80">
                    Privacy Policy
                  </a>
                </span>
              </label>
              {errors.agree_to_terms && (
                <p className="mt-1 text-sm text-red-600">{errors.agree_to_terms.message}</p>
              )}
            </div>
          </form>
        </div>
      </ModalBody>
      <ModalFooter>
        <Button variant="outline" onClick={onClose}>
          Cancel
        </Button>
        <Button
          onClick={handleSubmit(onSubmit)}
          loading={loading}
          disabled={loading}
        >
          <Check className="h-4 w-4 mr-2" />
          Register Church
        </Button>
      </ModalFooter>
    </Modal>
  )
}

export default ChurchRegistrationForm