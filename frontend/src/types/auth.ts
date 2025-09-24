import { UserRole, Church, ChurchCreate, UserCreate, BaseMemberProfile, DonorProfile, UserPreferences } from '@/types/church'

export interface User {
  id: number
  email: string
  first_name: string
  last_name: string
  name?: string // For compatibility with some components
  phone?: string
  is_active: boolean
  email_verified: boolean
  role: UserRole
  last_login?: string
  church_id: number
  created_at: string
  updated_at: string
}

export interface Token {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

export interface LoginRequest {
  email: string
  password: string
  remember_me?: boolean
}

export interface RegisterRequest extends UserCreate {
  church_id?: number
}

export interface RefreshTokenRequest {
  refresh_token: string
}

export interface PasswordResetRequest {
  email: string
}

export interface PasswordResetConfirm {
  token: string
  new_password: string
  confirm_password: string
}

export interface EmailVerificationRequest {
  email: string
}

export interface EmailVerificationConfirm {
  token: string
}

export interface PasswordChangeRequest {
  current_password: string
  new_password: string
  confirm_password: string
}

export interface AuthResponse {
  user: User
  token: Token
  church?: Church
}

export interface ChurchRegistrationRequest {
  church: ChurchCreate
  admin: RegisterRequest
}

export interface LogoutResponse {
  message: string
  success: boolean
}

export interface UserProfile {
  user: User
  member_profile?: BaseMemberProfile
  donor_profile?: DonorProfile
  preferences?: UserPreferences
}