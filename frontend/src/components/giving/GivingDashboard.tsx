import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  TrendingUp,
  DollarSign,
  Users,
  Target,
  Calendar,
  CreditCard,
  Gift,
  Repeat,
  Download,
  Plus,
  Eye
} from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'
import DonationForm from './DonationForm'
import DonationHistory from './DonationHistory'
import CampaignManager from './CampaignManager'
import RecurringDonations from './RecurringDonations'
import { api } from '@/lib/api'

interface GivingDashboardProps {
  className?: string
}

interface GivingSummary {
  total_donations: number
  total_donors: number
  average_donation: number
  this_month_total: number
  last_month_total: number
  year_to_date_total: number
  recurring_monthly_total: number
  top_campaigns: Array<{
    id: string
    name: string
    raised: number
    goal: number
    donor_count: number
  }>
  donation_types: Array<{
    type: string
    count: number
    total: number
  }>
  monthly_trend: Array<{
    month: string
    total: number
    count: number
  }>
}

const GivingDashboard: React.FC<GivingDashboardProps> = ({ className }) => {
  const [showDonationForm, setShowDonationForm] = useState(false)
  const [activeTab, setActiveTab] = useState<'overview' | 'donations' | 'campaigns' | 'recurring'>('overview')

  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ['giving-summary'],
    queryFn: async () => {
      const response = await api.get('/giving/summary')
      return response.data as GivingSummary
    },
  })

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount)
  }

  const formatNumber = (num: number) => {
    return new Intl.NumberFormat('en-US').format(num)
  }

  const monthOverMonthGrowth = summary?.last_month_total
    ? ((summary.this_month_total - summary.last_month_total) / summary.last_month_total) * 100
    : 0

  return (
    <div className={className}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Giving Dashboard</h1>
          <p className="text-gray-600">Monitor and manage church giving</p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline">
            <Download className="h-4 w-4 mr-2" />
            Export Report
          </Button>
          <Button onClick={() => setShowDonationForm(true)}>
            <Plus className="h-4 w-4 mr-2" />
            New Donation
          </Button>
        </div>
      </div>

      <div className="flex gap-6 mb-6">
        {[
          { id: 'overview', label: 'Overview', icon: TrendingUp },
          { id: 'donations', label: 'Donations', icon: Gift },
          { id: 'campaigns', label: 'Campaigns', icon: Target },
          { id: 'recurring', label: 'Recurring', icon: Repeat },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-colors ${
              activeTab === tab.id
                ? 'bg-primary text-primary-foreground'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            <tab.icon className="h-4 w-4" />
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === 'overview' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-green-50 p-6 rounded-lg">
              <div className="flex items-center justify-between mb-4">
                <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
                  <DollarSign className="h-6 w-6 text-green-600" />
                </div>
                <div className={`flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${
                  monthOverMonthGrowth >= 0
                    ? 'bg-green-100 text-green-700'
                    : 'bg-red-100 text-red-700'
                }`}>
                  <TrendingUp className="h-3 w-3" />
                  {Math.abs(monthOverMonthGrowth).toFixed(1)}%
                </div>
              </div>
              <div>
                <p className="text-sm text-green-600 font-medium mb-1">This Month</p>
                <p className="text-2xl font-bold text-green-700">
                  {summaryLoading ? '...' : formatCurrency(summary?.this_month_total || 0)}
                </p>
              </div>
            </div>

            <div className="bg-blue-50 p-6 rounded-lg">
              <div className="flex items-center justify-between mb-4">
                <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
                  <Users className="h-6 w-6 text-blue-600" />
                </div>
              </div>
              <div>
                <p className="text-sm text-blue-600 font-medium mb-1">Total Donors</p>
                <p className="text-2xl font-bold text-blue-700">
                  {summaryLoading ? '...' : formatNumber(summary?.total_donors || 0)}
                </p>
              </div>
            </div>

            <div className="bg-purple-50 p-6 rounded-lg">
              <div className="flex items-center justify-between mb-4">
                <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center">
                  <CreditCard className="h-6 w-6 text-purple-600" />
                </div>
              </div>
              <div>
                <p className="text-sm text-purple-600 font-medium mb-1">Average Donation</p>
                <p className="text-2xl font-bold text-purple-700">
                  {summaryLoading ? '...' : formatCurrency(summary?.average_donation || 0)}
                </p>
              </div>
            </div>

            <div className="bg-orange-50 p-6 rounded-lg">
              <div className="flex items-center justify-between mb-4">
                <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center">
                  <Repeat className="h-6 w-6 text-orange-600" />
                </div>
              </div>
              <div>
                <p className="text-sm text-orange-600 font-medium mb-1">Recurring Monthly</p>
                <p className="text-2xl font-bold text-orange-700">
                  {summaryLoading ? '...' : formatCurrency(summary?.recurring_monthly_total || 0)}
                </p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold">Top Campaigns</h3>
                  <Button variant="ghost" size="sm">
                    <Eye className="h-4 w-4" />
                  </Button>
                </div>
                <div className="space-y-4">
                  {summary?.top_campaigns?.slice(0, 5).map((campaign) => (
                    <div key={campaign.id} className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="font-medium">{campaign.name}</span>
                        <span className="text-sm text-gray-600">
                          {formatCurrency(campaign.raised)} / {formatCurrency(campaign.goal)}
                        </span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-primary h-2 rounded-full transition-all"
                          style={{ width: `${Math.min((campaign.raised / campaign.goal) * 100, 100)}%` }}
                        />
                      </div>
                      <div className="flex justify-between text-sm text-gray-500">
                        <span>{((campaign.raised / campaign.goal) * 100).toFixed(1)}% complete</span>
                        <span>{campaign.donor_count} donors</span>
                      </div>
                    </div>
                  )) || (
                    <div className="text-center text-gray-500 py-8">
                      No campaigns found
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold">Donation Types</h3>
                  <Button variant="ghost" size="sm">
                    <Eye className="h-4 w-4" />
                  </Button>
                </div>
                <div className="space-y-4">
                  {summary?.donation_types?.map((type) => (
                    <div key={type.type} className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-primary/10 rounded-lg flex items-center justify-center">
                          <Gift className="h-4 w-4 text-primary" />
                        </div>
                        <div>
                          <div className="font-medium capitalize">{type.type}</div>
                          <div className="text-sm text-gray-500">{type.count} donations</div>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="font-medium">{formatCurrency(type.total)}</div>
                      </div>
                    </div>
                  )) || (
                    <div className="text-center text-gray-500 py-8">
                      No donation data available
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold">Monthly Giving Trend</h3>
                <Button variant="ghost" size="sm">
                  <Eye className="h-4 w-4" />
                </Button>
              </div>
              <div className="space-y-4">
                {summary?.monthly_trend?.slice(-6).map((month) => (
                  <div key={month.month} className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 bg-primary/10 rounded-lg flex items-center justify-center">
                        <Calendar className="h-4 w-4 text-primary" />
                      </div>
                      <div>
                        <div className="font-medium">{month.month}</div>
                        <div className="text-sm text-gray-500">{month.count} donations</div>
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="font-medium">{formatCurrency(month.total)}</div>
                    </div>
                  </div>
                )) || (
                  <div className="text-center text-gray-500 py-8">
                    No trend data available
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {activeTab === 'donations' && (
        <DonationHistory />
      )}

      {activeTab === 'campaigns' && (
        <CampaignManager />
      )}

      {activeTab === 'recurring' && (
        <RecurringDonations />
      )}

      <DonationForm
        isOpen={showDonationForm}
        onClose={() => setShowDonationForm(false)}
        onSuccess={() => setShowDonationForm(false)}
      />
    </div>
  )
}

export default GivingDashboard