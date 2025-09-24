import {
  Member,
  MemberCreate,
  MemberUpdate,
  MemberList,
  MemberResponse,
  MemberProfile,
  MemberStatus
} from '@/types/member'
import { Gender, MaritalStatus } from '@/types/church'
import { tenantManager } from '@/lib/tenant'
import { MapperUtils } from './index'

/**
 * Mapper utilities for converting between different Member representations
 * Handles API responses, form data, and display formats
 */

export class MemberMapper {
  /**
   * Convert API response to Member domain object
   */
  static toDomain(apiResponse: MemberResponse): Member {
    return {
      id: apiResponse.id,
      user_id: apiResponse.user_id,
      membership_date: apiResponse.membership_date,
      baptism_date: apiResponse.baptism_date,
      birth_date: apiResponse.birth_date,
      gender: apiResponse.gender,
      marital_status: apiResponse.marital_status,
      address: apiResponse.address,
      city: apiResponse.city,
      state: apiResponse.state,
      postal_code: apiResponse.postal_code,
      country: apiResponse.country,
      phone: apiResponse.phone,
      emergency_contact_name: apiResponse.emergency_contact_name,
      emergency_contact_phone: apiResponse.emergency_contact_phone,
      skills: apiResponse.skills || [],
      interests: apiResponse.interests || [],
      bio: apiResponse.bio,
      photo_url: apiResponse.photo_url,
      is_active: apiResponse.is_active,
      status: apiResponse.status,
      created_at: apiResponse.created_at,
      updated_at: apiResponse.updated_at,
      user: apiResponse.user,
    }
  }

  /**
   * Convert form data to MemberCreate object for API
   */
  static toCreate(formData: Partial<MemberFormData>): MemberCreate {
    return {
      user_id: formData.user_id,
      membership_date: formData.membership_date || new Date().toISOString().split('T')[0],
      baptism_date: formData.baptism_date,
      birth_date: formData.birth_date,
      gender: formData.gender,
      marital_status: formData.marital_status,
      address: formData.address,
      city: formData.city,
      state: formData.state,
      postal_code: formData.postal_code,
      country: formData.country,
      phone: formData.phone,
      emergency_contact_name: formData.emergency_contact_name,
      emergency_contact_phone: formData.emergency_contact_phone,
      skills: formData.skills || [],
      interests: formData.interests || [],
      bio: formData.bio,
      photo_url: formData.photo_url,
      is_active: formData.is_active ?? true,
      status: formData.status || MemberStatus.ACTIVE,
    }
  }

  /**
   * Convert form data to MemberUpdate object for API
   */
  static toUpdate(formData: Partial<MemberFormData>): MemberUpdate {
    return {
      user_id: formData.user_id,
      membership_date: formData.membership_date,
      baptism_date: formData.baptism_date,
      birth_date: formData.birth_date,
      gender: formData.gender,
      marital_status: formData.marital_status,
      address: formData.address,
      city: formData.city,
      state: formData.state,
      postal_code: formData.postal_code,
      country: formData.country,
      phone: formData.phone,
      emergency_contact_name: formData.emergency_contact_name,
      emergency_contact_phone: formData.emergency_contact_phone,
      skills: formData.skills,
      interests: formData.interests,
      bio: formData.bio,
      photo_url: formData.photo_url,
      is_active: formData.is_active,
      status: formData.status,
    }
  }

  /**
   * Convert Member domain object to MemberList for display
   */
  static toList(member: MemberResponse): MemberList {
    return {
      id: member.id,
      user_id: member.user_id,
      first_name: member.user.first_name,
      last_name: member.user.last_name,
      email: member.user.email,
      phone: member.user.phone,
      status: member.status,
      membership_date: member.membership_date,
      photo_url: member.photo_url,
      is_active: member.is_active,
      groups_count: member.groups?.length || 0,
      donations_count: member.giving_summary?.donation_count || 0,
      total_donations: member.giving_summary?.total_donations || 0,
    }
  }

