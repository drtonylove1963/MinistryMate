import React, { useState } from 'react'

import { Grid, List, UserPlus } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'
import MemberList from './MemberList'
import MemberForm from './MemberForm'
import MemberProfile from './MemberProfile'
import { Member } from '@/types/member'



interface MemberDirectoryProps {
  className?: string
}

const MemberDirectory: React.FC<MemberDirectoryProps> = ({ className }) => {
  const [viewMode, setViewMode] = useState<'list' | 'grid'>('list')
  const [showMemberForm, setShowMemberForm] = useState(false)
  const [selectedMember, setSelectedMember] = useState<Member | null>(null)
  const [editingMember, setEditingMember] = useState<Member | null>(null)

  

  const handleCreateMember = () => {
    setShowMemberForm(true)
  }

  const handleEditMember = (member: Member) => {
    setEditingMember(member)
  }

  const handleMemberSuccess = (member: Member) => {
    setShowMemberForm(false)
    setEditingMember(null)
    setSelectedMember(member)
  }

  const handleMemberSelect = (member: Member) => {
    setSelectedMember(member)
  }

  const handleCloseForms = () => {
    setShowMemberForm(false)
    setEditingMember(null)
  }

  return (
    <div className={className}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Member Directory</h1>
          <p className="text-gray-600">Manage your church members</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex bg-gray-100 rounded-lg p-1">
            <button
              onClick={() => setViewMode('list')}
              className={`p-2 rounded-md transition-colors ${
                viewMode === 'list' ? 'bg-white shadow' : 'text-gray-600'
              }`}
            >
              <List className="h-4 w-4" />
            </button>
            <button
              onClick={() => setViewMode('grid')}
              className={`p-2 rounded-md transition-colors ${
                viewMode === 'grid' ? 'bg-white shadow' : 'text-gray-600'
              }`}
            >
              <Grid className="h-4 w-4" />
            </button>
          </div>
          <Button onClick={handleCreateMember}>
            <UserPlus className="h-4 w-4 mr-2" />
            Add Member
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <MemberList
            onMemberSelect={handleMemberSelect}
            onCreateMember={handleCreateMember}
          />
        </div>

        <div>
          {selectedMember ? (
            <MemberProfile
              memberId={String(selectedMember.id)}
              onEdit={handleEditMember}
            />
          ) : (
            <Card>
              <CardContent className="p-6">
                <div className="text-center text-gray-500">
                  <div className="text-gray-400 text-6xl mb-4">👤</div>
                  <p className="text-sm">Select a member to view details</p>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>

      <MemberForm
        isOpen={showMemberForm}
        onClose={handleCloseForms}
        onSuccess={handleMemberSuccess}
      />

      <MemberForm
        isOpen={!!editingMember}
        onClose={handleCloseForms}
        onSuccess={handleMemberSuccess}
        member={editingMember || undefined}
      />
    </div>
  )
}

export default MemberDirectory