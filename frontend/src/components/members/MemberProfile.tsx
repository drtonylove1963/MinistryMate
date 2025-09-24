import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  Mail,
  Phone,
  MapPin,
  Calendar,
  Users,
  Edit,
  DollarSign,
  Clock
} from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'

import { Table } from '@/components/ui/Table'
import { api } from '@/lib/api'
import { Member } from '@/types/member'

interface MemberProfileProps {
  memberId: string
  onEdit?: (member: Member) => void
  className?: string
}

const MemberProfile: React.FC<MemberProfileProps> = ({
  memberId,
  onEdit,
  className,
}) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'giving' | 'attendance'>('overview')

  const { data: member, isLoading } = useQuery({
    queryKey: ['member', memberId],
    queryFn: async () => {
      const response = await api.get(`/members/${memberId}`)
      return response.data
    },
  })

  const { data: givingHistory } = useQuery({
    queryKey: ['member-giving', memberId],
    queryFn: async () => {
      const response = await api.get(`/members/${memberId}/giving`)
      return response.data
    },
    enabled: activeTab === 'giving',
  })

  const { data: attendance } = useQuery({
    queryKey: ['member-attendance', memberId],
    queryFn: async () => {
      const response = await api.get(`/members/${memberId}/attendance`)
      return response.data
    },
    enabled: activeTab === 'attendance',
  })

  if (isLoading) {
    return (
      <Card className={className}>
        <CardContent className="p-6">
          <div className="animate-pulse space-y-4">
            <div className="h-32 bg-gray-200 rounded-lg" />
            <div className="grid grid-cols-2 gap-4">
              <div className="h-16 bg-gray-200 rounded-lg" />
              <div className="h-16 bg-gray-200 rounded-lg" />
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!member) {
    return (
      <Card className={className}>
        <CardContent className="p-6">
          <div className="text-center text-gray-500">
            Member not found
          </div>
        </CardContent>
      </Card>
    )
  }

  const givingColumns = [
    { key: 'date', label: 'Date', render: (value: any) => new Date(value).toLocaleDateString() },
    { key: 'amount', label: 'Amount', render: (value: any) => `$${value.toFixed(2)}` },
    { key: 'type', label: 'Type' },
    { key: 'campaign', label: 'Campaign' },
  ]

  const attendanceColumns = [
    { key: 'date', label: 'Date', render: (value: any) => new Date(value).toLocaleDateString() },
    { key: 'service', label: 'Service' },
    { key: 'type', label: 'Type' },
  ]

  return (
    <Card className={className}>
      <CardContent className="p-6">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-4">
            <div className="w-20 h-20 bg-primary/10 rounded-full flex items-center justify-center">
              <span className="text-primary text-2xl font-bold">
                {member.name.charAt(0).toUpperCase()}
              </span>
            </div>
            <div>
              <h2 className="text-2xl font-bold">{member.name}</h2>
              <p className="text-gray-600">{member.email}</p>
              <div className="flex items-center gap-2 mt-1">
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                  member.membership_status === 'active'
                    ? 'bg-green-100 text-green-800'
                    : member.membership_status === 'inactive'
                    ? 'bg-gray-100 text-gray-800'
                    : 'bg-blue-100 text-blue-800'
                }`}>
                  {member.membership_status}
                </span>
              </div>
            </div>
          </div>
          <Button onClick={() => onEdit?.(member)}>
            <Edit className="h-4 w-4 mr-2" />
            Edit
          </Button>
        </div>

        <div className="flex gap-6 mb-6">
          <button
            onClick={() => setActiveTab('overview')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              activeTab === 'overview'
                ? 'bg-primary text-primary-foreground'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            Overview
          </button>
          <button
            onClick={() => setActiveTab('giving')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              activeTab === 'giving'
                ? 'bg-primary text-primary-foreground'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            Giving
          </button>
          <button
            onClick={() => setActiveTab('attendance')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              activeTab === 'attendance'
                ? 'bg-primary text-primary-foreground'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            Attendance
          </button>
        </div>

        {activeTab === 'overview' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="flex items-center gap-3">
                  <Calendar className="h-8 w-8 text-primary" />
                  <div>
                    <p className="text-sm text-gray-600">Join Date</p>
                    <p className="font-semibold">
                      {member.join_date ? new Date(member.join_date).toLocaleDateString() : 'N/A'}
                    </p>
                  </div>
                </div>
              </div>

              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="flex items-center gap-3">
                  <Users className="h-8 w-8 text-primary" />
                  <div>
                    <p className="text-sm text-gray-600">Groups</p>
                    <p className="font-semibold">{member.groups?.length || 0}</p>
                  </div>
                </div>
              </div>

              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="flex items-center gap-3">
                  <DollarSign className="h-8 w-8 text-primary" />
                  <div>
                    <p className="text-sm text-gray-600">Total Giving</p>
                    <p className="font-semibold">$0.00</p>
                  </div>
                </div>
              </div>

              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="flex items-center gap-3">
                  <Clock className="h-8 w-8 text-primary" />
                  <div>
                    <p className="text-sm text-gray-600">Last Visit</p>
                    <p className="font-semibold">N/A</p>
                  </div>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="font-semibold mb-3">Contact Information</h3>
                <div className="space-y-2">
                  {member.phone && (
                    <div className="flex items-center gap-2 text-sm">
                      <Phone className="h-4 w-4 text-gray-400" />
                      <span>{member.phone}</span>
                    </div>
                  )}
                  {member.email && (
                    <div className="flex items-center gap-2 text-sm">
                      <Mail className="h-4 w-4 text-gray-400" />
                      <span>{member.email}</span>
                    </div>
                  )}
                  {member.address && (
                    <div className="flex items-center gap-2 text-sm">
                      <MapPin className="h-4 w-4 text-gray-400" />
                      <span>
                        {member.address}, {member.city} {member.state} {member.zip_code}
                      </span>
                    </div>
                  )}
                </div>
              </div>

              <div>
                <h3 className="font-semibold mb-3">Personal Information</h3>
                <div className="space-y-2 text-sm">
                  {member.date_of_birth && (
                    <div>
                      <span className="text-gray-600">Date of Birth:</span>
                      <span className="ml-2">
                        {new Date(member.date_of_birth).toLocaleDateString()}
                      </span>
                    </div>
                  )}
                  {member.gender && (
                    <div>
                      <span className="text-gray-600">Gender:</span>
                      <span className="ml-2 capitalize">{member.gender}</span>
                    </div>
                  )}
                  {member.marital_status && (
                    <div>
                      <span className="text-gray-600">Marital Status:</span>
                      <span className="ml-2 capitalize">{member.marital_status}</span>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {member.notes && (
              <div>
                <h3 className="font-semibold mb-3">Notes</h3>
                <p className="text-sm text-gray-600">{member.notes}</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'giving' && (
          <div>
            <h3 className="font-semibold mb-4">Giving History</h3>
            <Table
              data={givingHistory || []}
              columns={givingColumns}
              emptyMessage="No giving history found"
            />
          </div>
        )}

        {activeTab === 'attendance' && (
          <div>
            <h3 className="font-semibold mb-4">Attendance History</h3>
            <Table
              data={attendance || []}
              columns={attendanceColumns}
              emptyMessage="No attendance records found"
            />
          </div>
        )}
      </CardContent>
    </Card>
  )
}

export default MemberProfile