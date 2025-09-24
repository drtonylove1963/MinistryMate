import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import {
  Calendar,
  DollarSign,
  Pause,
  Play,
  Trash2,
  Edit,
  Repeat
} from 'lucide-react'
import { Button } from '@/components/ui/Button'

import { Modal, ModalHeader, ModalBody, ModalFooter } from '@/components/ui/Modal'
import Table, { type TableColumn } from '@/components/ui/Table'
import { api } from '@/lib/api'

interface RecurringDonation {
  id: string
  donor_id: string
  donor_name: string
  donor_email: string
  amount: number
  frequency: 'weekly' | 'bi_weekly' | 'monthly' | 'quarterly'
  donation_type: string
  payment_method: string
  status: 'active' | 'paused' | 'cancelled'
  start_date: string
  next_date: string
  end_date?: string
  last_payment_date?: string
  total_donated: number
  payment_count: number
  campaign_id?: string
  campaign_name?: string
  designation?: string
  is_anonymous: boolean
  created_at: string
  updated_at: string
}

interface RecurringDonationsProps {
  memberId?: string
  className?: string
}

const RecurringDonations: React.FC<RecurringDonationsProps> = ({
  memberId,
  className,
}) => {
  const [showEditModal, setShowEditModal] = useState(false)
  const [selectedDonation, setSelectedDonation] = useState<RecurringDonation | null>(null)
  const queryClient = useQueryClient()

  const { data: donations, isLoading } = useQuery({
    queryKey: ['recurring-donations', memberId],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (memberId) params.append('member_id', memberId)

      const response = await api.get(`/recurring-donations?${params}`)
      return response.data
    },
  })

  const pauseMutation = useMutation({
    mutationFn: async (id: string) => {
      const response = await api.post(`/recurring-donations/${id}/pause`)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] })
    },
  })

  const resumeMutation = useMutation({
    mutationFn: async (id: string) => {
      const response = await api.post(`/recurring-donations/${id}/resume`)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] })
    },
  })

  const cancelMutation = useMutation({
    mutationFn: async (id: string) => {
      const response = await api.post(`/recurring-donations/${id}/cancel`)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] })
    },
  })

  const updateMutation = useMutation({
    mutationFn: async ({ id, data }: { id: string; data: any }) => {
      const response = await api.put(`/recurring-donations/${id}`, data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] })
      setShowEditModal(false)
      setSelectedDonation(null)
    },
  })

  const handlePause = (id: string) => {
    if (confirm('Are you sure you want to pause this recurring donation?')) {
      pauseMutation.mutate(id)
    }
  }

  const handleResume = (id: string) => {
    if (confirm('Are you sure you want to resume this recurring donation?')) {
      resumeMutation.mutate(id)
    }
  }

  const handleCancel = (id: string) => {
    if (confirm('Are you sure you want to cancel this recurring donation? This action cannot be undone.')) {
      cancelMutation.mutate(id)
    }
  }

  const handleEdit = (donation: RecurringDonation) => {
    setSelectedDonation(donation)
    setShowEditModal(true)
  }

  const columns: TableColumn<RecurringDonation>[] = [
    {
      key: 'donor_name' as keyof RecurringDonation,
      label: 'Donor',
      render: (value: any, donation: RecurringDonation) => (
        <div>
          <div className="font-medium">
            {donation.is_anonymous ? 'Anonymous' : value || 'Unknown'}
          </div>
          {donation.donor_email && !donation.is_anonymous && (
            <div className="text-sm text-gray-500">{donation.donor_email}</div>
          )}
        </div>
      ),
    },
    {
      key: 'amount' as keyof RecurringDonation,
      label: 'Amount',
      render: (value: any) => (
        <div className="font-medium text-green-600">
          ${Number(value).toFixed(2)}
        </div>
      ),
    },
    {
      key: 'frequency' as keyof RecurringDonation,
      label: 'Frequency',
      render: (value: any) => (
        <div className="flex items-center gap-2">
          <Repeat className="h-4 w-4 text-gray-400" />
          <span className="capitalize">{value?.replace('_', ' ')}</span>
        </div>
      ),
    },
    {
      key: 'donation_type' as keyof RecurringDonation,
      label: 'Type',
      render: (value: any) => (
        <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-xs font-medium capitalize">
          {value}
        </span>
      ),
    },
    {
      key: 'next_date' as keyof RecurringDonation,
      label: 'Next Payment',
      render: (value: any) => (
        <div className="flex items-center gap-2">
          <Calendar className="h-4 w-4 text-gray-400" />
          <span>{value ? new Date(value).toLocaleDateString() : 'N/A'}</span>
        </div>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      render: (value) => {
        const statusColors = {
          active: 'bg-green-100 text-green-800',
          paused: 'bg-yellow-100 text-yellow-800',
          cancelled: 'bg-red-100 text-red-800',
        }
        return (
          <span className={`px-2 py-1 rounded-full text-xs font-medium capitalize ${
            statusColors[value as keyof typeof statusColors] || 'bg-gray-100 text-gray-800'
          }`}>
            {value}
          </span>
        )
      },
    },
    {
      key: 'total_donated',
      label: 'Total Donated',
      render: (value, donation) => (
        <div>
          <div className="font-medium">${Number(value).toFixed(2)}</div>
          <div className="text-sm text-gray-500">{donation.payment_count} payments</div>
        </div>
      ),
    },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, donation) => (
        <div className="flex items-center gap-2">
          {donation.status === 'active' && (
            <Button
              variant="ghost"
              size="icon"
              onClick={() => handlePause(donation.id)}
              className="text-yellow-600 hover:text-yellow-700"
            >
              <Pause className="h-4 w-4" />
            </Button>
          )}
          {donation.status === 'paused' && (
            <Button
              variant="ghost"
              size="icon"
              onClick={() => handleResume(donation.id)}
              className="text-green-600 hover:text-green-700"
            >
              <Play className="h-4 w-4" />
            </Button>
          )}
          <Button
            variant="ghost"
            size="icon"
            onClick={() => handleEdit(donation)}
          >
            <Edit className="h-4 w-4" />
          </Button>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => handleCancel(donation.id)}
            className="text-red-600 hover:text-red-700"
          >
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
      ),
    },
  ]

  const activeDonations = donations?.filter((d: any) => d.status === 'active') || []
  const monthlyRevenue = activeDonations.reduce((sum: any, donation: any) => {
    const amount = Number(donation.amount)
    switch (donation.frequency) {
      case 'weekly':
        return sum + (amount * 52) / 12
      case 'bi_weekly':
        return sum + (amount * 26) / 12
      case 'monthly':
        return sum + amount
      case 'quarterly':
        return sum + amount / 3
      default:
        return sum
    }
  }, 0)

  return (
    <div className={className}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-xl font-semibold">Recurring Donations</h2>
          <p className="text-gray-600">Manage recurring donation schedules</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-green-50 p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-green-600 font-medium">Active Recurring</p>
              <p className="text-2xl font-bold text-green-700">
                {activeDonations.length}
              </p>
            </div>
            <Repeat className="h-8 w-8 text-green-600" />
          </div>
        </div>

        <div className="bg-blue-50 p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-blue-600 font-medium">Monthly Revenue</p>
              <p className="text-2xl font-bold text-blue-700">
                ${monthlyRevenue.toFixed(2)}
              </p>
            </div>
            <DollarSign className="h-8 w-8 text-blue-600" />
          </div>
        </div>

        <div className="bg-purple-50 p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-purple-600 font-medium">Total This Year</p>
              <p className="text-2xl font-bold text-purple-700">
                ${activeDonations.reduce((sum: any, d: any) => sum + Number(d.total_donated), 0).toFixed(2)}
              </p>
            </div>
            <Calendar className="h-8 w-8 text-purple-600" />
          </div>
        </div>
      </div>

      <Table
        data={donations || []}
        columns={columns}
        loading={isLoading}
        emptyMessage="No recurring donations found"
        className="min-h-[400px]"
      />

      <Modal isOpen={showEditModal} onClose={() => setShowEditModal(false)}>
        <ModalHeader>Edit Recurring Donation</ModalHeader>
        <ModalBody>
          {selectedDonation && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Amount</label>
                  <input
                    type="number"
                    step="0.01"
                    min="0.01"
                    defaultValue={selectedDonation.amount}
                    className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-2">Frequency</label>
                  <select
                    defaultValue={selectedDonation.frequency}
                    className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                  >
                    <option value="weekly">Weekly</option>
                    <option value="bi_weekly">Bi-Weekly</option>
                    <option value="monthly">Monthly</option>
                    <option value="quarterly">Quarterly</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Donation Type</label>
                <select
                  defaultValue={selectedDonation.donation_type}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="tithe">Tithe</option>
                  <option value="offering">Offering</option>
                  <option value="mission">Mission</option>
                  <option value="building">Building</option>
                  <option value="other">Other</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Payment Method</label>
                <select
                  defaultValue={selectedDonation.payment_method}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="credit_card">Credit Card</option>
                  <option value="bank_transfer">Bank Transfer</option>
                  <option value="online">Online Payment</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Designation</label>
                <input
                  type="text"
                  defaultValue={selectedDonation.designation || ''}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                  placeholder="Specific fund or purpose"
                />
              </div>

              <div>
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    defaultChecked={selectedDonation.is_anonymous}
                    className="rounded border-gray-300 text-primary focus:ring-primary"
                  />
                  <span className="text-sm font-medium">Make this donation anonymous</span>
                </label>
              </div>
            </div>
          )}
        </ModalBody>
        <ModalFooter>
          <Button variant="outline" onClick={() => setShowEditModal(false)}>
            Cancel
          </Button>
          <Button
            onClick={() => {
              if (selectedDonation) {
                const formData = new FormData(document.querySelector('form')!)
                const data = Object.fromEntries(formData)
                updateMutation.mutate({ id: selectedDonation.id, data })
              }
            }}
            loading={updateMutation.isPending}
          >
            Update
          </Button>
        </ModalFooter>
      </Modal>
    </div>
  )
}

export default RecurringDonations