  /**
   * Convert API response to MemberProfile for detailed view
   */
  static toProfile(apiResponse: MemberResponse): MemberProfile {
    return {
      id: apiResponse.id,
      user_id: apiResponse.user_id,
      membership_date: apiResponse.membership_date,
      baptism_date: apiResponse.baptism_date,
      birth_date: apiResponse.birth_date,
      gender: apiResponse.gender,
      marital_status: apiResponse.marital_status,
      address: apiResponse.address,
      city: apiResponse.city,
      state: apiResponse.state,
      postal_code: apiResponse.postal_code,
      country: apiResponse.country,
      phone: apiResponse.phone,
      emergency_contact_name: apiResponse.emergency_contact_name,
      emergency_contact_phone: apiResponse.emergency_contact_phone,
      skills: apiResponse.skills || [],
      interests: apiResponse.interests || [],
      bio: apiResponse.bio,
      photo_url: apiResponse.photo_url,
      is_active: apiResponse.is_active,
      created_at: apiResponse.created_at,
      updated_at: apiResponse.updated_at,
      user: {
        id: apiResponse.user.id,
        email: apiResponse.user.email,
        first_name: apiResponse.user.first_name,
        last_name: apiResponse.user.last_name,
        phone: apiResponse.user.phone,
        is_active: apiResponse.user.is_active,
        role: apiResponse.user.role,
        created_at: (apiResponse.user as any)?.created_at || apiResponse.created_at,
      },
      groups: apiResponse.groups || [],
      ministries: apiResponse.ministries || [],
      giving_summary: apiResponse.giving_summary || {
        total_donations: 0,
        donation_count: 0,
        average_donation: 0,
        recurring_donations_count: 0,
        recurring_donations_total: 0,
      },
      recent_donations: [],
      attendance_records: [],
    }
  }

  /**
   * Convert Member domain object to form data
   */
  static toFormData(member: Member): MemberFormData {
    return {
      user_id: member.user_id,
      membership_date: member.membership_date,
      baptism_date: member.baptism_date,
      birth_date: member.birth_date,
      gender: member.gender,
      marital_status: member.marital_status,
      address: member.address,
      city: member.city,
      state: member.state,
      postal_code: member.postal_code,
      country: member.country,
      phone: member.phone,
      emergency_contact_name: member.emergency_contact_name,
      emergency_contact_phone: member.emergency_contact_phone,
      skills: member.skills || [],
      interests: member.interests || [],
      bio: member.bio,
      photo_url: member.photo_url,
      is_active: member.is_active,
      status: member.status,
    }
  }

  /**
   * Format member full name
   */
  static formatFullName(member: Member | MemberList | MemberProfile): string {
    if ('user' in member && member.user) {
      return `${member.user.first_name} ${member.user.last_name}`.trim()
    }
    if ('first_name' in member && 'last_name' in member) {
      return `${member.first_name} ${member.last_name}`.trim()
    }
    return ''
  }

  /**
   * Format member address
   */
  static formatAddress(member: Member | MemberProfile): string {
    const parts = [
      member.address || '',
      member.city || '',
      member.state || '',
      member.postal_code || '',
      member.country || '',
    ].filter(Boolean)

    return parts.join(', ')
  }

  /**
   * Calculate member age from birth date
   */
  static calculateAge(birthDate?: string): number {
    if (!birthDate) return 0

    const birth = new Date(birthDate)
    const today = new Date()

    let age = today.getFullYear() - birth.getFullYear()
    const monthDiff = today.getMonth() - birth.getMonth()

    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
      age--
    }

    return age
  }

  /**
   * Get membership duration in years
   */
  static getMembershipDuration(member: Member | MemberProfile): string {
    if (!member.membership_date) return 'Unknown'

    const membershipDate = new Date(member.membership_date)
    const today = new Date()
    const diffTime = Math.abs(today.getTime() - membershipDate.getTime())
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
    const diffYears = Math.floor(diffDays / 365)
    const diffMonths = Math.floor((diffDays % 365) / 30)

    if (diffYears === 0) {
      return `${diffMonths} month${diffMonths !== 1 ? 's' : ''}`
    }

    return `${diffYears} year${diffYears !== 1 ? 's' : ''}${diffMonths > 0 ? `, ${diffMonths} month${diffMonths !== 1 ? 's' : ''}` : ''}`
  }

  /**
   * Validate member data
   */
  static validate(member: Partial<Member>): { isValid: boolean; errors: string[] } {
    const errors: string[] = []

    if (!member.user_id) {
      errors.push('User ID is required')
    }

    if (!member.membership_date) {
      errors.push('Membership date is required')
    }

    if (member.birth_date) {
      const birthDate = new Date(member.birth_date)
      const today = new Date()

      if (birthDate > today) {
        errors.push('Birth date cannot be in the future')
      }
    }

    if (member.phone && !this.validatePhone(member.phone)) {
      errors.push('Invalid phone number format')
    }


    return {
      isValid: errors.length === 0,
      errors
    }
  }

  /**
   * Validate phone number format
   */
  private static validatePhone(phone: string): boolean {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/
    return phoneRegex.test(phone.replace(/[\s\-\(\)]/g, ''))
  }

  /**
   * Validate email format
   */
  // private static validateEmail(email: string): boolean {
    // const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    // return emailRegex.test(email)
  // }
}

