'use client'

import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, Mail, Phone, Building2 } from 'lucide-react'
import { api } from '@/lib/api'
import { useOrganization } from '@/lib/use-organization'
import { Input } from '@/components/ui/input'
import { Card } from '@/components/ui/card'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { Skeleton } from '@/components/ui/skeleton'
import { Badge } from '@/components/ui/badge'

interface Customer {
  id: string
  name: string | null
  email: string | null
  phone: string | null
  company: string | null
  language: string
  created_at: string
  last_interaction_at: string | null
}

function initialsFor(customer: Customer) {
  const source = customer.name || customer.email || '?'
  return source
    .split(' ')
    .map((p) => p[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()
}

export default function CustomersPage() {
  const { organization } = useOrganization()
  const [search, setSearch] = useState('')

  const { data: customers, isLoading } = useQuery({
    enabled: !!organization,
    queryKey: ['customers', organization?.id],
    queryFn: () => api.get<Customer[]>(`/api/v1/customers?organization_id=${organization!.id}&limit=200`),
  })

  const filtered = useMemo(() => {
    if (!customers) return []
    if (!search.trim()) return customers
    const q = search.toLowerCase()
    return customers.filter((c) =>
      (c.name || '').toLowerCase().includes(q) ||
      (c.email || '').toLowerCase().includes(q) ||
      (c.company || '').toLowerCase().includes(q)
    )
  }, [customers, search])

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Customers</h1>
          <p className="text-muted-foreground mt-2">Everyone who has talked to your business, across every channel.</p>
        </div>
      </div>

      <div className="relative max-w-sm">
        <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
        <Input placeholder="Search customers..." value={search} onChange={(e) => setSearch(e.target.value)} className="pl-8" />
      </div>

      {isLoading && (
        <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {[...Array(6)].map((_, i) => <Skeleton key={i} className="h-28" />)}
        </div>
      )}

      {!isLoading && filtered.length === 0 && (
        <Card className="p-10 text-center text-muted-foreground">
          No customers yet. They appear automatically the first time someone messages your AI agent.
        </Card>
      )}

      <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
        {filtered.map((customer) => (
          <Card key={customer.id} className="p-4">
            <div className="flex items-start gap-3">
              <Avatar className="h-10 w-10">
                <AvatarFallback className="bg-accent text-accent-foreground">{initialsFor(customer)}</AvatarFallback>
              </Avatar>
              <div className="min-w-0 flex-1">
                <p className="font-medium truncate">{customer.name || 'Unnamed customer'}</p>
                <Badge variant="outline" className="mt-1 text-[10px]">{customer.language.toUpperCase()}</Badge>
              </div>
            </div>
            <div className="mt-3 space-y-1.5 text-sm text-muted-foreground">
              {customer.email && (
                <div className="flex items-center gap-1.5 truncate"><Mail className="h-3.5 w-3.5 flex-shrink-0" /> {customer.email}</div>
              )}
              {customer.phone && (
                <div className="flex items-center gap-1.5"><Phone className="h-3.5 w-3.5 flex-shrink-0" /> {customer.phone}</div>
              )}
              {customer.company && (
                <div className="flex items-center gap-1.5 truncate"><Building2 className="h-3.5 w-3.5 flex-shrink-0" /> {customer.company}</div>
              )}
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
