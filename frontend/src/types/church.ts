export enum UserRole {
  SUPER_ADMIN = 'super_admin',
  CHURCH_ADMIN = 'church_admin',
  PASTOR = 'pastor',
  MEMBER = 'member'
}

export interface Church {
  id: number
  name: string
  subdomain: string
  address: string
  city: string
  state: string
  postal_code: string
  country: string
  phone: string
  email: string
  website?: string
  description?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ChurchSettings {
  id?: number | null
  church_id?: number | null
  timezone: string
  currency: string
  language: string
  date_format: string
  enable_online_giving: boolean
  enable_member_portal: boolean
  enable_check_in: boolean
  default_role: UserRole
  require_email_verification: boolean
  enable_two_factor: boolean
  session_timeout: number
  custom_settings: Record<string, any>
  created_at?: string | null
  updated_at?: string | null
}

// Note: ChurchRegistrationRequest is defined in auth.ts to avoid circular imports

export interface ChurchCreate {
  name: string
  subdomain: string
  address: string
  city: string
  state: string
  postal_code: string
  country: string
  phone: string
  email: string
  website?: string
  description?: string
}

export interface ChurchUpdate {
  name?: string
  address?: string
  city?: string
  state?: string
  postal_code?: string
  country?: string
  phone?: string
  email?: string
  website?: string
  description?: string
  is_active?: boolean
}

export interface ChurchList {
  id: number
  name: string
  subdomain: string
  city: string
  state: string
  is_active: boolean
  member_count: number
  created_at: string
}

export interface ChurchBranding {
  logo_url?: string
  primary_color?: string
  secondary_color?: string
  accent_color?: string
  font_family?: string
  custom_css?: string
  favicon_url?: string
}

// Base user type for creation
export interface UserCreate {
  email: string
  password: string
  first_name: string
  last_name: string
  phone?: string
}

// Base member profile interface (to avoid circular imports)
export interface BaseMemberProfile {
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
  created_at: string
  updated_at: string
}

export interface DonorProfile {
  id: number
  user_id: number
  total_donations: number
  tax_deductible_amount: number
  donation_count: number
  first_donation_date?: string
  last_donation_date?: string
  average_donation: number
  largest_donation: number
  preferred_donation_type: string
  preferred_category?: string
  has_recurring_donations: boolean
  active_recurring_count: number
  total_recurring_amount: number
  engagement_score: number
  donor_tier: string
  last_receipt_sent?: string
  receipt_count: number
  last_communication?: string
  lifetime_value: number
  created_at: string
  updated_at: string
}

export interface UserPreferences {
  email_notifications: boolean
  sms_notifications: boolean
  newsletter_subscription: boolean
  language: string
  timezone: string
  date_format: string
  theme: 'light' | 'dark' | 'auto'
}

export enum Gender {
  MALE = 'male',
  FEMALE = 'female',
  OTHER = 'other'
}

export enum MaritalStatus {
  SINGLE = 'single',
  MARRIED = 'married',
  DIVORCED = 'divorced',
  WIDOWED = 'widowed'
}