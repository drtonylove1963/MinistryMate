import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '@/lib/api'
import { useAuthStore } from '@/store/authStore'
import { MemberCreate, MemberUpdate, MemberFilters, MemberStats } from '@/types/member'
import toast from 'react-hot-toast'

// Member CRUD operations
export const useMembers = (filters?: MemberFilters) => {
  const queryClient = useQueryClient()

  // Get members with filters
  const {
    data: membersData,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['members', filters],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (filters) {
        Object.entries(filters).forEach(([key, value]) => {
          if (value !== undefined && value !== null) {
            params.append(key, String(value))
          }
        })
      }

      const response = await api.get(`/members?${params.toString()}`)
      return response.data
    },
    placeholderData: (previousData) => previousData,
  })

  // Get member stats
  const { data: stats } = useQuery({
    queryKey: ['members', 'stats'],
    queryFn: async () => {
      const response = await api.get('/members/stats')
      return response.data
    },
  })

  // Create member mutation
  const createMemberMutation = useMutation({
    mutationFn: async (memberData: MemberCreate) => {
      const response = await api.post('/members', memberData)
      return response.data
    },
    onSuccess: () => {
      toast.success('Member created successfully!')
      queryClient.invalidateQueries({ queryKey: ['members'] })
      queryClient.invalidateQueries({ queryKey: ['members', 'stats'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to create member')
    },
  })

  // Update member mutation
  const updateMemberMutation = useMutation({
    mutationFn: async ({ id, data }: { id: number; data: MemberUpdate }) => {
      const response = await api.put(`/members/${id}`, data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Member updated successfully!')
      queryClient.invalidateQueries({ queryKey: ['members'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to update member')
    },
  })

  // Delete member mutation
  const deleteMemberMutation = useMutation({
    mutationFn: async (id: number) => {
      const response = await api.delete(`/members/${id}`)
      return response.data
    },
    onSuccess: () => {
      toast.success('Member deleted successfully!')
      queryClient.invalidateQueries({ queryKey: ['members'] })
      queryClient.invalidateQueries({ queryKey: ['members', 'stats'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Failed to delete member')
    },
  })

  // Bulk actions mutation
  const bulkActionMutation = useMutation({
    mutationFn: async ({ action, memberIds }: { action: string; memberIds: number[] }) => {
      const response = await api.post('/members/bulk', { action, member_ids: memberIds })
      return response.data
    },
    onSuccess: () => {
      toast.success('Bulk action completed successfully!')
      queryClient.invalidateQueries({ queryKey: ['members'] })
      queryClient.invalidateQueries({ queryKey: ['members', 'stats'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.message || 'Bulk action failed')
    },
  })

  // Upload member photo mutation
  const uploadPhotoMutation = useMutation({
    mutationFn: async ({ memberId, file }: { memberId: number; file: File }) => {
      const response = await api.upload(`/members/${memberId}/photo`, file)
      return response.data
    },
    onSuccess: () => {
      toast.success('Photo uploaded successfully!')
      queryClient.invalidateQueries({ queryKey: ['members'] })
    },
    onError: (error: any) => {
      toast.error(error.message || 'Failed to upload photo')
    },
  })

  return {
    // Data
    members: membersData?.items || [],
    pagination: {
      total: membersData?.total || 0,
      page: membersData?.page || 1,
      size: membersData?.size || 10,
      pages: membersData?.pages || 1,
    },
    stats: stats || {} as MemberStats,
    isLoading,
    error,

    // Mutations
    createMember: createMemberMutation.mutate,
    updateMember: updateMemberMutation.mutate,
    deleteMember: deleteMemberMutation.mutate,
    bulkAction: bulkActionMutation.mutate,
    uploadPhoto: uploadPhotoMutation.mutate,

    // Loading states
    isCreating: createMemberMutation.isPending,
    isUpdating: updateMemberMutation.isPending,
    isDeleting: deleteMemberMutation.isPending,
    isBulkActionLoading: bulkActionMutation.isPending,
    isUploadingPhoto: uploadPhotoMutation.isPending,

    // Error states
    createError: createMemberMutation.error,
    updateError: updateMemberMutation.error,
    deleteError: deleteMemberMutation.error,
    bulkActionError: bulkActionMutation.error,
    uploadPhotoError: uploadPhotoMutation.error,
  }
}

// Individual member hooks
export const useMember = (id: number) => {
  const {
    data: member,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['member', id],
    queryFn: async () => {
      const response = await api.get(`/members/${id}`)
      return response.data
    },
    enabled: !!id,
  })

  return {
    member,
    isLoading,
    error,
  }
}

// Member statistics hooks
export const useMemberStats = () => {
  const {
    data: stats,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['members', 'stats'],
    queryFn: async () => {
      const response = await api.get('/members/stats')
      return response.data
    },
  })

  return {
    stats: stats || {} as MemberStats,
    isLoading,
    error,
  }
}

// Member directory hooks
export const useMemberDirectory = (searchTerm: string = '', filters: any = {}) => {
  const {
    data: directoryData,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['members', 'directory', searchTerm, filters],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (searchTerm) params.append('search', searchTerm)
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params.append(key, String(value))
        }
      })

      const response = await api.get(`/members/directory?${params.toString()}`)
      return response.data
    },
    placeholderData: (previousData) => previousData,
  })

  return {
    members: directoryData?.items || [],
    pagination: {
      total: directoryData?.total || 0,
      page: directoryData?.page || 1,
      size: directoryData?.size || 20,
      pages: directoryData?.pages || 1,
    },
    isLoading,
    error,
  }
}

// Member export hooks
export const useMemberExport = (format: 'csv' | 'excel' | 'pdf', filters?: any) => {
  const exportMutation = useMutation({
    mutationFn: async () => {
      const params = new URLSearchParams()
      if (filters) {
        Object.entries(filters).forEach(([key, value]) => {
          if (value !== undefined && value !== null) {
            params.append(key, String(value))
          }
        })
      }

      // Check authentication
      const token = useAuthStore.getState().token
      if (!token) {
        throw new Error('Authentication required to export members')
      }

      // Determine the correct base URL
      const isDevelopment = import.meta.env.DEV
      const baseURL = isDevelopment
        ? '/api' // Use proxy in development
        : import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

      // Use direct fetch with proper authentication and error handling
      const response = await fetch(`${baseURL}/members/export/${format}?${params.toString()}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
          // Add tenant headers for multi-tenancy
          'X-Tenant-ID': useAuthStore.getState().user?.church_id?.toString() || '',
          'X-Requested-With': 'XMLHttpRequest',
        },
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        const errorMessage = errorData.message || errorData.error || `Export failed (${response.status})`
        throw new Error(errorMessage)
      }

      // Check if the response is actually a blob
      const contentType = response.headers.get('content-type')
      if (!contentType || !contentType.includes('application/octet-stream')) {
        // Try to parse as JSON first for error messages
        const errorData = await response.text()
        try {
          const errorJson = JSON.parse(errorData)
          throw new Error(errorJson.message || errorJson.error || 'Invalid export response')
        } catch {
          throw new Error('Export endpoint did not return a valid file')
        }
      }

      return response.blob()
    },
    onSuccess: (blob) => {
      // Verify we have a valid blob
      if (!(blob instanceof Blob) || blob.size === 0) {
        throw new Error('Exported file is empty or invalid')
      }

      // Create filename with timestamp
      const timestamp = new Date().toISOString().split('T')[0] // YYYY-MM-DD
      const filename = `members_export_${timestamp}.${format}`

      // Create download link
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = filename
      link.style.display = 'none'

      // Add to document, click, and cleanup
      document.body.appendChild(link)
      link.click()

      // Cleanup after a short delay to ensure download starts
      setTimeout(() => {
        document.body.removeChild(link)
        window.URL.revokeObjectURL(url)
      }, 100)

      toast.success('Members exported successfully!')
    },
    onError: (error: any) => {
      console.error('Export error:', error)
      const errorMessage = error.message || 'Failed to export members'
      toast.error(errorMessage)
    },
  })

  return {
    exportMembers: exportMutation.mutate,
    isExporting: exportMutation.isPending,
    exportError: exportMutation.error,
  }
}