import React, { useState } from 'react'
import { Outlet } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import { useTenantStore } from '@/store/tenantStore'
import Header from './Header'
import Sidebar from './Sidebar'

const Layout: React.FC = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const { user } = useAuthStore()
  const { church } = useTenantStore()

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <Sidebar open={sidebarOpen} setOpen={setSidebarOpen} />

      {/* Main content */}
      <div className="lg:pl-64">
        {/* Top header */}
        <Header onMenuClick={() => setSidebarOpen(!sidebarOpen)} />

        {/* Page content */}
        <main className="p-6">
          <div className="max-w-7xl mx-auto">
            {/* Church name header */}
            {church && (
              <div className="mb-6">
                <h1 className="text-2xl font-bold text-gray-900">{church.name}</h1>
                <p className="text-sm text-gray-600">
                  Welcome back, {user?.first_name} {user?.last_name}
                </p>
              </div>
            )}

            {/* Page content */}
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}

export default Layout