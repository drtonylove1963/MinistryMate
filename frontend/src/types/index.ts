// Export all types
export * from './auth'
export * from './church'
export * from './member'
export * from './donation'

// Common utility types
export interface ApiResponse<T = any> {
  data: T
  message?: string
  success: boolean
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
  pages: number
}

export interface FilterParams {
  search?: string
  page?: number
  size?: number
  sort?: string
  order?: 'asc' | 'desc'
}

export interface DateRange {
  start?: Date
  end?: Date
}

export interface SelectOption {
  value: string | number
  label: string
}

export interface ChartData {
  name: string
  value: number
  [key: string]: any
}