/**
 * Form data interface for member forms
 */
export interface MemberFormData {
  user_id?: number
  membership_date?: string
  baptism_date?: string
  birth_date?: string
  gender?: Gender
  marital_status?: MaritalStatus
  address?: string
  city?: string
  state?: string
  postal_code?: string
  country?: string
  phone?: string
  emergency_contact_name?: string
  emergency_contact_phone?: string
  skills?: string[]
  interests?: string[]
  bio?: string
  photo_url?: string
  is_active?: boolean
  status?: MemberStatus
}

/**
 * Member display utilities
 */
export class MemberDisplayUtils {
  /**
   * Get status badge configuration
   */
  static getStatusBadge(status: MemberStatus): { label: string; variant: 'default' | 'secondary' | 'destructive' | 'outline' } {
    const statusConfig = {
      [MemberStatus.ACTIVE]: { label: 'Active', variant: 'default' as const },
      [MemberStatus.INACTIVE]: { label: 'Inactive', variant: 'secondary' as const },
      [MemberStatus.PENDING]: { label: 'Pending', variant: 'outline' as const },
      [MemberStatus.VISITOR]: { label: 'Visitor', variant: 'outline' as const },
    }

    return statusConfig[status]
  }

  /**
   * Get gender display text
   */
  static getGenderText(gender?: Gender): string {
    if (!gender) return 'Not specified'
    return gender.charAt(0).toUpperCase() + gender.slice(1)
  }

  /**
   * Get marital status display text
   */
  static getMaritalStatusText(status?: MaritalStatus): string {
    if (!status) return 'Not specified'
    return status.charAt(0).toUpperCase() + status.slice(1).replace('_', ' ')
  }

  /**
   * Format skills for display
   */
  static formatSkills(skills?: string[]): string {
    if (!skills || skills.length === 0) return 'No skills listed'
    return skills.join(', ')
  }

  /**
   * Format interests for display
   */
  static formatInterests(interests?: string[]): string {
    if (!interests || interests.length === 0) return 'No interests listed'
    return interests.join(', ')
  }

  /**
   * Get member initials for avatar display
   */
  static getInitials(member: Member | MemberList | MemberProfile): string {
    let firstName = ''
    let lastName = ''

    if ('user' in member) {
      firstName = member.user?.first_name || ''
      lastName = member.user?.last_name || ''
    } else if ('first_name' in member && 'last_name' in member) {
      firstName = member.first_name
      lastName = member.last_name
    }

    if (!firstName && !lastName) return '?'
    return `${firstName.charAt(0)}${lastName.charAt(0)}`.toUpperCase()
  }

  /**
   * Format member status with tenant-specific branding
   */
  static getStatusWithBranding(status: MemberStatus): {
    label: string;
    variant: 'default' | 'secondary' | 'destructive' | 'outline'
    color: string
  } {
    const baseConfig = this.getStatusBadge(status)
    const branding = tenantManager.getBranding()

    // Use tenant colors for status styling
    const statusColors = {
      [MemberStatus.ACTIVE]: branding.primary_color,
      [MemberStatus.INACTIVE]: branding.secondary_color,
      [MemberStatus.PENDING]: branding.accent_color,
      [MemberStatus.VISITOR]: '#6b7280',
    }

    return {
      ...baseConfig,
      color: statusColors[status] || statusColors[MemberStatus.ACTIVE] as string
    }
  }

  /**
   * Generate member export data
   */
  static generateExportData(members: MemberResponse[]): Array<{
    id: number
    name: string
    email: string
    phone: string
    status: string
    membershipDate: string
    age: number
    address: string
    groups: string
    totalDonations: number
  }> {
    return members.map(member => ({
      id: member.id,
      name: MemberMapper.formatFullName(member),
      email: member.user?.email || '',
      phone: member.user?.phone || '',
      status: member.status,
      membershipDate: member.membership_date || '',
      age: MemberMapper.calculateAge(member.birth_date),
      address: MemberMapper.formatAddress(member) as string || '',
      groups: member.groups?.map(g => g.name).join('; ') || '',
      totalDonations: member.giving_summary?.total_donations || 0,
    }))
  }

