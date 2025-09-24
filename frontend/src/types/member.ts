import { Gender, MaritalStatus, BaseMemberProfile } from './church'
import type { Donation as DonationType } from './donation'

export enum MemberStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  PENDING = 'pending',
  VISITOR = 'visitor'
}

export interface Member {
  id: number
  user_id: number
  membership_date: string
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
  is_active: boolean
  status: MemberStatus
  created_at: string
  updated_at: string

  // Virtual fields
  user?: {
    id: number
    email: string
    first_name: string
    last_name: string
    phone?: string
    is_active: boolean
    role: string
  }
}

export interface MemberCreate {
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

export interface MemberUpdate {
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

export interface MemberResponse extends Member {
  user: {
    id: number
    email: string
    first_name: string
    last_name: string
    phone?: string
    is_active: boolean
    role: string
  }
  groups?: Group[]
  ministries?: Ministry[]
  giving_summary?: GivingSummary
}

export interface MemberList {
  id: number
  user_id: number
  first_name: string
  last_name: string
  email: string
  phone?: string
  status: MemberStatus
  membership_date: string
  photo_url?: string
  is_active: boolean
  groups_count: number
  donations_count: number
  total_donations: number
}

export interface MemberSummary {
  total_members: number
  active_members: number
  new_members_this_month: number
  new_members_this_year: number
  member_growth_rate: number
  average_membership_duration: number
  gender_distribution: Record<Gender, number>
  age_distribution: Record<string, number>
  status_distribution: Record<MemberStatus, number>
}

export interface MemberStats {
  total_members: number
  active_members: number
  inactive_members: number
  pending_members: number
  new_members_this_month: number
  new_members_this_year: number
  member_growth_rate: number
  average_membership_duration: number
  total_donations: number
  average_donation_per_member: number
  members_with_recurring_giving: number
  members_with_profile_photo: number
}

export interface MemberFilters {
  search?: string
  status?: MemberStatus
  gender?: Gender
  marital_status?: MaritalStatus
  group_id?: number
  ministry_id?: number
  is_active?: boolean
  date_joined_start?: string
  date_joined_end?: string
  has_donations?: boolean
  has_recurring_donations?: boolean
  page?: number
  size?: number
  sort?: string
  order?: 'asc' | 'desc'
}

export interface Group {
  id: number
  name: string
  description?: string
  leader_id: number
  member_count: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Ministry {
  id: number
  name: string
  description?: string
  leader_id: number
  volunteer_count: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface GivingSummary {
  total_donations: number
  donation_count: number
  average_donation: number
  first_donation_date?: string
  last_donation_date?: string
  recurring_donations_count: number
  recurring_donations_total: number
}

export interface MemberProfile extends BaseMemberProfile {
  user: {
    id: number
    email: string
    first_name: string
    last_name: string
    phone?: string
    is_active: boolean
    role: string
    created_at: string
  }
  groups: Group[]
  ministries: Ministry[]
  giving_summary: GivingSummary
  recent_donations: DonationType[]
  attendance_records: AttendanceRecord[]
}

export interface AttendanceRecord {
  id: number
  event_id: number
  event_name: string
  event_date: string
  attendance_status: 'present' | 'absent' | 'excused'
  check_in_time?: string
  check_out_time?: string
}

// Note: Donation type is imported from donation.ts to avoid duplication