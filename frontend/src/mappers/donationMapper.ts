import {
  Donation,
  DonationCreate,
  DonationUpdate,
  DonationListFilter,
  DonationAnalytics,
  RecurringDonation,
  // PaymentMethod,
  // PaymentTransaction,
  // TaxReceipt,
  PaymentMethodType,
  DonationStatus,
  DonationType,
  PaymentTransactionStatus,
  PaymentMethodStatus,
  CategoryAnalytics,
  CampaignAnalytics,
  DonorAnalytics
} from '@/types/donation'
import { tenantManager } from '@/lib/tenant'
import { MapperUtils } from './index'

/**
 * Mapper utilities for converting between different Donation representations
 * Handles API responses, form data, and display formats
 */

export class DonationMapper {
  /**
   * Convert API response to Donation domain object
   */
  static toDomain(apiResponse: Record<string, any>): Donation {
    return {
      id: apiResponse.id,
      amount: parseFloat(apiResponse.amount),
      currency: apiResponse.currency || 'USD',
      donation_type: apiResponse.donation_type || DonationType.ONE_TIME,
      status: apiResponse.status || DonationStatus.COMPLETED,
      donor_id: apiResponse.donor_id,
      donor_name: apiResponse.donor_name,
      donor_email: apiResponse.donor_email,
      is_anonymous: apiResponse.is_anonymous || false,
      payment_method_id: apiResponse.payment_method_id,
      payment_transaction_id: apiResponse.payment_transaction_id,
      payment_gateway: apiResponse.payment_gateway,
      payment_gateway_id: apiResponse.payment_gateway_id,
      category_id: apiResponse.category_id,
      campaign_id: apiResponse.campaign_id,
      is_tax_deductible: apiResponse.is_tax_deductible ?? true,
      tax_receipt_generated: apiResponse.tax_receipt_generated || false,
      tax_receipt_id: apiResponse.tax_receipt_id,
      notes: apiResponse.notes,
      dedication: apiResponse.dedication,
      recurring_donation_id: apiResponse.recurring_donation_id,
      gateway_data: apiResponse.gateway_data || {},
      created_at: apiResponse.created_at,
      updated_at: apiResponse.updated_at,
      donor: apiResponse.donor,
      category: apiResponse.category,
      campaign: apiResponse.campaign,
      payment_method: apiResponse.payment_method,
      payment_transaction: apiResponse.payment_transaction,
      tax_receipt: apiResponse.tax_receipt,
      recurring_donation: apiResponse.recurring_donation,
    }
  }

  /**
   * Convert form data to DonationCreate object for API
   */
  static toCreate(formData: Partial<DonationFormData>): DonationCreate {
    return {
      amount: formData.amount || 0,
      currency: formData.currency || 'USD',
      donation_type: formData.donation_type || DonationType.ONE_TIME,
      donor_id: formData.donor_id,
      donor_name: formData.donor_name,
      donor_email: formData.donor_email,
      is_anonymous: formData.is_anonymous || false,
      payment_method_id: formData.payment_method_id,
      category_id: formData.category_id,
      campaign_id: formData.campaign_id,
      is_tax_deductible: formData.is_tax_deductible ?? true,
      notes: formData.notes,
      dedication: formData.dedication,
    }
  }

  /**
   * Convert form data to DonationUpdate object for API
   */
  static toUpdate(formData: Partial<DonationUpdate>, _donationId: number): DonationUpdate {
    return {
      amount: formData.amount,
      status: formData.status,
      donor_name: formData.donor_name,
      donor_email: formData.donor_email,
      is_anonymous: formData.is_anonymous,
      category_id: formData.category_id,
      campaign_id: formData.campaign_id,
      is_tax_deductible: formData.is_tax_deductible,
      notes: formData.notes,
      dedication: formData.dedication,
    }
  }