  /**
   * Bulk member validation for imports
   */
  static validateBulkImport(members: Partial<MemberFormData>[]): Array<{
    index: number
    isValid: boolean
    errors: string[]
  }> {
    return members.map((member, index) => {
      const validation = MemberMapper.validate(member)
      return {
        index: index + 1,
        isValid: validation.isValid,
        errors: validation.errors
      }
    })
  }

  /**
   * Get member engagement score
   */
  static calculateEngagementScore(member: MemberProfile): number {
    let score = 0

    // Base membership
    score += member.is_active ? 20 : 0

    // Groups participation (5 points per group)
    score += Math.min(member.groups.length * 5, 25)

    // Ministries involvement (5 points per ministry)
    score += Math.min(member.ministries.length * 5, 25)

    // Giving engagement
    const givingScore = Math.min((member.giving_summary?.total_donations || 0) / 100, 20)
    score += givingScore

    // Recent activity (attendance, recent donations)
    if (member.attendance_records && member.attendance_records.length > 0) {
      score += 10
    }

    return Math.min(Math.round(score), 100)
  }

  /**
   * Get member statistics
   */
  static getMemberStats(members: MemberResponse[]): {
    total: number
    active: number
    inactive: number
    pending: number
    visitors: number
    averageAge: number
    totalGiving: number
    averageGiving: number
  } {
    const stats = {
      total: members.length,
      active: 0,
      inactive: 0,
      pending: 0,
      visitors: 0,
      averageAge: 0,
      totalGiving: 0,
      averageGiving: 0,
    }

    let ageSum = 0
    let ageCount = 0

    members.forEach(member => {
      // Count by status
      switch (member.status) {
        case MemberStatus.ACTIVE:
          stats.active++
          break
        case MemberStatus.INACTIVE:
          stats.inactive++
          break
        case MemberStatus.PENDING:
          stats.pending++
          break
        case MemberStatus.VISITOR:
          stats.visitors++
          break
      }

      // Calculate age statistics
      if (member.birth_date) {
        ageSum += MemberMapper.calculateAge(member.birth_date)
        ageCount++
      }

      // Calculate giving statistics
      stats.totalGiving += member.giving_summary?.total_donations || 0
    })

    stats.averageAge = ageCount > 0 ? Math.round(ageSum / ageCount) : 0
    stats.averageGiving = stats.totalGiving > 0 ? stats.totalGiving / members.length : 0

    return stats
  }

  /**
   * Search and filter members
   */
  static searchMembers(members: MemberResponse[], query: string): MemberResponse[] {
    if (!query.trim()) return members

    const searchTerms = query.toLowerCase().split(' ').filter(Boolean)

    return members.filter(member => {
      const searchableText = [
        member.user.first_name,
        member.user.last_name,
        member.user.email,
        member.phone,
        member.address,
        member.city,
        member.state,
        ...(member.skills || []),
        ...(member.interests || []),
      ].join(' ').toLowerCase()

      return searchTerms.every(term => searchableText.includes(term))
    })
  }

  /**
   * Group members by criteria
   */
  static groupMembersBy<T extends keyof MemberResponse>(
    members: MemberResponse[],
    criteria: T
  ): Record<string, MemberResponse[]> {
    return members.reduce((groups, member) => {
      const key = String(member[criteria] || 'unknown')
      if (!groups[key]) {
        groups[key] = []
      }
      groups[key].push(member)
      return groups
    }, {} as Record<string, MemberResponse[]>)
  }

  /**
   * Format member data for CSV export
   */
  static toCSV(members: MemberResponse[]): string {
    const headers = [
      'ID', 'First Name', 'Last Name', 'Email', 'Phone', 'Status',
      'Membership Date', 'Birth Date', 'Gender', 'Marital Status',
      'Address', 'City', 'State', 'Postal Code', 'Country',
      'Emergency Contact', 'Emergency Phone', 'Skills', 'Interests',
      'Groups', 'Total Donations', 'Donation Count'
    ]

    const rows = members.map(member => [
      member.id,
      member.user.first_name,
      member.user.last_name,
      member.user.email,
      member.user.phone || '',
      member.status,
      member.membership_date || '',
      member.birth_date || '',
      member.gender || '',
      member.marital_status || '',
      member.address || '',
      member.city || '',
      member.state || '',
      member.postal_code || '',
      member.country || '',
      member.emergency_contact_name || '',
      member.emergency_contact_phone || '',
      (member.skills || []).join(';'),
      (member.interests || []).join(';'),
      member.groups?.map(g => g.name).join(';') || '',
      member.giving_summary?.total_donations || 0,
      member.giving_summary?.donation_count || 0,
    ])

    return MapperUtils.generateCSV(headers, rows)
  }
}