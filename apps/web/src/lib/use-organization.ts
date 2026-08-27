'use client'

import { useQuery } from '@tanstack/react-query'
import { api } from '@/lib/api'

export interface Organization {
  id: string
  name: string
  slug: string
  logo_url: string | null
  website: string | null
  description: string | null
  is_active: boolean
  created_at: string
}

/** The current user's first (and, for now, only) organization. */
export function useOrganization() {
  const { data: organizations, isLoading } = useQuery({
    queryKey: ['organizations'],
    queryFn: () => api.get<Organization[]>('/api/v1/organizations'),
  })

  return {
    organization: organizations?.[0] ?? null,
    isLoading,
  }
}
