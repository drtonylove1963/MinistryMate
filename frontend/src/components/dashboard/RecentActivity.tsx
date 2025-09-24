import React from 'react'
import { cn } from '@/lib/utils'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import { formatRelativeTime } from '@/lib/utils'

interface ActivityItem {
  id: number
  type: 'member' | 'donation' | 'event' | 'system'
  title: string
  description: string
  timestamp: string
  user?: {
    name: string
    avatar?: string
  }
}

const RecentActivity: React.FC = () => {
  // Mock data - in real app, this would come from API
  const activities: ActivityItem[] = [
    {
      id: 1,
      type: 'member',
      title: 'New member registered',
      description: 'John Smith joined the church',
      timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), // 2 hours ago
      user: {
        name: 'Admin User',
      },
    },
    {
      id: 2,
      type: 'donation',
      title: 'Donation received',
      description: '$250 donation from Sarah Johnson',
      timestamp: new Date(Date.now() - 5 * 60 * 60 * 1000).toISOString(), // 5 hours ago
    },
    {
      id: 3,
      type: 'member',
      title: 'Member updated',
      description: 'Contact information updated for Michael Brown',
      timestamp: new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString(), // 1 day ago
    },
    {
      id: 4,
      type: 'system',
      title: 'System update',
      description: 'Monthly report generated successfully',
      timestamp: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(), // 2 days ago
    },
  ]

  const getActivityIcon = (type: ActivityItem['type']) => {
    switch (type) {
      case 'member':
        return '👤'
      case 'donation':
        return '💰'
      case 'event':
        return '📅'
      case 'system':
        return '⚙️'
      default:
        return '📝'
    }
  }

  const getActivityColor = (type: ActivityItem['type']) => {
    switch (type) {
      case 'member':
        return 'bg-blue-100 text-blue-600'
      case 'donation':
        return 'bg-green-100 text-green-600'
      case 'event':
        return 'bg-purple-100 text-purple-600'
      case 'system':
        return 'bg-gray-100 text-gray-600'
      default:
        return 'bg-gray-100 text-gray-600'
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent Activity</CardTitle>
        <CardDescription>
          Latest updates and activities in your church
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {activities.length === 0 ? (
            <div className="text-center py-8">
              <div className="text-gray-400 text-4xl mb-2">📭</div>
              <p className="text-gray-500 text-sm">No recent activity</p>
            </div>
          ) : (
            activities.map((activity) => (
              <div key={activity.id} className="flex items-start space-x-3">
                <div className={cn('flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium', getActivityColor(activity.type))}>
                  {getActivityIcon(activity.type)}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900">
                    {activity.title}
                  </p>
                  <p className="text-sm text-gray-600">
                    {activity.description}
                  </p>
                  <div className="flex items-center mt-1 text-xs text-gray-500">
                    <span>{formatRelativeTime(activity.timestamp)}</span>
                    {activity.user && (
                      <>
                        <span className="mx-1">•</span>
                        <span>by {activity.user.name}</span>
                      </>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
        {activities.length > 0 && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <button className="text-sm font-medium text-primary hover:text-primary/80">
              View all activity →
            </button>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

export default RecentActivity