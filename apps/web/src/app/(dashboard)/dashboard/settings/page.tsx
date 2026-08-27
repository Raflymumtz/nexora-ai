'use client'

import { Suspense, useEffect, useState } from 'react'
import { useSearchParams } from 'next/navigation'
import { useQuery } from '@tanstack/react-query'
import { Check, Copy } from 'lucide-react'
import { api } from '@/lib/api'
import { useOrganization } from '@/lib/use-organization'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

interface AIAgent {
  id: string
  name: string
  is_active: boolean
}

export default function SettingsPage() {
  return (
    <Suspense fallback={null}>
      <SettingsPageInner />
    </Suspense>
  )
}

function SettingsPageInner() {
  const { organization } = useOrganization()
  const searchParams = useSearchParams()
  const [agentId, setAgentId] = useState<string>(searchParams.get('agent') || '')
  const [copied, setCopied] = useState(false)

  const { data: agents } = useQuery({
    enabled: !!organization,
    queryKey: ['ai-agents', organization?.id],
    queryFn: () => api.get<AIAgent[]>(`/api/v1/ai-agents?organization_id=${organization!.id}`),
  })

  useEffect(() => {
    if (!agentId && agents && agents.length > 0) setAgentId(agents[0].id)
  }, [agents, agentId])

  const origin = typeof window !== 'undefined' ? window.location.origin : ''
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
  const embedCode = agentId
    ? `<script src="${origin}/widget.js" data-agent-id="${agentId}" data-api-url="${apiUrl}"></script>`
    : ''

  const handleCopy = async () => {
    if (!embedCode) return
    await navigator.clipboard.writeText(embedCode)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="p-8 space-y-6 max-w-3xl">
      <div>
        <h1 className="text-3xl font-bold">Settings</h1>
        <p className="text-muted-foreground mt-2">Organization details and channel setup.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Organization</CardTitle>
          <CardDescription>Your workspace identity.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-1.5">
            <Label>Name</Label>
            <Input value={organization?.name || ''} readOnly />
          </div>
          <div className="space-y-1.5">
            <Label>Slug</Label>
            <Input value={organization?.slug || ''} readOnly />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Website Widget</CardTitle>
          <CardDescription>Embed an AI agent as a chat bubble on any website.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {!agents || agents.length === 0 ? (
            <p className="text-sm text-muted-foreground">Create an AI agent first, then come back here to get its embed code.</p>
          ) : (
            <>
              <div className="space-y-1.5">
                <Label>AI Agent</Label>
                <Select value={agentId} onValueChange={setAgentId}>
                  <SelectTrigger><SelectValue placeholder="Select an agent" /></SelectTrigger>
                  <SelectContent>
                    {agents.map((agent) => (
                      <SelectItem key={agent.id} value={agent.id}>{agent.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label>Embed code</Label>
                <div className="flex items-center gap-2">
                  <code className="flex-1 rounded-md bg-muted px-3 py-2 text-xs overflow-x-auto whitespace-nowrap">
                    {embedCode}
                  </code>
                  <Button size="icon" variant="outline" onClick={handleCopy} className="flex-shrink-0">
                    {copied ? <Check className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
                  </Button>
                </div>
                <p className="text-xs text-muted-foreground">
                  Paste this before the closing &lt;/body&gt; tag of any website to add a live chat bubble powered by this agent.
                </p>
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
