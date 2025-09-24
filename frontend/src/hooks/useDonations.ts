import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '@/lib/api'
import {
  DonationCreate,
  DonationUpdate,
  DonationListFilter,
  DonationAnalytics,
} from '@/types/donation'
import toast from 'react-hot-toast'

// Donation CRUD operations
export const useDonations = (filters?: DonationListFilter) => {
  const queryClient = useQueryClient()

  // Get donations with filters
  const {
    data: donationsData,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['donations', filters],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (filters) {
        Object.entries(filters).forEach(([key, value]) => {
          if (value !== undefined && value !== null) {
            params.append(key, String(value))
          }
        })
      }

      const response = await api.get(`/donations?${params.toString()}`)
      return response.data
    },
    placeholderData: (previousData) => previousData,
  })

  // Create donation mutation
  const createDonationMutation = useMutation({
    mutationFn: async (donationData: DonationCreate) => {
      const response = await api.post('/donations', donationData)
      return response.data
    },
    onSuccess: () => {
      toast.success('Donation processed successfully!')
      queryClient.invalidateQueries({ queryKey: ['donations'] })
      queryClient.invalidateQueries({ queryKey: ['donations', 'analytics'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to process donation')
    },
  })

  // Update donation mutation
  const updateDonationMutation = useMutation({
    mutationFn: async ({ id, data }: { id: number; data: DonationUpdate }) => {
      const response = await api.put(`/donations/${id}`, data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Donation updated successfully!')
      queryClient.invalidateQueries({ queryKey: ['donations'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to update donation')
    },
  })

  // Delete donation mutation
  const deleteDonationMutation = useMutation({
    mutationFn: async (id: number) => {
      const response = await api.delete(`/donations/${id}`)
      return response.data
    },
    onSuccess: () => {
      toast.success('Donation deleted successfully!')
      queryClient.invalidateQueries({ queryKey: ['donations'] })
      queryClient.invalidateQueries({ queryKey: ['donations', 'analytics'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to delete donation')
    },
  })

  // Generate receipt mutation
  const generateReceiptMutation = useMutation({
    mutationFn: async (id: number) => {
      const response = await api.post(`/donations/${id}/receipt`)
      return response.data
    },
    onSuccess: () => {
      toast.success('Receipt generated successfully!')
      queryClient.invalidateQueries({ queryKey: ['donations'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to generate receipt')
    },
  })

  return {
    // Data
    donations: donationsData?.items || [],
    pagination: {
      total: donationsData?.total || 0,
      page: donationsData?.page || 1,
      size: donationsData?.size || 10,
      pages: donationsData?.pages || 1,
    },
    isLoading,
    error,

    // Mutations
    createDonation: createDonationMutation.mutate,
    updateDonation: updateDonationMutation.mutate,
    deleteDonation: deleteDonationMutation.mutate,
    generateReceipt: generateReceiptMutation.mutate,

    // Loading states
    isCreating: createDonationMutation.isPending,
    isUpdating: updateDonationMutation.isPending,
    isDeleting: deleteDonationMutation.isPending,
    isGeneratingReceipt: generateReceiptMutation.isPending,

    // Error states
    createError: createDonationMutation.error,
    updateError: updateDonationMutation.error,
    deleteError: deleteDonationMutation.error,
    generateReceiptError: generateReceiptMutation.error,
  }
}

// Donation analytics
export const useDonationAnalytics = (dateRange?: { start: string; end: string }) => {
  const {
    data: analytics,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['donations', 'analytics', dateRange],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (dateRange) {
        if (dateRange.start) params.append('start_date', dateRange.start)
        if (dateRange.end) params.append('end_date', dateRange.end)
      }

      const response = await api.get(`/donations/analytics?${params.toString()}`)
      return response.data
    },
  })

  return {
    analytics: analytics || {} as DonationAnalytics,
    isLoading,
    error,
  }
}

// Recurring donations
export const useRecurringDonations = () => {
  const queryClient = useQueryClient()

  const {
    data: recurringDonations,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['recurring-donations'],
    queryFn: async () => {
      const response = await api.get('/recurring-donations')
      return response.data
    },
  })

  // Create recurring donation mutation
  const createRecurringDonationMutation = useMutation({
    mutationFn: async (data: any) => {
      const response = await api.post('/recurring-donations', data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Recurring donation created successfully!')
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to create recurring donation')
    },
  })

  // Update recurring donation mutation
  const updateRecurringDonationMutation = useMutation({
    mutationFn: async ({ id, data }: { id: number; data: any }) => {
      const response = await api.put(`/recurring-donations/${id}`, data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Recurring donation updated successfully!')
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to update recurring donation')
    },
  })

  // Cancel recurring donation mutation
  const cancelRecurringDonationMutation = useMutation({
    mutationFn: async (id: number) => {
      const response = await api.post(`/recurring-donations/${id}/cancel`)
      return response.data
    },
    onSuccess: () => {
      toast.success('Recurring donation cancelled successfully!')
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to cancel recurring donation')
    },
  })

  return {
    recurringDonations: recurringDonations?.items || [],
    isLoading,
    error,
    createRecurringDonation: createRecurringDonationMutation.mutate,
    updateRecurringDonation: updateRecurringDonationMutation.mutate,
    cancelRecurringDonation: cancelRecurringDonationMutation.mutate,
    isCreating: createRecurringDonationMutation.isPending,
    isUpdating: updateRecurringDonationMutation.isPending,
    isCancelling: cancelRecurringDonationMutation.isPending,
  }
}

// Payment methods
export const usePaymentMethods = () => {
  const queryClient = useQueryClient()

  const {
    data: paymentMethods,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['payment-methods'],
    queryFn: async () => {
      const response = await api.get('/payment-methods')
      return response.data
    },
  })

  // Create payment method mutation
  const createPaymentMethodMutation = useMutation({
    mutationFn: async (data: any) => {
      const response = await api.post('/payment-methods', data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Payment method added successfully!')
      queryClient.invalidateQueries({ queryKey: ['payment-methods'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to add payment method')
    },
  })

  // Delete payment method mutation
  const deletePaymentMethodMutation = useMutation({
    mutationFn: async (id: number) => {
      const response = await api.delete(`/payment-methods/${id}`)
      return response.data
    },
    onSuccess: () => {
      toast.success('Payment method removed successfully!')
      queryClient.invalidateQueries({ queryKey: ['payment-methods'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to remove payment method')
    },
  })

  // Set default payment method mutation
  const setDefaultPaymentMethodMutation = useMutation({
    mutationFn: async (id: number) => {
      const response = await api.post(`/payment-methods/${id}/set-default`)
      return response.data
    },
    onSuccess: () => {
      toast.success('Default payment method updated!')
      queryClient.invalidateQueries({ queryKey: ['payment-methods'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to set default payment method')
    },
  })

  return {
    paymentMethods: paymentMethods?.items || [],
    isLoading,
    error,
    createPaymentMethod: createPaymentMethodMutation.mutate,
    deletePaymentMethod: deletePaymentMethodMutation.mutate,
    setDefaultPaymentMethod: setDefaultPaymentMethodMutation.mutate,
    isCreating: createPaymentMethodMutation.isPending,
    isDeleting: deletePaymentMethodMutation.isPending,
    isSettingDefault: setDefaultPaymentMethodMutation.isPending,
  }
}

// Donation categories
export const useDonationCategories = () => {
  const {
    data: categories,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['donation-categories'],
    queryFn: async () => {
      const response = await api.get('/donation-categories')
      return response.data
    },
  })

  return {
    categories: categories?.items || [],
    isLoading,
    error,
  }
}

// Donation campaigns
export const useDonationCampaigns = () => {
  const {
    data: campaigns,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['donation-campaigns'],
    queryFn: async () => {
      const response = await api.get('/donation-campaigns')
      return response.data
    },
  })

  return {
    campaigns: campaigns?.items || [],
    isLoading,
    error,
  }
}

// Individual donation hook
export const useDonation = (id: number) => {
  const {
    data: donation,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['donation', id],
    queryFn: async () => {
      const response = await api.get(`/donations/${id}`)
      return response.data
    },
    enabled: !!id,
  })

  return {
    donation,
    isLoading,
    error,
  }
}