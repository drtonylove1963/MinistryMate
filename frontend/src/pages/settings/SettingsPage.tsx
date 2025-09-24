import React, { useState } from 'react'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
// import { Modal } from '@/components/ui/Modal'
import { useTenantStore } from '@/store/tenantStore'
// import { useAuthStore } from '@/store/authStore'
import {
  Settings,
  User,
  Bell,
  Palette,
  CreditCard,
  Mail,
  Shield,
  Database,
  Save,
  Upload
} from 'lucide-react'

const SettingsPage: React.FC = () => {
  const { church, branding, settings } = useTenantStore()
  // const { user } = useAuthStore()
  const [activeTab, setActiveTab] = useState('general')
  // const [showBrandingModal, setShowBrandingModal] = useState(false)
  const [loading, setLoading] = useState(false)

  const handleSaveSettings = async () => {
    setLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000))
      // Here you would call your API to save settings
      console.log('Settings saved:', { church, branding, settings })
    } catch (error) {
      console.error('Failed to save settings:', error)
    } finally {
      setLoading(false)
    }
  }

  const settingsTabs = [
    { id: 'general', name: 'General', icon: Settings },
    { id: 'branding', name: 'Branding', icon: Palette },
    { id: 'users', name: 'Users', icon: User },
    { id: 'notifications', name: 'Notifications', icon: Bell },
    { id: 'payments', name: 'Payments', icon: CreditCard },
    { id: 'email', name: 'Email', icon: Mail },
    { id: 'security', name: 'Security', icon: Shield },
    { id: 'data', name: 'Data & Privacy', icon: Database },
  ]

  const renderGeneralSettings = () => (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Church Information</CardTitle>
          <CardDescription>Basic information about your church</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Church Name
              </label>
              <Input value={church?.name || ''} disabled />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Subdomain
              </label>
              <Input value={church?.subdomain || ''} disabled />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Email
              </label>
              <Input value={church?.email || ''} disabled />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Phone
              </label>
              <Input value={church?.phone || ''} disabled />
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Regional Settings</CardTitle>
          <CardDescription>Configure regional preferences</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Timezone
              </label>
              <Input value={settings?.timezone || 'UTC'} disabled />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Currency
              </label>
              <Input value={settings?.currency || 'USD'} disabled />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Language
              </label>
              <Input value={settings?.language || 'en'} disabled />
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Feature Settings</CardTitle>
          <CardDescription>Enable or disable features</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex items-center justify-between p-4 border rounded-lg">
              <div>
                <h4 className="font-medium">Online Giving</h4>
                <p className="text-sm text-gray-600">Allow online donations</p>
              </div>
              <div className={`w-12 h-6 rounded-full p-1 ${settings?.enable_online_giving ? 'bg-green-500' : 'bg-gray-300'}`}>
                <div className={`bg-white w-4 h-4 rounded-full transition-transform ${settings?.enable_online_giving ? 'transform translate-x-6' : ''}`}></div>
              </div>
            </div>
            <div className="flex items-center justify-between p-4 border rounded-lg">
              <div>
                <h4 className="font-medium">Member Portal</h4>
                <p className="text-sm text-gray-600">Enable member self-service</p>
              </div>
              <div className={`w-12 h-6 rounded-full p-1 ${settings?.enable_member_portal ? 'bg-green-500' : 'bg-gray-300'}`}>
                <div className={`bg-white w-4 h-4 rounded-full transition-transform ${settings?.enable_member_portal ? 'transform translate-x-6' : ''}`}></div>
              </div>
            </div>
            <div className="flex items-center justify-between p-4 border rounded-lg">
              <div>
                <h4 className="font-medium">Check-in System</h4>
                <p className="text-sm text-gray-600">Enable event check-in</p>
              </div>
              <div className={`w-12 h-6 rounded-full p-1 ${settings?.enable_check_in ? 'bg-green-500' : 'bg-gray-300'}`}>
                <div className={`bg-white w-4 h-4 rounded-full transition-transform ${settings?.enable_check_in ? 'transform translate-x-6' : ''}`}></div>
              </div>
            </div>
            <div className="flex items-center justify-between p-4 border rounded-lg">
              <div>
                <h4 className="font-medium">Email Verification</h4>
                <p className="text-sm text-gray-600">Require email verification</p>
              </div>
              <div className={`w-12 h-6 rounded-full p-1 ${settings?.require_email_verification ? 'bg-green-500' : 'bg-gray-300'}`}>
                <div className={`bg-white w-4 h-4 rounded-full transition-transform ${settings?.require_email_verification ? 'transform translate-x-6' : ''}`}></div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )

  const renderBrandingSettings = () => (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Church Branding</CardTitle>
          <CardDescription>Customize your church's appearance</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Primary Color
              </label>
              <div className="flex items-center space-x-2">
                <div
                  className="w-8 h-8 rounded border"
                  style={{ backgroundColor: branding?.primary_color || '#2563eb' }}
                ></div>
                <Input value={branding?.primary_color || '#2563eb'} disabled />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Secondary Color
              </label>
              <div className="flex items-center space-x-2">
                <div
                  className="w-8 h-8 rounded border"
                  style={{ backgroundColor: branding?.secondary_color || '#7c3aed' }}
                ></div>
                <Input value={branding?.secondary_color || '#7c3aed'} disabled />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Accent Color
              </label>
              <div className="flex items-center space-x-2">
                <div
                  className="w-8 h-8 rounded border"
                  style={{ backgroundColor: branding?.accent_color || '#06b6d4' }}
                ></div>
                <Input value={branding?.accent_color || '#06b6d4'} disabled />
              </div>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Font Family
            </label>
            <Input value={branding?.font_family || 'Inter, sans-serif'} disabled />
          </div>

          <div className="flex justify-between items-center">
            <div>
              <h4 className="font-medium">Logo Upload</h4>
              <p className="text-sm text-gray-600">Upload your church logo</p>
            </div>
            <Button variant="outline" className="flex items-center space-x-2">
              <Upload className="w-4 h-4" />
              <span>Upload Logo</span>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )

  const renderContent = () => {
    switch (activeTab) {
      case 'general':
        return renderGeneralSettings()
      case 'branding':
        return renderBrandingSettings()
      default:
        return (
          <Card>
            <CardContent className="p-6">
              <div className="text-center py-12">
                <div className="text-gray-400 text-6xl mb-4">🚧</div>
                <h3 className="text-lg font-medium text-gray-900 mb-2">Coming Soon</h3>
                <p className="text-gray-600">
                  This settings section is under development.
                </p>
              </div>
            </CardContent>
          </Card>
        )
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
          <p className="mt-1 text-sm text-gray-600">
            Configure your church settings and preferences.
          </p>
        </div>
        <Button
          onClick={handleSaveSettings}
          disabled={loading}
          className="flex items-center space-x-2"
        >
          <Save className="w-4 h-4" />
          <span>{loading ? 'Saving...' : 'Save Changes'}</span>
        </Button>
      </div>

      {/* Settings Navigation */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8 overflow-x-auto">
          {settingsTabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`group inline-flex items-center py-2 px-1 border-b-2 font-medium text-sm min-w-max ${
                activeTab === tab.id
                  ? 'border-primary text-primary'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <tab.icon className={`mr-2 h-5 w-5 ${
                activeTab === tab.id ? 'text-primary' : 'text-gray-400 group-hover:text-gray-500'
              }`} />
              {tab.name}
            </button>
          ))}
        </nav>
      </div>

      {/* Settings Content */}
      {renderContent()}
    </div>
  )
}

export default SettingsPage