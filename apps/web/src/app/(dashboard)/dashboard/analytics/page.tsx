'use client'

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
} from 'recharts'
import { api } from '@/lib/api'
import { useOrganization } from '@/lib/use-organization'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

interface Overview {
  total_conversations: number
  ai_resolved: number
  human_escalated: number
  ai_resolution_rate: number
  total_customers: number
  open_tickets: number
  resolved_tickets: number
  csat: number
}

interface TimeseriesPoint {
  date: string
  conversations: number
  ai_resolved: number
  escalated: number
}

interface ChannelBreakdown {
  channel: string
  conversations: number
}

const CHART_COLORS = ['hsl(var(--primary))', 'hsl(var(--destructive))']
const CHANNEL_COLORS = ['hsl(var(--primary))', 'hsl(271 81% 65%)', 'hsl(199 89% 58%)', 'hsl(38 92% 55%)']

const tooltipStyle = {
  background: 'hsl(var(--popover))',
  border: '1px solid hsl(var(--border))',
  borderRadius: 8,
  fontSize: 12,
}

export default function AnalyticsPage() {
  const { organization } = useOrganization()
  const [days, setDays] = useState('30')

  const { data: overview, isLoading } = useQuery({
    enabled: !!organization,
    queryKey: ['analytics-overview-full', organization?.id, days],
    queryFn: () => api.get<Overview>(`/api/v1/analytics/overview?organization_id=${organization!.id}&days=${days}`),
  })

  const { data: timeseries, isLoading: seriesLoading } = useQuery({
    enabled: !!organization,
    queryKey: ['analytics-timeseries', organization?.id, days],
    queryFn: () => api.get<{ series: TimeseriesPoint[] }>(`/api/v1/analytics/timeseries?organization_id=${organization!.id}&days=${days}`),
  })

  const { data: channels } = useQuery({
    enabled: !!organization,
    queryKey: ['analytics-channels', organization?.id, days],
    queryFn: () => api.get<{ channels: ChannelBreakdown[] }>(`/api/v1/analytics/channels?organization_id=${organization!.id}&days=${days}`),
  })

  const stats = [
    { label: 'Conversations', value: overview?.total_conversations ?? 0 },
    { label: 'AI Resolution Rate', value: `${overview?.ai_resolution_rate ?? 0}%` },
    { label: 'Human Escalations', value: overview?.human_escalated ?? 0 },
    { label: 'CSAT', value: `${overview?.csat ?? 0}%` },
  ]

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Analytics</h1>
          <p className="text-muted-foreground mt-2">How well your AI is resolving customer conversations.</p>
        </div>
        <Select value={days} onValueChange={setDays}>
          <SelectTrigger className="w-40"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="7">Last 7 days</SelectItem>
            <SelectItem value="30">Last 30 days</SelectItem>
            <SelectItem value="90">Last 90 days</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div className="grid gap-4 md:grid-cols-4">
        {stats.map((s) => (
          <Card key={s.label}>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">{s.label}</CardTitle>
            </CardHeader>
            <CardContent>
              {isLoading ? <Skeleton className="h-8 w-16" /> : <div className="text-2xl font-bold">{s.value}</div>}
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-base">AI resolved vs. escalated to human</CardTitle>
          </CardHeader>
          <CardContent className="h-80">
            {seriesLoading ? (
              <Skeleton className="h-full w-full" />
            ) : timeseries?.series?.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={timeseries.series}>
                  <defs>
                    <linearGradient id="aiResolved" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor={CHART_COLORS[0]} stopOpacity={0.4} />
                      <stop offset="100%" stopColor={CHART_COLORS[0]} stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="escalated" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor={CHART_COLORS[1]} stopOpacity={0.4} />
                      <stop offset="100%" stopColor={CHART_COLORS[1]} stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" vertical={false} />
                  <XAxis dataKey="date" tick={{ fontSize: 11 }} tickLine={false} axisLine={false} />
                  <YAxis tick={{ fontSize: 11 }} tickLine={false} axisLine={false} allowDecimals={false} />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  <Area type="monotone" dataKey="ai_resolved" name="AI resolved" stackId="1" stroke={CHART_COLORS[0]} fill="url(#aiResolved)" strokeWidth={2} />
                  <Area type="monotone" dataKey="escalated" name="Escalated" stackId="1" stroke={CHART_COLORS[1]} fill="url(#escalated)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-muted-foreground">No conversations in this period yet</div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Conversations by channel</CardTitle>
          </CardHeader>
          <CardContent className="h-80">
            {channels?.channels?.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={channels.channels}
                    dataKey="conversations"
                    nameKey="channel"
                    innerRadius={55}
                    outerRadius={90}
                    paddingAngle={3}
                  >
                    {channels.channels.map((_, index) => (
                      <Cell key={index} fill={CHANNEL_COLORS[index % CHANNEL_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={tooltipStyle} />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-muted-foreground">No channel activity yet</div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