  /**
   * Convert API response to RecurringDonation domain object
   */
  static toRecurringDomain(apiResponse: Record<string, any>): RecurringDonation {
    return {
      id: apiResponse.id,
      donor_id: apiResponse.donor_id,
      amount: parseFloat(apiResponse.amount),
      currency: apiResponse.currency || 'USD',
      frequency: apiResponse.frequency,
      interval_count: apiResponse.interval_count || 1,
      payment_method_id: apiResponse.payment_method_id,
      payment_gateway: apiResponse.payment_gateway,
      subscription_id: apiResponse.subscription_id,
      status: apiResponse.status || DonationStatus.COMPLETED,
      start_date: apiResponse.start_date,
      end_date: apiResponse.end_date,
      next_donation_date: apiResponse.next_donation_date,
      last_donation_date: apiResponse.last_donation_date,
      is_active: apiResponse.is_active ?? true,
      retry_count: apiResponse.retry_count || 0,
      max_retries: apiResponse.max_retries || 3,
      category_id: apiResponse.category_id,
      campaign_id: apiResponse.campaign_id,
      gateway_data: apiResponse.gateway_data || {},
      cancellation_reason: apiResponse.cancellation_reason,
      created_at: apiResponse.created_at,
      updated_at: apiResponse.updated_at,
      donor: apiResponse.donor,
      payment_method: apiResponse.payment_method,
      category: apiResponse.category,
      campaign: apiResponse.campaign,
      donations: apiResponse.donations?.map((d: Record<string, any>) => this.toDomain(d)) || [],
    }
  }

  /**
   * Convert filter form data to DonationListFilter object
   */
  static toFilter(filterData: Partial<DonationFilterFormData>): DonationListFilter {
    return {
      search: filterData.search,
      status: filterData.status,
      donation_type: filterData.donation_type,
      donor_id: filterData.donor_id,
      category_id: filterData.category_id,
      campaign_id: filterData.campaign_id,
      is_anonymous: filterData.is_anonymous,
      is_tax_deductible: filterData.is_tax_deductible,
      date_start: filterData.date_start,
      date_end: filterData.date_end,
      amount_min: filterData.amount_min,
      amount_max: filterData.amount_max,
      page: filterData.page || 1,
      size: filterData.size || 20,
      sort: filterData.sort || 'created_at',
      order: filterData.order || 'desc',
    }
  }

  /**
   * Convert Donation domain object to form data
   */
  static toFormData(donation: Donation): DonationFormData {
    return {
      amount: donation.amount,
      currency: donation.currency,
      donation_type: donation.donation_type,
      donor_id: donation.donor_id,
      donor_name: donation.donor_name,
      donor_email: donation.donor_email,
      is_anonymous: donation.is_anonymous,
      payment_method_id: donation.payment_method_id,
      category_id: donation.category_id,
      campaign_id: donation.campaign_id,
      is_tax_deductible: donation.is_tax_deductible,
      notes: donation.notes,
      dedication: donation.dedication,
    }
  }

