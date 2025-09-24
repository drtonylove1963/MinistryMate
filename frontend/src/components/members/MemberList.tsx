import React, { useState } from 'react'
import { Plus, Search, Filter } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'

import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'
import { Table, type TableColumn } from '@/components/ui/Table'


import { Member } from '@/types/member'
import { api } from '@/lib/api'

interface MemberListProps {
  onMemberSelect?: (member: Member) => void
  onCreateMember?: () => void
  className?: string
}

const MemberList: React.FC<MemberListProps> = ({
  onMemberSelect,
  onCreateMember,
  className,
}) => {
  const [searchTerm, setSearchTerm] = useState('')
  const [showFilters, setShowFilters] = useState(false)

  const { data: members, isLoading } = useQuery({
    queryKey: ['members', searchTerm],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (searchTerm) params.append('search', searchTerm)

      const response = await api.get(`/members?${params}`)
      return response.data
    },
  })

  const columns: TableColumn<Member>[] = [
    {
      key: 'name',
      label: 'Name',
      sortable: true,
      render: (value: any, member: Member) => (
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center">
            <span className="text-primary font-medium">
              {value.charAt(0).toUpperCase()}
            </span>
          </div>
          <div>
            <div className="font-medium">{value}</div>
            <div className="text-sm text-gray-500">{member.user?.email}</div>
          </div>
        </div>
      ),
    },
    {
      key: 'phone',
      label: 'Phone',
      render: (value: any) => value || '-',
    },
    {
      key: 'membership_status',
      label: 'Status',
      sortable: true,
      render: (value: any) => {
        const statusColors = {
          active: 'bg-green-100 text-green-800',
          inactive: 'bg-gray-100 text-gray-800',
          visitor: 'bg-blue-100 text-blue-800',
        }
        return (
          <span
            className={`px-2 py-1 rounded-full text-xs font-medium ${
              statusColors[value as keyof typeof statusColors] || 'bg-gray-100 text-gray-800'
            }`}
          >
            {value}
          </span>
        )
      },
    },
    {
      key: 'join_date',
      label: 'Join Date',
      sortable: true,
      render: (value: any) => value ? new Date(value).toLocaleDateString() : '-',
    },
    {
      key: 'groups',
      label: 'Groups',
      render: (value: any) => {
        if (!value || !Array.isArray(value)) return '-'
        return (
          <div className="flex flex-wrap gap-1">
            {value.slice(0, 2).map((group, index) => (
              <span
                key={index}
                className="px-2 py-1 bg-gray-100 text-gray-700 rounded-full text-xs"
              >
                {group}
              </span>
            ))}
            {value.length > 2 && (
              <span className="text-xs text-gray-500">+{value.length - 2}</span>
            )}
          </div>
        )
      },
    },
  ]

  const handleRowClick = (member: any) => {
    onMemberSelect?.(member)
  }

  const filteredMembers = members?.filter((member: any) =>
    `${member.user?.first_name} ${member.user?.last_name}`.toLowerCase().includes(searchTerm.toLowerCase()) ||
    member.user?.email.toLowerCase().includes(searchTerm.toLowerCase())
  ) || []

  return (
    <Card className={className}>
      <CardContent className="p-6">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-semibold">Members</h2>
            <p className="text-gray-600">Manage your church members</p>
          </div>
          <Button onClick={onCreateMember}>
            <Plus className="h-4 w-4 mr-2" />
            Add Member
          </Button>
        </div>

        <div className="flex items-center gap-4 mb-6">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search members..."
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

        <Table
          data={filteredMembers}
          columns={columns}
          loading={isLoading}
          emptyMessage="No members found"
          onRowClick={handleRowClick}
          className="min-h-[400px]"
        />
      </CardContent>
    </Card>
  )
}

export default MemberList