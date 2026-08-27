'use client'

import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Bot, Code2 } from 'lucide-react'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useOrganization } from '@/lib/use-organization'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'

interface AIAgent {
  id: string
  name: string
  description: string | null
  model_provider: string
  model: string
  mode: string
  is_active: boolean
}

const MODE_LABEL: Record<string, string> = {
  AUTOPILOT: 'Autopilot',
  COPILOT: 'Copilot',
  HUMAN_ONLY: 'Human only',
}

export default function AIAgentsPage() {
  const { organization } = useOrganization()
  const queryClient = useQueryClient()
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({
    name: '',
    description: '',
    system_prompt: 'You are a helpful customer support agent. Be concise and friendly.',
    model_provider: 'openai',
    model: 'gpt-4-turbo-preview',
  })

  const { data: agents, isLoading } = useQuery({
    enabled: !!organization,
    queryKey: ['ai-agents', organization?.id],
    queryFn: () => api.get<AIAgent[]>(`/api/v1/ai-agents?organization_id=${organization!.id}`),
  })

  const createAgent = useMutation({
    mutationFn: () =>
      api.post(`/api/v1/ai-agents?organization_id=${organization!.id}`, form),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ai-agents', organization?.id] })
      setOpen(false)
      setForm({ ...form, name: '', description: '' })
    },
  })

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Agents</h1>
          <p className="text-muted-foreground mt-2">Configure how your AI responds across every channel.</p>
        </div>
        <Dialog open={open} onOpenChange={setOpen}>
          <DialogTrigger asChild>
            <Button><Plus className="mr-1.5 h-4 w-4" /> New Agent</Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Create AI Agent</DialogTitle>
              <DialogDescription>Define its persona, model, and behavior.</DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div className="space-y-1.5">
                <Label htmlFor="name">Name</Label>
                <Input id="name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Support Agent" />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="description">Description</Label>
                <Input id="description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="Handles general inquiries" />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="system_prompt">System Prompt</Label>
                <Textarea id="system_prompt" rows={4} value={form.system_prompt} onChange={(e) => setForm({ ...form, system_prompt: e.target.value })} />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1.5">
                  <Label>Provider</Label>
                  <Select value={form.model_provider} onValueChange={(v) => setForm({ ...form, model_provider: v })}>
                    <SelectTrigger><SelectValue /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="openai">OpenAI</SelectItem>
                      <SelectItem value="anthropic">Anthropic</SelectItem>
                      <SelectItem value="gemini">Google Gemini</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="model">Model</Label>
                  <Input id="model" value={form.model} onChange={(e) => setForm({ ...form, model: e.target.value })} />
                </div>
              </div>
            </div>
            <DialogFooter>
              <Button onClick={() => createAgent.mutate()} disabled={!form.name || createAgent.isPending}>
                {createAgent.isPending ? 'Creating...' : 'Create Agent'}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      {isLoading && (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[...Array(3)].map((_, i) => <Skeleton key={i} className="h-40" />)}
        </div>
      )}

      {!isLoading && agents?.length === 0 && (
        <Card className="p-10 text-center text-muted-foreground">
          No AI agents yet. Create one to start handling conversations automatically.
        </Card>
      )}

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {agents?.map((agent) => (
          <Card key={agent.id}>
            <CardHeader className="flex flex-row items-start justify-between space-y-0">
              <div className="flex items-center gap-2">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-brand text-white">
                  <Bot className="h-4 w-4" />
                </div>
                <CardTitle className="text-base">{agent.name}</CardTitle>
              </div>
              <Badge variant={agent.is_active ? 'success' : 'secondary'}>{agent.is_active ? 'Active' : 'Inactive'}</Badge>
            </CardHeader>
            <CardContent className="space-y-3">
              <p className="text-sm text-muted-foreground line-clamp-2">{agent.description || 'No description'}</p>
              <div className="flex items-center gap-2 text-xs">
                <Badge variant="outline">{agent.model}</Badge>
                <Badge variant="outline">{MODE_LABEL[agent.mode] || agent.mode}</Badge>
              </div>
              <Link href={`/dashboard/settings?agent=${agent.id}`} className="flex items-center gap-1.5 text-sm text-primary hover:underline pt-1">
                <Code2 className="h-3.5 w-3.5" /> Get embed code
              </Link>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}
