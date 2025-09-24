import React, { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { DollarSign, User, Heart } from 'lucide-react'
import { Button } from '@/components/ui/Button'

import { Modal, ModalHeader, ModalBody, ModalFooter } from '@/components/ui/Modal'
import { api } from '@/lib/api'
import { useAuthStore } from '@/store/authStore'
import { useTenantStore } from '@/store/tenantStore'
import { Donation } from '@/types/donation'

const donationSchema = z.object({
  amount: z.number().min(1, 'Amount must be greater than 0'),
  donation_type: z.enum(['one_time', 'recurring', 'pledge']),
  payment_method: z.enum(['credit_card', 'debit_card', 'bank_account', 'paypal', 'apple_pay', 'google_pay', 'ach', 'wire_transfer', 'check', 'cash']),
  frequency: z.enum(['one_time', 'weekly', 'bi_weekly', 'monthly', 'quarterly']),
  campaign_id: z.string().optional(),
  designation: z.string().optional(),
  is_anonymous: z.boolean().default(false),
  donor_name: z.string().optional(),
  donor_email: z.string().email().optional(),
  donor_phone: z.string().optional(),
  notes: z.string().optional(),
})

type DonationFormData = z.infer<typeof donationSchema>

interface DonationFormProps {
  isOpen: boolean
  onClose: () => void
  onSuccess?: (donation: Donation) => void
  donation?: Donation
  campaignId?: string
  className?: string
}

const DonationForm: React.FC<DonationFormProps> = ({
  isOpen,
  onClose,
  onSuccess,
  donation,
  campaignId,
  className,
}) => {
  const [loading, setLoading] = useState(false)
  const { church } = useTenantStore()
  const { user } = useAuthStore()

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
    reset,
  } = useForm<DonationFormData>({
    resolver: zodResolver(donationSchema),
    defaultValues: donation ? {
      amount: Number(donation.amount),
      donation_type: donation.donation_type,
      payment_method: donation.payment_method?.method_type || 'credit_card',
      frequency: 'one_time',
      is_anonymous: donation.is_anonymous,
      campaign_id: donation.campaign_id?.toString(),
    } : {
      amount: 0,
      donation_type: 'one_time',
      payment_method: 'credit_card',
      frequency: 'one_time',
      is_anonymous: false,
      campaign_id: campaignId,
    },
  })

  const watchedAmount = watch('amount')
  const watchedIsAnonymous = watch('is_anonymous')

  const quickAmounts = [10, 25, 50, 100, 250, 500]

  const onSubmit = async (data: DonationFormData) => {
    try {
      setLoading(true)
      const endpoint = donation ? `/donations/${donation.id}` : '/donations'
      const method = donation ? 'put' : 'post'

      const response = await api[method](endpoint, {
        ...data,
        church_id: church?.id,
        user_id: user?.id,
      })

      onSuccess?.(response.data)
      onClose()
      reset()
    } catch (error) {
      console.error('Error processing donation:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal isOpen={isOpen} onClose={onClose} className={className}>
      <ModalHeader>
        {donation ? 'Edit Donation' : 'Make a Donation'}
      </ModalHeader>
      <ModalBody>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          <div>
            <label className="block text-sm font-medium mb-2">
              Donation Amount *
            </label>
            <div className="relative">
              <DollarSign className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="number"
                step="0.01"
                min="0.01"
                {...register('amount', { valueAsNumber: true })}
                className="w-full pl-10 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary text-lg"
                placeholder="0.00"
              />
            </div>
            {errors.amount && (
              <p className="text-red-500 text-sm mt-1">{errors.amount.message}</p>
            )}

            <div className="flex flex-wrap gap-2 mt-3">
              {quickAmounts.map((amount) => (
                <button
                  key={amount}
                  type="button"
                  onClick={() => setValue('amount', amount)}
                  className={`px-3 py-1 rounded-lg text-sm font-medium transition-colors ${
                    watchedAmount === amount
                      ? 'bg-primary text-primary-foreground'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  ${amount}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Donation Type *
            </label>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              {[
                { value: 'one_time', label: 'One Time', icon: '💰' },
                { value: 'recurring', label: 'Recurring', icon: '🔄' },
                { value: 'pledge', label: 'Pledge', icon: '📋' },
              ].map((type) => (
                <label
                  key={type.value}
                  className={`flex items-center gap-2 p-3 border rounded-lg cursor-pointer transition-colors ${
                    watch('donation_type') === type.value
                      ? 'border-primary bg-primary/5'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <input
                    type="radio"
                    value={type.value}
                    {...register('donation_type')}
                    className="sr-only"
                  />
                  <span className="text-lg">{type.icon}</span>
                  <span className="text-sm font-medium">{type.label}</span>
                </label>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Frequency *
            </label>
            <div className="flex gap-3">
              {[
                { value: 'one_time', label: 'One Time' },
                { value: 'weekly', label: 'Weekly' },
                { value: 'monthly', label: 'Monthly' },
              ].map((freq) => (
                <label
                  key={freq.value}
                  className={`flex items-center gap-2 px-4 py-2 border rounded-lg cursor-pointer transition-colors ${
                    watch('frequency') === freq.value
                      ? 'border-primary bg-primary/5'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <input
                    type="radio"
                    value={freq.value}
                    {...register('frequency')}
                    className="sr-only"
                  />
                  <span className="text-sm font-medium">{freq.label}</span>
                </label>
              ))}
            </div>
          </div>

          <div>
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                {...register('is_anonymous')}
                className="rounded border-gray-300 text-primary focus:ring-primary"
              />
              <span className="text-sm font-medium">Make this donation anonymous</span>
            </label>
          </div>

          {!watchedIsAnonymous && (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">
                  Donor Name {!user && '*'}
                </label>
                <div className="relative">
                  <User className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                  <input
                    {...register('donor_name')}
                    className="w-full pl-10 pr-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                    placeholder="John Doe"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Email {!user && '*'}
                </label>
                <input
                  {...register('donor_email')}
                  type="email"
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                  placeholder="john@example.com"
                />
                {errors.donor_email && (
                  <p className="text-red-500 text-sm mt-1">{errors.donor_email.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Phone
                </label>
                <input
                  {...register('donor_phone')}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                  placeholder="+1 (555) 123-4567"
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-sm font-medium mb-2">
              Payment Method *
            </label>
            <select
              {...register('payment_method')}
              className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
            >
              <option value="credit_card">Credit Card</option>
              <option value="debit_card">Debit Card</option>
              <option value="bank_account">Bank Account</option>
              <option value="paypal">PayPal</option>
              <option value="apple_pay">Apple Pay</option>
              <option value="google_pay">Google Pay</option>
              <option value="ach">ACH Transfer</option>
              <option value="wire_transfer">Wire Transfer</option>
              <option value="check">Check</option>
              <option value="cash">Cash</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Designation (Optional)
            </label>
            <input
              {...register('designation')}
              className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
              placeholder="Specific fund or purpose"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Notes (Optional)
            </label>
            <textarea
              {...register('notes')}
              rows={3}
              className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
              placeholder="Any additional notes about this donation..."
            />
          </div>
        </form>
      </ModalBody>
      <ModalFooter>
        <Button variant="outline" onClick={onClose}>
          Cancel
        </Button>
        <Button
          type="submit"
          loading={loading}
          disabled={loading}
          className="bg-primary hover:bg-primary/90"
        >
          <Heart className="h-4 w-4 mr-2" />
          {donation ? 'Update' : 'Complete'} Donation
        </Button>
      </ModalFooter>
    </Modal>
  )
}

export default DonationForm