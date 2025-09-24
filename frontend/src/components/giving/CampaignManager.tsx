import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import {
  Plus,
  Edit,
  Trash2,
  Target,
  DollarSign,
  Users,
  TrendingUp,
  Eye,
  Gift
} from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Modal, ModalHeader, ModalBody, ModalFooter } from '@/components/ui/Modal'
import Table, { type TableColumn } from '@/components/ui/Table'
import { api } from '@/lib/api'
import { useTenantStore } from '@/store/tenantStore'

const campaignSchema = z.object({
  name: z.string().min(1, 'Campaign name is required'),
  description: z.string().min(1, 'Description is required'),
  goal_amount: z.number().min(1, 'Goal amount must be greater than 0'),
  start_date: z.string().min(1, 'Start date is required'),
  end_date: z.string().min(1, 'End date is required'),
  campaign_type: z.enum(['building', 'mission', 'equipment', 'outreach', 'general']),
  status: z.enum(['draft', 'active', 'completed', 'cancelled']).default('draft'),
  is_public: z.boolean().default(true),
  allow_recurring: z.boolean().default(true),
  image_url: z.string().optional(),
})

type CampaignFormData = z.infer<typeof campaignSchema>

interface Campaign {
  id: string
  name: string
  description: string
  goal_amount: number
  current_amount: number
  start_date: string
  end_date: string
  campaign_type: 'mission' | 'building' | 'equipment' | 'outreach' | 'general'
  status: 'draft' | 'active' | 'completed' | 'cancelled'
  is_public: boolean
  allow_recurring: boolean
  image_url?: string
  donor_count: number
  progress?: number
  date_range?: string
  actions?: string
  created_at: string
  updated_at: string
}

interface CampaignManagerProps {
  className?: string
}