  /**
   * Format currency amount
   */
  static formatCurrency(amount: number, currency: string = 'USD'): string {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
    }).format(amount)
  }

  /**
   * Format donation type for display
   */
  static formatDonationType(type: DonationType): string {
    const typeMap = {
      [DonationType.ONE_TIME]: 'One Time',
      [DonationType.RECURRING]: 'Recurring',
      [DonationType.PLEDGE]: 'Pledge',
    }
    return typeMap[type] || type
  }

  /**
   * Format payment method type for display
   */
  static formatPaymentMethodType(type: PaymentMethodType): string {
    const typeMap = {
      [PaymentMethodType.CREDIT_CARD]: 'Credit Card',
      [PaymentMethodType.DEBIT_CARD]: 'Debit Card',
      [PaymentMethodType.BANK_ACCOUNT]: 'Bank Account',
      [PaymentMethodType.PAYPAL]: 'PayPal',
      [PaymentMethodType.APPLE_PAY]: 'Apple Pay',
      [PaymentMethodType.GOOGLE_PAY]: 'Google Pay',
      [PaymentMethodType.ACH]: 'ACH Transfer',
      [PaymentMethodType.WIRE_TRANSFER]: 'Wire Transfer',
      [PaymentMethodType.CHECK]: 'Check',
      [PaymentMethodType.CASH]: 'Cash',
    }
    return typeMap[type] || type
  }

  /**
   * Format status for display
   */
  static formatStatus(status: DonationStatus | PaymentTransactionStatus | PaymentMethodStatus): string {
    return status.charAt(0).toUpperCase() + status.slice(1).replace('_', ' ')
  }

  /**
   * Format relative time (e.g., "2 days ago")
   */
  static formatRelativeTime(dateString: string): string {
    const date = new Date(dateString)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffMinutes = Math.floor(diffMs / (1000 * 60))
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))

    if (diffMinutes < 1) return 'Just now'
    if (diffMinutes < 60) return `${diffMinutes} minute${diffMinutes > 1 ? 's' : ''} ago`
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`
    if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`

    return tenantManager.formatDate(dateString)
  }

  /**
   * Calculate donation statistics
   */
  static calculateStats(donations: Donation[]): {
    total: number
    count: number
    average: number
    min: number
    max: number
  } {
    if (donations.length === 0) {
      return { total: 0, count: 0, average: 0, min: 0, max: 0 }
    }

    const amounts = donations.map(d => d.amount)
    const total = amounts.reduce((sum, amount) => sum + amount, 0)
    const count = amounts.length
    const average = total / count
    const min = Math.min(...amounts)
    const max = Math.max(...amounts)

    return { total, count, average, min, max }
  }

  /**
   * Validate donation data
   */
  static validateDonation(donation: Partial<Donation>): { isValid: boolean; errors: string[] } {
    const errors: string[] = []

    if (!donation.amount || donation.amount <= 0) {
      errors.push('Amount must be greater than 0')
    }

    if (donation.amount && donation.amount > 1000000) {
      errors.push('Amount cannot exceed $1,000,000')
    }

    if (!donation.donor_id && !donation.donor_name && !donation.is_anonymous) {
      errors.push('Donor information is required for non-anonymous donations')
    }

    if (donation.donor_email && !this.validateEmail(donation.donor_email)) {
      errors.push('Invalid donor email format')
    }

    return {
      isValid: errors.length === 0,
      errors
    }
  }

  /**
   * Validate recurring donation data
   */
  static validateRecurringDonation(donation: Partial<RecurringDonation>): { isValid: boolean; errors: string[] } {
    const errors: string[] = []

    if (!donation.amount || donation.amount <= 0) {
      errors.push('Amount must be greater than 0')
    }

    if (!donation.frequency) {
      errors.push('Frequency is required')
    }

    if (!donation.payment_method_id) {
      errors.push('Payment method is required')
    }

    if (!donation.start_date) {
      errors.push('Start date is required')
    }

    return {
      isValid: errors.length === 0,
      errors
    }
  }

  /**
   * Validate email format
   */
  private static validateEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(email)
  }

  /**
   * Get status badge configuration
   */
  static getStatusBadge(status: DonationStatus): { label: string; variant: 'default' | 'secondary' | 'destructive' | 'outline' } {
    const statusConfig = {
      [DonationStatus.COMPLETED]: { label: 'Completed', variant: 'default' as const },
      [DonationStatus.PENDING]: { label: 'Pending', variant: 'outline' as const },
      [DonationStatus.FAILED]: { label: 'Failed', variant: 'destructive' as const },
      [DonationStatus.REFUNDED]: { label: 'Refunded', variant: 'secondary' as const },
      [DonationStatus.CANCELLED]: { label: 'Cancelled', variant: 'secondary' as const },
    }

    return statusConfig[status]
  }

  /**
   * Generate receipt number
   */
  static generateReceiptNumber(donation: Donation): string {
    const date = new Date(donation.created_at)
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const random = Math.floor(Math.random() * 10000).toString().padStart(4, '0')

    return `RCP-${year}${month}${day}-${random}`
  }

  /**
   * Calculate next donation date for recurring donations
   */
  static calculateNextDonationDate(recurring: RecurringDonation): string | null {
    if (!recurring.is_active) return null

    const lastDate = recurring.last_donation_date
      ? new Date(recurring.last_donation_date)
      : new Date(recurring.start_date)

    const nextDate = new Date(lastDate)

    switch (recurring.frequency) {
      case 'weekly':
        nextDate.setDate(nextDate.getDate() + 7)
        break
      case 'bi_weekly':
        nextDate.setDate(nextDate.getDate() + 14)
        break
      case 'monthly':
        nextDate.setMonth(nextDate.getMonth() + 1)
        break
      case 'quarterly':
        nextDate.setMonth(nextDate.getMonth() + 3)
        break
      case 'yearly':
        nextDate.setFullYear(nextDate.getFullYear() + 1)
        break
      default:
        return null
    }

    return nextDate.toISOString().split('T')[0]
  }
}

