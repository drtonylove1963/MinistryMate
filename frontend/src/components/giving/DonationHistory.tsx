import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Download, Filter, Search, DollarSign, TrendingUp, Calendar } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'
import Table, { type TableColumn } from '@/components/ui/Table'
import { api } from '@/lib/api'
import { Donation } from '@/types/donation'

interface DonationHistoryProps {
  memberId?: string
  campaignId?: string
  className?: string
}

const DonationHistory: React.FC<DonationHistoryProps> = ({
  memberId,
  campaignId,
  className,
}) => {
  const [searchTerm, setSearchTerm] = useState('')
  const [dateRange, setDateRange] = useState<{ start: string; end: string }>({
    start: '',
    end: '',
  })
  const [selectedType, setSelectedType] = useState<string>('')
  const [showFilters, setShowFilters] = useState(false)

  const { data: donations, isLoading } = useQuery({
    queryKey: ['donations', memberId, campaignId, searchTerm, dateRange, selectedType],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (memberId) params.append('member_id', memberId)
      if (campaignId) params.append('campaign_id', campaignId)
      if (searchTerm) params.append('search', searchTerm)
      if (dateRange.start) params.append('start_date', dateRange.start)
      if (dateRange.end) params.append('end_date', dateRange.end)
      if (selectedType) params.append('donation_type', selectedType)

      const response = await api.get(`/donations?${params}`)
      return response.data
    },
  })

  const { data: _summary } = useQuery({
    queryKey: ['donations-summary', memberId, campaignId],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (memberId) params.append('member_id', memberId)
      if (campaignId) params.append('campaign_id', campaignId)

      const response = await api.get(`/donations/summary?${params}`)
      return response.data
    },
  })

  const columns: TableColumn<Donation>[] = [
    {
      key: 'date' as keyof Donation,
      label: 'Date',
      sortable: true,
      render: (value: any) => new Date(value).toLocaleDateString(),
    },
    {
      key: 'donor_name' as keyof Donation,
      label: 'Donor',
      render: (value: any, donation: Donation) => (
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
      key: 'amount' as keyof Donation,
      label: 'Amount',
      sortable: true,
      render: (value: any) => (
        <div className="font-medium text-green-600">
          ${Number(value).toFixed(2)}
        </div>
      ),
    },
    {
      key: 'donation_type' as keyof Donation,
      label: 'Type',
      sortable: true,
      render: (value: any) => (
        <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-xs font-medium capitalize">
          {value}
        </span>
      ),
    },
    {
      key: 'payment_method' as keyof Donation,
      label: 'Payment Method',
      render: (value: any) => (
        <span className="text-sm text-gray-600 capitalize">
          {value?.replace('_', ' ')}
        </span>
      ),
    },
    {
      key: 'frequency' as keyof Donation,
      label: 'Frequency',
      render: (value: any) => (
        <span className="text-sm text-gray-600 capitalize">
          {value?.replace('_', ' ')}
        </span>
      ),
    },
    {
      key: 'campaign' as keyof Donation,
      label: 'Campaign',
      render: (value: any) => value || '-',
    },
    {
      key: 'status' as keyof Donation,
      label: 'Status',
      render: (value: any) => {
        const statusColors = {
          completed: 'bg-green-100 text-green-800',
          pending: 'bg-yellow-100 text-yellow-800',
          failed: 'bg-red-100 text-red-800',
          refunded: 'bg-gray-100 text-gray-800',
        }
        return (
          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
            statusColors[value as keyof typeof statusColors] || 'bg-gray-100 text-gray-800'
          }`}>
            {value}
          </span>
        )
      },
    },
  ]

  const filteredDonations = donations?.filter((donation: Donation) => {
    if (searchTerm && !donation.is_anonymous) {
      const searchLower = searchTerm.toLowerCase()
      return (
        donation.donor_name?.toLowerCase().includes(searchLower) ||
        donation.donor_email?.toLowerCase().includes(searchLower)
      )
    }
    return true
  }) || []

  const totalAmount = filteredDonations.reduce((sum: number, donation: Donation) => sum + Number(donation.amount), 0)
  const thisMonthTotal = filteredDonations
    .filter((d: Donation) => new Date(d.created_at).getMonth() === new Date().getMonth())
    .reduce((sum: number, donation: Donation) => sum + Number(donation.amount), 0)

  return (
    <Card className={className}>
      <CardContent className="p-6">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-semibold">Donation History</h2>
            <p className="text-gray-600">View and track all donations</p>
          </div>
          <Button variant="outline">
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <div className="bg-green-50 p-4 rounded-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-green-600 font-medium">Total Donations</p>
                <p className="text-2xl font-bold text-green-700">
                  ${totalAmount.toFixed(2)}
                </p>
              </div>
              <TrendingUp className="h-8 w-8 text-green-600" />
            </div>
          </div>

          <div className="bg-blue-50 p-4 rounded-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-blue-600 font-medium">This Month</p>
                <p className="text-2xl font-bold text-blue-700">
                  ${thisMonthTotal.toFixed(2)}
                </p>
              </div>
              <Calendar className="h-8 w-8 text-blue-600" />
            </div>
          </div>

          <div className="bg-purple-50 p-4 rounded-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-purple-600 font-medium">Total Donors</p>
                <p className="text-2xl font-bold text-purple-700">
                  {new Set(filteredDonations.map((d: any) => d.donor_id || d.donor_email)).size}
                </p>
              </div>
              <DollarSign className="h-8 w-8 text-purple-600" />
            </div>
          </div>
        </div>

        <div className="flex items-center gap-4 mb-6">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search donations..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
            />
          </div>
          <Button variant="outline" onClick={() => setShowFilters(!showFilters)}>
            <Filter className="h-4 w-4 mr-2" />
            Filters
          </Button>
        </div>

        {showFilters && (
          <div className="bg-gray-50 p-4 rounded-lg mb-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Start Date</label>
                <input
                  type="date"
                  value={dateRange.start}
                  onChange={(e) => setDateRange({ ...dateRange, start: e.target.value })}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">End Date</label>
                <input
                  type="date"
                  value={dateRange.end}
                  onChange={(e) => setDateRange({ ...dateRange, end: e.target.value })}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Donation Type</label>
                <select
                  value={selectedType}
                  onChange={(e) => setSelectedType(e.target.value)}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="">All Types</option>
                  <option value="tithe">Tithe</option>
                  <option value="offering">Offering</option>
                  <option value="mission">Mission</option>
                  <option value="building">Building</option>
                  <option value="other">Other</option>
                </select>
              </div>
            </div>
          </div>
        )}

        <Table
          data={filteredDonations}
          columns={columns}
          loading={isLoading}
          emptyMessage="No donations found"
          className="min-h-[400px]"
        />
      </CardContent>
    </Card>
  )
}

export default DonationHistory