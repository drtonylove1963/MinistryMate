import React from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Button } from '@/components/ui/Button'
import { ArrowLeft } from 'lucide-react'
import MemberProfile from '@/components/members/MemberProfile'
import { useTenantStore } from '@/store/tenantStore'

const MemberDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { church } = useTenantStore()

  if (!id) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <h2 className="text-lg font-medium text-gray-900 mb-2">Invalid Member ID</h2>
          <p className="text-gray-600">Please provide a valid member ID.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Member Details</h1>
          <p className="mt-1 text-sm text-gray-600">
            View and manage member information for {church?.name || 'your church'}
          </p>
        </div>
        <Button
          variant="outline"
          onClick={() => navigate('/members')}
          className="flex items-center gap-2"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Members
        </Button>
      </div>

      <MemberProfile memberId={id} />
    </div>
  )
}

export default MemberDetailPage