/**
 * Form data interfaces for donation forms
 */
export interface DonationFormData {
  amount?: number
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

export interface DonationFilterFormData {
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

/**
 * Analytics mapper utilities
 */
export class DonationAnalyticsMapper {
  /**
   * Format date for display
   */
  static formatDate(dateString: string): string {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
  }

  /**
   * Calculate donation statistics
   */
  static calculateStats(donations: Donation[]): {
    total: number
    count: number
    average: number
    min: number
    max: number
  } {
    if (donations.length === 0) {
      return { total: 0, count: 0, average: 0, min: 0, max: 0 }
    }

    const amounts = donations.map(d => d.amount)
    const total = amounts.reduce((sum, amount) => sum + amount, 0)
    const count = amounts.length
    const average = total / count
    const min = Math.min(...amounts)
    const max = Math.max(...amounts)

    return { total, count, average, min, max }
  }

  /**
   * Validate donation data
   */
  static validateDonation(donation: Partial<Donation>): { isValid: boolean; errors: string[] } {
    const errors: string[] = []

    if (!donation.amount || donation.amount <= 0) {
      errors.push('Amount must be greater than 0')
    }

    if (donation.amount && donation.amount > 1000000) {
      errors.push('Amount cannot exceed $1,000,000')
    }

    if (!donation.donor_id && !donation.donor_name && !donation.is_anonymous) {
      errors.push('Donor information is required for non-anonymous donations')
    }

    if (donation.donor_email && !this.validateEmail(donation.donor_email)) {
      errors.push('Invalid donor email format')
    }

    return {
      isValid: errors.length === 0,
      errors
    }
  }

  /**
   * Validate email format
   */
  private static validateEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(email)
  }

  /**
   * Format payment method type for display
   */
  static formatPaymentMethodType(type: PaymentMethodType): string {
    const typeMap = {
      [PaymentMethodType.CREDIT_CARD]: 'Credit Card',
      [PaymentMethodType.DEBIT_CARD]: 'Debit Card',
      [PaymentMethodType.BANK_ACCOUNT]: 'Bank Account',
      [PaymentMethodType.PAYPAL]: 'PayPal',
      [PaymentMethodType.APPLE_PAY]: 'Apple Pay',
      [PaymentMethodType.GOOGLE_PAY]: 'Google Pay',
      [PaymentMethodType.ACH]: 'ACH Transfer',
      [PaymentMethodType.WIRE_TRANSFER]: 'Wire Transfer',
      [PaymentMethodType.CHECK]: 'Check',
      [PaymentMethodType.CASH]: 'Cash',
    }
    return typeMap[type] || type
  }

  /**
   * Generate receipt number
   */
  static generateReceiptNumber(donation: Donation): string {
    const date = new Date(donation.created_at)
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const random = Math.floor(Math.random() * 10000).toString().padStart(4, '0')

    return `RCP-${year}${month}${day}-${random}`
  }

  /**
   * Convert API response to DonationAnalytics
   */
  static toDomain(apiResponse: Record<string, any>): DonationAnalytics {
    return {
      total_donations: parseFloat(apiResponse.total_donations) || 0,
      donation_count: apiResponse.donation_count || 0,
      average_donation: parseFloat(apiResponse.average_donation) || 0,
      monthly_growth: parseFloat(apiResponse.monthly_growth) || 0,
      yearly_growth: parseFloat(apiResponse.yearly_growth) || 0,
      top_donors: apiResponse.top_donors || [],
      donation_trends: apiResponse.donation_trends || [],
      category_breakdown: apiResponse.category_breakdown || [],
      campaign_performance: apiResponse.campaign_performance || [],
    }
  }

