import React from 'react'
import { cn } from '@/lib/utils'
import { ChevronDown, ChevronUp, ChevronsUpDown } from 'lucide-react'

export interface TableColumn<T> {
  key: string
  label: string
  sortable?: boolean
  render?: (value: any, item: T) => React.ReactNode
  className?: string
}

interface TableProps<T> {
  data: T[]
  columns: TableColumn<T>[]
  onSort?: (key: keyof T, direction: 'asc' | 'desc') => void
  sortKey?: keyof T
  sortDirection?: 'asc' | 'desc'
  loading?: boolean
  className?: string
  emptyMessage?: string
  onRowClick?: (item: T) => void
  rowClassName?: (item: T) => string
}

function Table<T>({
  data,
  columns,
  onSort,
  sortKey,
  sortDirection,
  loading = false,
  className,
  emptyMessage = 'No data available',
  onRowClick,
  rowClassName,
}: TableProps<T>) {
  const handleSort = (key: keyof T) => {
    if (!onSort || !columns.find(col => col.key === key)?.sortable) return

    if (sortKey === key) {
      onSort(key, sortDirection === 'asc' ? 'desc' : 'asc')
    } else {
      onSort(key, 'asc')
    }
  }

  const getSortIcon = (key: keyof T) => {
    if (!onSort || !columns.find(col => col.key === key)?.sortable) return null

    if (sortKey !== key) {
      return <ChevronsUpDown className="h-4 w-4 opacity-50" />
    }

    return sortDirection === 'asc' ? (
      <ChevronUp className="h-4 w-4" />
    ) : (
      <ChevronDown className="h-4 w-4" />
    )
  }

  if (loading) {
    return (
      <div className={cn('w-full', className)}>
        <div className="animate-pulse space-y-4">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-12 bg-gray-200 rounded-lg" />
          ))}
        </div>
      </div>
    )
  }

  if (!data || data.length === 0) {
    return (
      <div className={cn('text-center py-8 text-gray-500', className)}>
        {emptyMessage}
      </div>
    )
  }

  return (
    <div className="w-full overflow-auto">
      <table className={cn('w-full border-collapse', className)}>
        <thead>
          <tr className="border-b bg-gray-50">
            {columns.map((column) => (
              <th
                key={String(column.key)}
                className={cn(
                  'text-left p-3 font-medium text-gray-700',
                  column.sortable && 'cursor-pointer hover:bg-gray-100',
                  column.className
                )}
                onClick={() => handleSort(column.key as keyof T)}
              >
                <div className="flex items-center gap-2">
                  {column.label}
                  {getSortIcon(column.key as keyof T)}
                </div>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((item, index) => (
            <tr
              key={index}
              className={cn(
                'border-b hover:bg-gray-50 transition-colors',
                onRowClick && 'cursor-pointer',
                rowClassName?.(item)
              )}
              onClick={() => onRowClick?.(item)}
            >
              {columns.map((column) => (
                <td
                  key={String(column.key)}
                  className={cn('p-3', column.className)}
                >
                  {column.render
                    ? column.render(item[column.key as keyof T], item)
                    : String(item[column.key as keyof T] || '-')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export { Table as default, Table, type TableProps }