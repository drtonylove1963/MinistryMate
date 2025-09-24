export enum DonationStatus {
  PENDING = 'pending',
  COMPLETED = 'completed',
  FAILED = 'failed',
  REFUNDED = 'refunded',
  CANCELLED = 'cancelled'
}

export enum DonationType {
  ONE_TIME = 'one_time',
  RECURRING = 'recurring',
  PLEDGE = 'pledge'
}

export enum PaymentMethodType {
  CREDIT_CARD = 'credit_card',
  DEBIT_CARD = 'debit_card',
  BANK_ACCOUNT = 'bank_account',
  PAYPAL = 'paypal',
  APPLE_PAY = 'apple_pay',
  GOOGLE_PAY = 'google_pay',
  ACH = 'ach',
  WIRE_TRANSFER = 'wire_transfer',
  CHECK = 'check',
  CASH = 'cash'
}

export enum PaymentMethodStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  EXPIRED = 'expired',
  FAILED = 'failed',
  PENDING = 'pending'
}

export enum PaymentTransactionStatus {
  PENDING = 'pending',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
  REFUNDED = 'refunded',
  DISPUTED = 'disputed'
}

export interface DonationCategory {
  id: number
  name: string
  description?: string
  is_tax_deductible: boolean
  is_active: boolean
  sort_order: number
  created_at: string
  updated_at: string
}

export interface DonationCampaign {
  id: number
  name: string
  description?: string
  goal_amount?: number
  current_amount: number
  start_date?: string
  end_date?: string
  is_active: boolean
  featured: boolean
  banner_image_url?: string
  campaign_url?: string
  created_at: string
  updated_at: string
}

export interface Donation {
  id: number
  amount: number
  currency: string
  donation_type: DonationType
  status: DonationStatus
  donor_id: number
  donor_name?: string
  donor_email?: string
  is_anonymous: boolean
  payment_method_id?: number
  payment_transaction_id?: number
  payment_gateway?: string
  payment_gateway_id?: string
  category_id?: number
  campaign_id?: number
  is_tax_deductible: boolean
  tax_receipt_generated: boolean
  tax_receipt_id?: number
  notes?: string
  dedication?: string
  recurring_donation_id?: number
  gateway_data?: Record<string, any>
  created_at: string
  updated_at: string

  // Virtual fields
  donor?: {
    id: number
    first_name: string
    last_name: string
    email: string
  }
  category?: DonationCategory
  campaign?: DonationCampaign
  payment_method?: PaymentMethod
  payment_transaction?: PaymentTransaction
  tax_receipt?: TaxReceipt
  recurring_donation?: RecurringDonation
}

export interface RecurringDonation {
  id: number
  donor_id: number
  amount: number
  currency: string
  frequency: string
  interval_count: number
  payment_method_id: number
  payment_gateway: string
  subscription_id?: string
  status: DonationStatus
  start_date: string
  end_date?: string
  next_donation_date?: string
  last_donation_date?: string
  is_active: boolean
  retry_count: number
  max_retries: number
  category_id?: number
  campaign_id?: number
  gateway_data?: Record<string, any>
  cancellation_reason?: string
  created_at: string
  updated_at: string

  // Virtual fields
  donor?: {
    id: number
    first_name: string
    last_name: string
    email: string
  }
  payment_method?: PaymentMethod
  category?: DonationCategory
  campaign?: DonationCampaign
  donations?: Donation[]
}

export interface PaymentMethod {
  id: number
  user_id: number
  method_type: PaymentMethodType
  gateway: string
  gateway_id: string
  status: PaymentMethodStatus
  card_type?: string
  card_last4?: string
  card_exp_month?: number
  card_exp_year?: number
  cardholder_name?: string
  bank_name?: string
  bank_account_last4?: string
  bank_account_type?: string
  paypal_email?: string
  is_default: boolean
  nickname?: string
  billing_address?: Record<string, any>
  gateway_metadata?: Record<string, any>
  expires_at?: string
  last_used?: string
  failed_attempts: number
  created_at: string
  updated_at: string
}