const CampaignManager: React.FC<CampaignManagerProps> = ({ className }) => {
  const [showForm, setShowForm] = useState(false)
  const [editingCampaign, setEditingCampaign] = useState<Campaign | null>(null)
  const queryClient = useQueryClient()
  const { church } = useTenantStore()

  const { data: campaigns, isLoading } = useQuery({
    queryKey: ['campaigns'],
    queryFn: async () => {
      const response = await api.get('/campaigns')
      return response.data
    },
  })

  const createMutation = useMutation({
    mutationFn: async (data: CampaignFormData) => {
      const response = await api.post('/campaigns', {
        ...data,
        church_id: church?.id,
      })
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] })
      setShowForm(false)
    },
  })

  const updateMutation = useMutation({
    mutationFn: async ({ id, data }: { id: string; data: CampaignFormData }) => {
      const response = await api.put(`/campaigns/${id}`, data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] })
      setEditingCampaign(null)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: async (id: string) => {
      await api.delete(`/campaigns/${id}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] })
    },
  })

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<CampaignFormData>({
    resolver: zodResolver(campaignSchema),
    defaultValues: editingCampaign ? {
      ...editingCampaign,
      goal_amount: Number(editingCampaign.goal_amount),
      status: editingCampaign.status as 'draft' | 'active' | 'completed' | 'cancelled',
      campaign_type: editingCampaign.campaign_type as 'mission' | 'building' | 'equipment' | 'outreach' | 'general',
    } : {
      status: 'draft',
      is_public: true,
      allow_recurring: true,
    },
  })

  const onSubmit = (data: CampaignFormData) => {
    if (editingCampaign) {
      updateMutation.mutate({ id: editingCampaign.id, data })
    } else {
      createMutation.mutate(data)
    }
  }

  const handleDelete = (id: string) => {
    if (confirm('Are you sure you want to delete this campaign?')) {
      deleteMutation.mutate(id)
    }
  }

  const columns: TableColumn<Campaign>[] = [
    {
      key: 'name',
      label: 'Campaign',
      render: (value: any, campaign: Campaign) => (
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center">
            <Target className="h-5 w-5 text-primary" />
          </div>
          <div>
            <div className="font-medium">{value}</div>
            <div className="text-sm text-gray-500 capitalize">{campaign.campaign_type}</div>
          </div>
        </div>
      ),
    },
    {
      key: 'goal_amount',
      label: 'Goal',
      render: (value: any, campaign: Campaign) => (
        <div>
          <div className="font-medium">${Number(value).toFixed(2)}</div>
          <div className="text-sm text-gray-500">
            ${Number(campaign.current_amount).toFixed(2)} raised
          </div>
        </div>
      ),
    },
    {
      key: 'progress',
      label: 'Progress',
      render: (_: any, campaign: Campaign) => {
        const progress = (Number(campaign.current_amount) / Number(campaign.goal_amount)) * 100
        return (
          <div className="w-full">
            <div className="flex justify-between text-sm mb-1">
              <span>{progress.toFixed(1)}%</span>
              <span>{campaign.donor_count} donors</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-primary h-2 rounded-full transition-all"
                style={{ width: `${Math.min(progress, 100)}%` }}
              />
            </div>
          </div>
        )
      },
    },
    {
      key: 'date_range',
      label: 'Date Range',
      render: (_, campaign) => (
        <div className="text-sm">
          <div>{new Date(campaign.start_date).toLocaleDateString()}</div>
          <div className="text-gray-500">to {new Date(campaign.end_date).toLocaleDateString()}</div>
        </div>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      render: (value: any) => {
        const statusColors = {
          draft: 'bg-gray-100 text-gray-800',
          active: 'bg-green-100 text-green-800',
          completed: 'bg-blue-100 text-blue-800',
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
      key: 'actions',
      label: 'Actions',
      render: (_, campaign) => (
        <div className="flex items-center gap-2">
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setEditingCampaign(campaign)}
          >
            <Eye className="h-4 w-4" />
          </Button>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setEditingCampaign(campaign)}
          >
            <Edit className="h-4 w-4" />
          </Button>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => handleDelete(campaign.id)}
            className="text-red-600 hover:text-red-700"
          >
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
      ),
    },
  ]

  return (
    <div className={className}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Campaigns</h1>
          <p className="text-gray-600">Manage fundraising campaigns</p>
        </div>
        <Button onClick={() => setShowForm(true)}>
          <Plus className="h-4 w-4 mr-2" />
          New Campaign
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-green-50 p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-green-600 font-medium">Active Campaigns</p>
              <p className="text-2xl font-bold text-green-700">
                {campaigns?.filter((c: any) => c.status === 'active').length || 0}
              </p>
            </div>
            <Target className="h-8 w-8 text-green-600" />
          </div>
        </div>

        <div className="bg-blue-50 p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-blue-600 font-medium">Total Goal</p>
              <p className="text-2xl font-bold text-blue-700">
                ${campaigns?.reduce((sum: number, c: any) => sum + Number(c.goal_amount), 0).toFixed(2) || '0.00'}
              </p>
            </div>
            <DollarSign className="h-8 w-8 text-blue-600" />
          </div>
        </div>

        <div className="bg-purple-50 p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-purple-600 font-medium">Total Raised</p>
              <p className="text-2xl font-bold text-purple-700">
                ${campaigns?.reduce((sum: number, c: any) => sum + Number(c.current_amount), 0).toFixed(2) || '0.00'}
              </p>
            </div>
            <TrendingUp className="h-8 w-8 text-purple-600" />
          </div>
        </div>

        <div className="bg-orange-50 p-4 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-orange-600 font-medium">Total Donors</p>
              <p className="text-2xl font-bold text-orange-700">
                {campaigns?.reduce((sum: number, c: any) => sum + c.donor_count, 0) || 0}
              </p>
            </div>
            <Users className="h-8 w-8 text-orange-600" />
          </div>
        </div>
      </div>

      <Table
        data={campaigns || []}
        columns={columns}
        loading={isLoading}
        emptyMessage="No campaigns found"
        className="min-h-[500px]"
      />

      <Modal isOpen={showForm} onClose={() => setShowForm(false)}>
        <ModalHeader>Create New Campaign</ModalHeader>
        <ModalBody>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-2">Campaign Name *</label>
              <input
                {...register('name')}
                className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                placeholder="Building Fund Campaign"
              />
              {errors.name && <p className="text-red-500 text-sm">{errors.name.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Description *</label>
              <textarea
                {...register('description')}
                rows={3}
                className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                placeholder="Describe the purpose and impact of this campaign..."
              />
              {errors.description && <p className="text-red-500 text-sm">{errors.description.message}</p>}
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Goal Amount *</label>
                <input
                  {...register('goal_amount', { valueAsNumber: true })}
                  type="number"
                  step="0.01"
                  min="0.01"
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                  placeholder="10000.00"
                />
                {errors.goal_amount && <p className="text-red-500 text-sm">{errors.goal_amount.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Campaign Type *</label>
                <select
                  {...register('campaign_type')}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="building">Building Fund</option>
                  <option value="mission">Mission</option>
                  <option value="equipment">Equipment</option>
                  <option value="outreach">Outreach</option>
                  <option value="general">General</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Start Date *</label>
                <input
                  {...register('start_date')}
                  type="date"
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                />
                {errors.start_date && <p className="text-red-500 text-sm">{errors.start_date.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">End Date *</label>
                <input
                  {...register('end_date')}
                  type="date"
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                />
                {errors.end_date && <p className="text-red-500 text-sm">{errors.end_date.message}</p>}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Status</label>
                <select
                  {...register('status')}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="draft">Draft</option>
                  <option value="active">Active</option>
                  <option value="completed">Completed</option>
                  <option value="cancelled">Cancelled</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Campaign Settings</label>
                <div className="space-y-2">
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      {...register('is_public')}
                      className="rounded border-gray-300 text-primary focus:ring-primary"
                    />
                    <span className="text-sm">Public campaign</span>
                  </label>
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      {...register('allow_recurring')}
                      className="rounded border-gray-300 text-primary focus:ring-primary"
                    />
                    <span className="text-sm">Allow recurring donations</span>
                  </label>
                </div>
              </div>
            </div>
          </form>
        </ModalBody>
        <ModalFooter>
          <Button variant="outline" onClick={() => setShowForm(false)}>
            Cancel
          </Button>
          <Button
            onClick={handleSubmit(onSubmit)}
            loading={createMutation.isPending || updateMutation.isPending}
          >
            <Gift className="h-4 w-4 mr-2" />
            Create Campaign
          </Button>
        </ModalFooter>
      </Modal>

      <Modal isOpen={!!editingCampaign} onClose={() => setEditingCampaign(null)}>
        <ModalHeader>Edit Campaign</ModalHeader>
        <ModalBody>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-2">Campaign Name *</label>
              <input
                {...register('name')}
                className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
              />
              {errors.name && <p className="text-red-500 text-sm">{errors.name.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Description *</label>
              <textarea
                {...register('description')}
                rows={3}
                className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
              />
              {errors.description && <p className="text-red-500 text-sm">{errors.description.message}</p>}
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Goal Amount *</label>
                <input
                  {...register('goal_amount', { valueAsNumber: true })}
                  type="number"
                  step="0.01"
                  min="0.01"
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                />
                {errors.goal_amount && <p className="text-red-500 text-sm">{errors.goal_amount.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Campaign Type *</label>
                <select
                  {...register('campaign_type')}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="building">Building Fund</option>
                  <option value="mission">Mission</option>
                  <option value="equipment">Equipment</option>
                  <option value="outreach">Outreach</option>
                  <option value="general">General</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Status</label>
                <select
                  {...register('status')}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="draft">Draft</option>
                  <option value="active">Active</option>
                  <option value="completed">Completed</option>
                  <option value="cancelled">Cancelled</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">Campaign Settings</label>
                <div className="space-y-2">
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      {...register('is_public')}
                      className="rounded border-gray-300 text-primary focus:ring-primary"
                    />
                    <span className="text-sm">Public campaign</span>
                  </label>
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      {...register('allow_recurring')}
                      className="rounded border-gray-300 text-primary focus:ring-primary"
                    />
                    <span className="text-sm">Allow recurring donations</span>
                  </label>
                </div>
              </div>
            </div>
          </form>
        </ModalBody>
        <ModalFooter>
          <Button variant="outline" onClick={() => setEditingCampaign(null)}>
            Cancel
          </Button>
          <Button
            onClick={handleSubmit(onSubmit)}
            loading={createMutation.isPending || updateMutation.isPending}
          >
            <Gift className="h-4 w-4 mr-2" />
            Update Campaign
          </Button>
        </ModalFooter>
      </Modal>
    </div>
  )
}

export default CampaignManager