import React, { useState } from 'react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Heart, Shield, Clock, Users } from 'lucide-react'
import DonationForm from '@/components/giving/DonationForm'
import { useTenantStore } from '@/store/tenantStore'

const DonationPage: React.FC = () => {
  const [showDonationForm, setShowDonationForm] = useState(false)
  const { church } = useTenantStore()

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900">Make a Donation</h1>
        <p className="mt-2 text-lg text-gray-600">
          Support {church?.name || 'our church'} with your generous contribution
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Heart className="h-5 w-5 text-primary" />
                Ways to Give
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 border rounded-lg">
                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mb-3">
                    <Heart className="h-5 w-5 text-green-600" />
                  </div>
                  <h3 className="font-semibold mb-2">Tithe</h3>
                  <p className="text-sm text-gray-600">
                    Give 10% of your income as an act of worship and obedience to God.
                  </p>
                </div>

                <div className="p-4 border rounded-lg">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mb-3">
                    <Users className="h-5 w-5 text-blue-600" />
                  </div>
                  <h3 className="font-semibold mb-2">Offering</h3>
                  <p className="text-sm text-gray-600">
                    Give freely above your tithe to support various ministries and outreach programs.
                  </p>
                </div>

                <div className="p-4 border rounded-lg">
                  <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center mb-3">
                    <Clock className="h-5 w-5 text-purple-600" />
                  </div>
                  <h3 className="font-semibold mb-2">Recurring</h3>
                  <p className="text-sm text-gray-600">
                    Set up automatic recurring donations for consistent support.
                  </p>
                </div>

                <div className="p-4 border rounded-lg">
                  <div className="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center mb-3">
                    <Heart className="h-5 w-5 text-orange-600" />
                  </div>
                  <h3 className="font-semibold mb-2">Missions</h3>
                  <p className="text-sm text-gray-600">
                    Support our local and global missions initiatives.
                  </p>
                </div>
              </div>

              <div className="text-center">
                <Button
                  size="lg"
                  onClick={() => setShowDonationForm(true)}
                  className="px-8 py-3 text-lg"
                >
                  <Heart className="h-5 w-5 mr-2" />
                  Give Now
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>

        <div>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Shield className="h-5 w-5 text-green-600" />
                Security & Trust
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-3">
                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                    <Shield className="h-3 w-3 text-green-600" />
                  </div>
                  <div>
                    <h4 className="font-medium text-sm">Secure Processing</h4>
                    <p className="text-xs text-gray-600">Bank-level encryption and PCI compliance</p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                    <Clock className="h-3 w-3 text-blue-600" />
                  </div>
                  <div>
                    <h4 className="font-medium text-sm">Instant Receipts</h4>
                    <p className="text-xs text-gray-600">Email receipts immediately after donation</p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-purple-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                    <Heart className="h-3 w-3 text-purple-600" />
                  </div>
                  <div>
                    <h4 className="font-medium text-sm">Tax Deductible</h4>
                    <p className="text-xs text-gray-600">All donations are tax-deductible</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      <DonationForm
        isOpen={showDonationForm}
        onClose={() => setShowDonationForm(false)}
        onSuccess={() => setShowDonationForm(false)}
        className="max-w-2xl mx-auto"
      />
    </div>
  )
}

export default DonationPage