export interface PaymentTransaction {
  id: number
  amount: number
  currency: string
  gateway: string
  gateway_transaction_id: string
  status: PaymentTransactionStatus
  user_id: number
  payment_method_id?: number
  donation_id?: number
  gateway_response?: Record<string, any>
  gateway_fee: number
  net_amount: number
  ip_address?: string
  user_agent?: string
  risk_score: number
  error_code?: string
  error_message?: string
  retry_count: number
  settled_at?: string
  settlement_id?: string
  description?: string
  gateway_metadata?: Record<string, any>
  created_at: string
  updated_at: string

  // Virtual fields
  user?: {
    id: number
    first_name: string
    last_name: string
    email: string
  }
  payment_method?: PaymentMethod
  donation?: Donation
  refunds?: PaymentRefund[]
}

export interface PaymentRefund {
  id: number
  transaction_id: number
  amount: number
  currency: string
  gateway: string
  gateway_refund_id: string
  status: string
  reason: string
  reason_notes?: string
  processed_by?: number
  gateway_response?: Record<string, any>
  gateway_fee: number
  net_refund_amount: number
  settled_at?: string
  gateway_metadata?: Record<string, any>
  created_at: string
  updated_at: string
}

export interface TaxReceipt {
  id: number
  receipt_number: string
  donor_id: number
  receipt_date: string
  tax_year: number
  total_amount: number
  currency: string
  receipt_type: string
  receipt_frequency: string
  generated_at: string
  sent_at?: string
  is_void: boolean
  notes?: string
  created_at: string
  updated_at: string

  // Virtual fields
  donor?: {
    id: number
    first_name: string
    last_name: string
    email: string
  }
  donations?: Donation[]
}

// API Types
export interface DonationCreate {
  amount: number
  currency?: string
  donation_type?: DonationType
  donor_id?: number
  donor_name?: string
  donor_email?: string
  is_anonymous?: boolean
  payment_method_id?: number
  category_id?: number
  campaign_id?: number
  is_tax_deductible?: boolean
  notes?: string
  dedication?: string
}

export interface DonationUpdate {
  amount?: number
  status?: DonationStatus
  donor_name?: string
  donor_email?: string
  is_anonymous?: boolean
  category_id?: number
  campaign_id?: number
  is_tax_deductible?: boolean
  notes?: string
  dedication?: string
}

export interface DonationListFilter {
  search?: string
  status?: DonationStatus
  donation_type?: DonationType
  donor_id?: number
  category_id?: number
  campaign_id?: number
  is_anonymous?: boolean
  is_tax_deductible?: boolean
  date_start?: string
  date_end?: string
  amount_min?: number
  amount_max?: number
  page?: number
  size?: number
  sort?: string
  order?: 'asc' | 'desc'
}

export interface DonationAnalytics {
  total_donations: number
  donation_count: number
  average_donation: number
  monthly_growth: number
  yearly_growth: number
  top_donors: Array<{
    donor_id: number
    donor_name: string
    total_amount: number
    donation_count: number
  }>
  donation_trends: Array<{
    period: string
    amount: number
    count: number
  }>
  category_breakdown: Array<{
    category: string
    amount: number
    percentage: number
  }>
  campaign_performance: Array<{
    campaign: string
    goal_amount?: number
    current_amount: number
    progress_percentage: number
    donation_count: number
  }>
}

export interface CategoryAnalytics {
  category_id: number
  category_name: string
  total_amount: number
  donation_count: number
  average_donation: number
  percentage_of_total: number
  monthly_trend: Array<{
    month: string
    amount: number
    count: number
  }>
}

export interface CampaignAnalytics {
  campaign_id: number
  campaign_name: string
  goal_amount?: number
  current_amount: number
  progress_percentage: number
  donation_count: number
  average_donation: number
  start_date?: string
  end_date?: string
  days_remaining?: number
  top_donors: Array<{
    donor_id: number
    donor_name: string
    amount: number
  }>
  daily_progress: Array<{
    date: string
    amount: number
    count: number
  }>
}

export interface DonorAnalytics {
  donor_id: number
  donor_name: string
  total_donations: number
  donation_count: number
  average_donation: number
  first_donation_date: string
  last_donation_date: string
  preferred_donation_type: string
  preferred_category?: string
  has_recurring_donations: boolean
  recurring_donations_count: number
  recurring_donations_total: number
  engagement_score: number
  donor_tier: string
  giving_streak: number
  monthly_average: number
  yearly_total: number
  donation_frequency: string
  ltv_estimate: number
}