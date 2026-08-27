'use client'

import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'
import { AreaChart, Area, ResponsiveContainer, XAxis, Tooltip } from 'recharts'
import { api } from '@/lib/api'
import { useOrganization } from '@/lib/use-organization'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { MessageSquare, Users, BarChart2, CheckCircle, Brain, BookOpen, ArrowRight } from 'lucide-react'

interface Overview {
  total_conversations: number
  ai_resolved: number
  ai_resolution_rate: number
  total_customers: number
  csat: number
}

interface TimeseriesPoint {
  date: string
  conversations: number
  ai_resolved: number
  escalated: number
}

export default function DashboardPage() {
  const { organization, isLoading: orgLoading } = useOrganization()

  const { data: analytics, isLoading } = useQuery({
    enabled: !!organization,
    queryKey: ['analytics-overview', organization?.id],
    queryFn: () => api.get<Overview>(`/api/v1/analytics/overview?organization_id=${organization!.id}`),
  })

  const { data: timeseries } = useQuery({
    enabled: !!organization,
    queryKey: ['analytics-timeseries-mini', organization?.id],
    queryFn: () => api.get<{ series: TimeseriesPoint[] }>(`/api/v1/analytics/timeseries?organization_id=${organization!.id}&days=14`),
  })

  if (orgLoading) {
    return (
      <div className="p-8 space-y-8">
        <Skeleton className="h-9 w-64" />
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => <Skeleton key={i} className="h-28" />)}
        </div>
      </div>
    )
  }

  if (!organization) {
    return (
      <div className="p-8">
        <p className="text-muted-foreground">No organization found for this account.</p>
      </div>
    )
  }

  const stats = [
    { label: 'Total Conversations', value: analytics?.total_conversations ?? 0, icon: MessageSquare },
    { label: 'AI Resolved', value: analytics?.ai_resolved ?? 0, sub: `${analytics?.ai_resolution_rate ?? 0}% resolution rate`, icon: CheckCircle },
    { label: 'Customers', value: analytics?.total_customers ?? 0, icon: Users },
    { label: 'CSAT Score', value: `${analytics?.csat ?? 0}%`, icon: BarChart2 },
  ]

  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground mt-2">Welcome back to {organization.name}</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <Card key={stat.label}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">{stat.label}</CardTitle>
              <stat.icon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              {isLoading ? (
                <Skeleton className="h-8 w-16" />
              ) : (
                <>
                  <div className="text-2xl font-bold">{stat.value}</div>
                  {stat.sub && <p className="text-xs text-muted-foreground">{stat.sub}</p>}
                </>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-base">Conversation volume (last 14 days)</CardTitle>
          </CardHeader>
          <CardContent className="h-64">
            {timeseries?.series?.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={timeseries.series}>
                  <defs>
                    <linearGradient id="dashConv" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="hsl(var(--primary))" stopOpacity={0.35} />
                      <stop offset="100%" stopColor="hsl(var(--primary))" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="date" tick={{ fontSize: 11 }} tickLine={false} axisLine={false} />
                  <Tooltip
                    contentStyle={{ background: 'hsl(var(--popover))', border: '1px solid hsl(var(--border))', borderRadius: 8, fontSize: 12 }}
                  />
                  <Area type="monotone" dataKey="conversations" stroke="hsl(var(--primary))" fill="url(#dashConv)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
                Not enough data yet
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Quick Actions</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <Link href="/dashboard/ai-agents">
              <Button variant="outline" className="w-full justify-between">
                <span className="flex items-center gap-2"><Brain className="h-4 w-4" /> Create AI Agent</span>
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link href="/dashboard/knowledge">
              <Button variant="outline" className="w-full justify-between">
                <span className="flex items-center gap-2"><BookOpen className="h-4 w-4" /> Upload Knowledge</span>
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link href="/dashboard/inbox">
              <Button variant="outline" className="w-full justify-between">
                <span className="flex items-center gap-2"><MessageSquare className="h-4 w-4" /> Open Inbox</span>
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
