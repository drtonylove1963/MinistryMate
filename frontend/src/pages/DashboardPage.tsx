import React from 'react'
import { useMembers } from '@/hooks/useMembers'
import { useDonationAnalytics } from '@/hooks/useDonations'
import { useAuthStore } from '@/store/authStore'
import { useTenantStore } from '@/store/tenantStore'
import { tenantManager } from '@/lib/tenant'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import StatsCard from '@/components/dashboard/StatsCard'
import RecentActivity from '@/components/dashboard/RecentActivity'
import LoadingSpinner from '@/components/ui/LoadingSpinner'
import { formatNumber } from '@/lib/utils'

const DashboardPage: React.FC = () => {
  const { user } = useAuthStore()
  const { church } = useTenantStore()

  // Get member stats
  const { stats: memberStats, isLoading: membersLoading } = useMembers()

  // Get donation analytics
  const { analytics: donationAnalytics, isLoading: donationsLoading } = useDonationAnalytics()

  if (membersLoading || donationsLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <LoadingSpinner size="lg" text="Loading dashboard..." />
      </div>
    )
  }

  // Dashboard stats
  const stats = [
    {
      title: 'Total Members',
      value: formatNumber(memberStats.total_members || 0),
      change: '+12%',
      changeType: 'positive' as const,
      icon: '👥',
    },
    {
      title: 'Total Donations',
      value: tenantManager.formatCurrency(donationAnalytics.total_donations || 0),
      change: '+23%',
      changeType: 'positive' as const,
      icon: '💰',
    },
    {
      title: 'Average Donation',
      value: tenantManager.formatCurrency(donationAnalytics.average_donation || 0),
      change: '+5%',
      changeType: 'positive' as const,
      icon: '📊',
    },
    {
      title: 'Active Members',
      value: formatNumber(memberStats.active_members || 0),
      change: '+8%',
      changeType: 'positive' as const,
      icon: '✅',
    },
  ]

  // Quick actions based on user role
  const quickActions = [
    {
      title: 'Add Member',
      description: 'Register a new church member',
      href: '/members?action=add',
      icon: '➕',
      color: 'bg-blue-500',
      roles: ['super_admin', 'church_admin', 'pastor'],
    },
    {
      title: 'Process Donation',
      description: 'Record a new donation',
      href: '/donate',
      icon: '💳',
      color: 'bg-green-500',
      roles: ['super_admin', 'church_admin', 'pastor'],
    },
    {
      title: 'View Reports',
      description: 'Access financial and member reports',
      href: '/giving',
      icon: '📈',
      color: 'bg-purple-500',
      roles: ['super_admin', 'church_admin'],
    },
    {
      title: 'Member Directory',
      description: 'Browse all church members',
      href: '/members',
      icon: '📇',
      color: 'bg-orange-500',
      roles: ['super_admin', 'church_admin', 'pastor', 'member'],
    },
  ]

  // Filter quick actions based on user role
  const userRole = user?.role || 'member'
  const availableActions = quickActions.filter(action =>
    !action.roles || action.roles.includes(userRole)
  )

  return (
    <div className="space-y-6">
      {/* Welcome header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-600">
          Welcome back, {user?.first_name}! Here's what's happening with {church?.name}.
        </p>
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <StatsCard
            key={stat.title}
            title={stat.title}
            value={stat.value}
            change={stat.change}
            changeType={stat.changeType}
            icon={stat.icon}
          />
        ))}
      </div>

      {/* Quick actions */}
      {availableActions.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>
              Common tasks you can perform
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {availableActions.map((action) => (
                <a
                  key={action.title}
                  href={action.href}
                  className="group relative p-6 rounded-lg border border-gray-200 hover:border-gray-300 hover:shadow-sm transition-all cursor-pointer"
                >
                  <div className={`${action.color} w-12 h-12 rounded-lg flex items-center justify-center mb-4`}>
                    <span className="text-2xl">{action.icon}</span>
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 group-hover:text-primary">
                    {action.title}
                  </h3>
                  <p className="mt-1 text-sm text-gray-600">
                    {action.description}
                  </p>
                </a>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Recent activity and additional info */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Recent activity */}
        <RecentActivity />

        {/* Upcoming events/notifications */}
        <Card>
          <CardHeader>
            <CardTitle>Announcements</CardTitle>
            <CardDescription>
              Important updates and notifications
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="p-4 bg-blue-50 rounded-lg">
                <h4 className="text-sm font-medium text-blue-900">Welcome to MinistryMate!</h4>
                <p className="mt-1 text-sm text-blue-700">
                  Get started by exploring the dashboard features or adding your first member.
                </p>
              </div>
              <div className="p-4 bg-green-50 rounded-lg">
                <h4 className="text-sm font-medium text-green-900">Setup Complete</h4>
                <p className="mt-1 text-sm text-green-700">
                  Your church management system is ready to use. Check out the settings to customize your experience.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default DashboardPage