  /**
   * Convert API response to CategoryAnalytics
   */
  static toCategoryAnalytics(apiResponse: Record<string, any>): CategoryAnalytics {
    return {
      category_id: apiResponse.category_id,
      category_name: apiResponse.category_name,
      total_amount: parseFloat(apiResponse.total_amount) || 0,
      donation_count: apiResponse.donation_count || 0,
      average_donation: parseFloat(apiResponse.average_donation) || 0,
      percentage_of_total: parseFloat(apiResponse.percentage_of_total) || 0,
      monthly_trend: apiResponse.monthly_trend || [],
    }
  }

  /**
   * Convert API response to CampaignAnalytics
   */
  static toCampaignAnalytics(apiResponse: Record<string, any>): CampaignAnalytics {
    return {
      campaign_id: apiResponse.campaign_id,
      campaign_name: apiResponse.campaign_name,
      goal_amount: apiResponse.goal_amount ? parseFloat(apiResponse.goal_amount) : undefined,
      current_amount: parseFloat(apiResponse.current_amount) || 0,
      progress_percentage: parseFloat(apiResponse.progress_percentage) || 0,
      donation_count: apiResponse.donation_count || 0,
      average_donation: parseFloat(apiResponse.average_donation) || 0,
      start_date: apiResponse.start_date,
      end_date: apiResponse.end_date,
      days_remaining: apiResponse.days_remaining,
      top_donors: apiResponse.top_donors || [],
      daily_progress: apiResponse.daily_progress || [],
    }
  }

  /**
   * Convert API response to DonorAnalytics
   */
  static toDonorAnalytics(apiResponse: Record<string, any>): DonorAnalytics {
    return {
      donor_id: apiResponse.donor_id,
      donor_name: apiResponse.donor_name,
      total_donations: parseFloat(apiResponse.total_donations) || 0,
      donation_count: apiResponse.donation_count || 0,
      average_donation: parseFloat(apiResponse.average_donation) || 0,
      first_donation_date: apiResponse.first_donation_date,
      last_donation_date: apiResponse.last_donation_date,
      preferred_donation_type: apiResponse.preferred_donation_type || 'one_time',
      preferred_category: apiResponse.preferred_category,
      has_recurring_donations: apiResponse.has_recurring_donations || false,
      recurring_donations_count: apiResponse.recurring_donations_count || 0,
      recurring_donations_total: parseFloat(apiResponse.recurring_donations_total) || 0,
      engagement_score: parseFloat(apiResponse.engagement_score) || 0,
      donor_tier: apiResponse.donor_tier || 'bronze',
      giving_streak: apiResponse.giving_streak || 0,
      monthly_average: parseFloat(apiResponse.monthly_average) || 0,
      yearly_total: parseFloat(apiResponse.yearly_total) || 0,
      donation_frequency: apiResponse.donation_frequency || 'occasional',
      ltv_estimate: parseFloat(apiResponse.ltv_estimate) || 0,
    }
  }

  /**
   * Calculate growth percentage
   */
  static calculateGrowth(current: number, previous: number): number {
    if (previous === 0) return current > 0 ? 100 : 0
    return ((current - previous) / previous) * 100
  }

  /**
   * Calculate progress percentage
   */
  static calculateProgress(current: number, goal: number): number {
    if (goal === 0) return 0
    return Math.min((current / goal) * 100, 100)
  }

  /**
   * Determine donor tier based on total donations
   */
  static getDonorTier(totalDonations: number): string {
    if (totalDonations >= 10000) return 'platinum'
    if (totalDonations >= 5000) return 'gold'
    if (totalDonations >= 1000) return 'silver'
    return 'bronze'
  }

  /**
   * Format currency using tenant settings
   */
  static formatCurrencyWithSettings(amount: number): string {
    return tenantManager.formatCurrency(amount)
  }

  /**
   * Generate donation receipt data
   */
  static generateReceiptData(donation: Donation): {
    receiptNumber: string
    receiptDate: string
    churchName: string
    churchAddress: string
    donorInfo: {
      name: string
      address?: string
      email?: string
    }
    donationInfo: {
      amount: string
      date: string
      method: string
      category?: string
      campaign?: string
      isTaxDeductible: boolean
    }
  } {
    const tenant = tenantManager.getCurrentTenant()
    const receiptNumber = DonationAnalyticsMapper.generateReceiptNumber(donation)

    return {
      receiptNumber,
      receiptDate: new Date().toISOString().split('T')[0],
      churchName: tenant?.church.name || 'Church',
      churchAddress: `${tenant?.church.address || ''}, ${tenant?.church.city || ''}, ${tenant?.church.state || ''}`,
      donorInfo: {
        name: donation.is_anonymous ? 'Anonymous Donor' : (donation.donor_name || 'Donor'),
        email: donation.donor_email,
      },
      donationInfo: {
        amount: this.formatCurrencyWithSettings(donation.amount),
        date: DonationAnalyticsMapper.formatDate(donation.created_at),
        method: donation.payment_method?.method_type || 'Unknown',
        category: donation.category?.name,
        campaign: donation.campaign?.name,
        isTaxDeductible: donation.is_tax_deductible,
      }
    }
  }

  /**
   * Bulk donation validation
   */
  static validateBulkDonations(donations: Partial<DonationFormData>[]): Array<{
    index: number
    isValid: boolean
    errors: string[]
  }> {
    return donations.map((donation, index) => {
      const validation = this.validateDonation(donation)
      return {
        index: index + 1,
        isValid: validation.isValid,
        errors: validation.errors
      }
    })
  }

  /**
   * Get donation period summary
   */
  static getPeriodSummary(donations: Donation[], period: 'week' | 'month' | 'year' | 'all'): {
    total: number
    count: number
    average: number
    previousPeriod?: {
      total: number
      count: number
      growth: number
    }
  } {
    const now = new Date()
    let startDate: Date
    let previousStartDate: Date
    let previousEndDate: Date

    if (period === 'all') {
      const periodDonations = this.calculateStats(donations)
      return {
        total: periodDonations.total,
        count: periodDonations.count,
        average: periodDonations.average,
      }
    }

    switch (period) {
      case 'week':
        startDate = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 7)
        previousStartDate = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 14)
        previousEndDate = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 7)
        break
      case 'month':
        startDate = new Date(now.getFullYear(), now.getMonth() - 1, now.getDate())
        previousStartDate = new Date(now.getFullYear(), now.getMonth() - 2, now.getDate())
        previousEndDate = new Date(now.getFullYear(), now.getMonth() - 1, now.getDate())
        break
      case 'year':
        startDate = new Date(now.getFullYear() - 1, now.getMonth(), now.getDate())
        previousStartDate = new Date(now.getFullYear() - 2, now.getMonth(), now.getDate())
        previousEndDate = new Date(now.getFullYear() - 1, now.getMonth(), now.getDate())
        break
    }

    const currentPeriod = donations.filter(d => new Date(d.created_at) >= startDate)
    const currentStats = this.calculateStats(currentPeriod)

    const previousPeriod = donations.filter(d => {
      const date = new Date(d.created_at)
      return date >= previousStartDate && date < previousEndDate
    })
    const previousStats = this.calculateStats(previousPeriod)

    return {
      total: currentStats.total,
      count: currentStats.count,
      average: currentStats.average,
      previousPeriod: {
        total: previousStats.total,
        count: previousStats.count,
        growth: this.calculateGrowth(currentStats.total, previousStats.total),
      }
    }
  }

  /**
   * Get donation trends data
   */
  static getDonationTrends(donations: Donation[], period: 'week' | 'month' | 'year'): Array<{
    period: string
    amount: number
    count: number
  }> {
    const grouped: Record<string, Donation[]> = {}

    donations.forEach(donation => {
      const date = new Date(donation.created_at)
      let key: string

      switch (period) {
        case 'week':
          // Group by week
          const weekStart = new Date(date)
          weekStart.setDate(date.getDate() - date.getDay())
          key = weekStart.toISOString().split('T')[0]
          break
        case 'month':
          // Group by month
          key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
          break
        case 'year':
          // Group by year
          key = String(date.getFullYear())
          break
        default:
          key = date.toISOString().split('T')[0]
      }

      if (!grouped[key]) {
        grouped[key] = []
      }
      grouped[key].push(donation)
    })

    return Object.entries(grouped)
      .map(([period, donations]) => ({
        period,
        amount: donations.reduce((sum, d) => sum + d.amount, 0),
        count: donations.length,
      }))
      .sort((a, b) => a.period.localeCompare(b.period))
  }

  /**
   * Get donor statistics
   */
  static getDonorStatistics(donations: Donation[]): {
    totalDonors: number
    newDonors: number
    returningDonors: number
    averageDonation: number
    topDonor: { name: string; amount: number } | null
    donorRetention: number
  } {
    const donorMap = new Map<string, { total: number; firstDonation: string; lastDonation: string }>()

    donations.forEach(donation => {
      const donorKey = donation.donor_id?.toString() || donation.donor_email || donation.donor_name
      if (!donorKey) return

      const existing = donorMap.get(donorKey)
      if (existing) {
        existing.total += donation.amount
        existing.lastDonation = donation.created_at
      } else {
        donorMap.set(donorKey, {
          total: donation.amount,
          firstDonation: donation.created_at,
          lastDonation: donation.created_at,
        })
      }
    })

    const donors = Array.from(donorMap.entries())
    const totalDonors = donors.length

    const thirtyDaysAgo = new Date()
    thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30)

    const newDonors = donors.filter(([, donor]) =>
      new Date(donor.firstDonation) >= thirtyDaysAgo
    ).length

    const returningDonors = totalDonors - newDonors

    const totalAmount = donations.reduce((sum, d) => sum + d.amount, 0)
    const averageDonation = totalDonors > 0 ? totalAmount / donations.length : 0

    let topDonor = null
    if (donors.length > 0) {
      const [topDonorKey, topDonorData] = donors.reduce((max, current) =>
        current[1].total > max[1].total ? current : max
      )
      topDonor = {
        name: topDonorKey,
        amount: topDonorData.total,
      }
    }

    const sixtyDaysAgo = new Date()
    sixtyDaysAgo.setDate(sixtyDaysAgo.getDate() - 60)

    const donors60DaysAgo = donors.filter(([, donor]) =>
      new Date(donor.firstDonation) <= sixtyDaysAgo
    ).length

    const donorsStillActive = donors.filter(([, donor]) =>
      new Date(donor.lastDonation) >= thirtyDaysAgo
    ).length

    const donorRetention = donors60DaysAgo > 0 ? (donorsStillActive / donors60DaysAgo) * 100 : 0

    return {
      totalDonors,
      newDonors,
      returningDonors,
      averageDonation,
      topDonor,
      donorRetention: Math.round(donorRetention),
    }
  }

  /**
   * Format donation data for CSV export
   */
  static toCSV(donations: Donation[]): string {
    const headers = [
      'ID', 'Amount', 'Currency', 'Type', 'Status', 'Donor Name', 'Donor Email',
      'Is Anonymous', 'Payment Method', 'Category', 'Campaign', 'Tax Deductible',
      'Created Date', 'Notes', 'Dedication'
    ]

    const rows = donations.map(donation => [
      donation.id,
      donation.amount,
      donation.currency,
      donation.donation_type,
      donation.status,
      donation.donor_name || '',
      donation.donor_email || '',
      donation.is_anonymous,
      donation.payment_method?.method_type || '',
      donation.category?.name || '',
      donation.campaign?.name || '',
      donation.is_tax_deductible,
      donation.created_at,
      donation.notes || '',
      donation.dedication || '',
    ])

    return MapperUtils.generateCSV(headers, rows)
  }

  /**
   * Get payment method distribution
   */
  static getPaymentMethodDistribution(donations: Donation[]): Array<{
    method: string
    count: number
    amount: number
    percentage: number
  }> {
    const methodMap = new Map<string, { count: number; amount: number }>()

    donations.forEach(donation => {
      const method = donation.payment_method?.method_type || 'Unknown'
      const existing = methodMap.get(method) || { count: 0, amount: 0 }
      existing.count++
      existing.amount += donation.amount
      methodMap.set(method, existing)
    })

    const totalAmount = donations.reduce((sum, d) => sum + d.amount, 0)

    return Array.from(methodMap.entries())
      .map(([method, data]) => ({
        method: this.formatPaymentMethodType(method as PaymentMethodType),
        count: data.count,
        amount: data.amount,
        percentage: totalAmount > 0 ? (data.amount / totalAmount) * 100 : 0,
      }))
      .sort((a, b) => b.amount - a.amount)
  }
}