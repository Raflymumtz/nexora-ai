'use client'

import { useEffect, useMemo, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { formatDistanceToNow } from 'date-fns'
import { Send, Bot, User as UserIcon, Headset, Search } from 'lucide-react'
import { api } from '@/lib/api'
import { useOrganization } from '@/lib/use-organization'
import { useOrgSocket, type RealtimeEvent } from '@/lib/websocket'
import { cn } from '@/lib/utils'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { Skeleton } from '@/components/ui/skeleton'

interface Conversation {
  id: string
  customer_id: string
  customer_name: string | null
  customer_email: string | null
  channel_type: string | null
  state: string
  priority: string
  last_message_at: string | null
  created_at: string
}

interface Message {
  id: string
  sender_type: 'CUSTOMER' | 'AI' | 'HUMAN' | 'SYSTEM'
  content: string
  is_internal: boolean
  created_at: string
}

const STATE_VARIANT: Record<string, 'default' | 'secondary' | 'success' | 'warning'> = {
  NEW: 'secondary',
  AI_HANDLING: 'default',
  WAITING_AGENT: 'warning',
  HUMAN_HANDLING: 'default',
  RESOLVED: 'success',
  CLOSED: 'secondary',
}

function senderIcon(sender: Message['sender_type']) {
  if (sender === 'AI') return <Bot className="h-4 w-4" />
  if (sender === 'HUMAN') return <Headset className="h-4 w-4" />
  return <UserIcon className="h-4 w-4" />
}

export default function InboxPage() {
  const { organization } = useOrganization()
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [draft, setDraft] = useState('')
  const [search, setSearch] = useState('')
  const queryClient = useQueryClient()

  const { data: conversations, isLoading } = useQuery({
    enabled: !!organization,
    queryKey: ['conversations', organization?.id],
    queryFn: () => api.get<Conversation[]>(`/api/v1/conversations?organization_id=${organization!.id}`),
  })

  useEffect(() => {
    if (!selectedId && conversations && conversations.length > 0) {
      setSelectedId(conversations[0].id)
    }
  }, [conversations, selectedId])

  const { data: messages } = useQuery({
    enabled: !!selectedId && !!organization,
    queryKey: ['messages', selectedId],
    queryFn: () => api.get<Message[]>(`/api/v1/conversations/${selectedId}/messages?organization_id=${organization!.id}`),
  })

  useOrgSocket(organization?.id, (event: RealtimeEvent) => {
    queryClient.invalidateQueries({ queryKey: ['conversations', organization?.id] })
    if (event.conversation_id === selectedId) {
      queryClient.invalidateQueries({ queryKey: ['messages', selectedId] })
    }
  })

  const sendMessage = useMutation({
    mutationFn: (content: string) =>
      api.post(`/api/v1/conversations/${selectedId}/messages?organization_id=${organization!.id}`, { content }),
    onSuccess: () => {
      setDraft('')
      queryClient.invalidateQueries({ queryKey: ['messages', selectedId] })
      queryClient.invalidateQueries({ queryKey: ['conversations', organization?.id] })
    },
  })

  const filtered = useMemo(() => {
    if (!conversations) return []
    if (!search.trim()) return conversations
    const q = search.toLowerCase()
    return conversations.filter((c) =>
      (c.customer_name || '').toLowerCase().includes(q) ||
      (c.customer_email || '').toLowerCase().includes(q)
    )
  }, [conversations, search])

  const selected = conversations?.find((c) => c.id === selectedId)

  const handleSend = () => {
    if (!draft.trim() || !selectedId) return
    sendMessage.mutate(draft.trim())
  }

  return (
    <div className="flex h-screen">
      <div className="w-80 flex-shrink-0 border-r flex flex-col">
        <div className="p-4 border-b">
          <h1 className="text-lg font-bold mb-3">Inbox</h1>
          <div className="relative">
            <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search conversations..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-8"
            />
          </div>
        </div>

        <div className="flex-1 overflow-auto">
          {isLoading && (
            <div className="p-4 space-y-3">
              {[...Array(4)].map((_, i) => <Skeleton key={i} className="h-16" />)}
            </div>
          )}

          {!isLoading && filtered.length === 0 && (
            <p className="p-6 text-sm text-muted-foreground text-center">
              No conversations yet. They'll show up here once customers start chatting via the widget or another channel.
            </p>
          )}

          {filtered.map((c) => (
            <button
              key={c.id}
              onClick={() => setSelectedId(c.id)}
              className={cn(
                "w-full text-left px-4 py-3 border-b hover:bg-muted/60 transition-colors",
                selectedId === c.id && "bg-accent"
              )}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-medium truncate">{c.customer_name || c.customer_email || 'Anonymous visitor'}</span>
                <Badge variant={STATE_VARIANT[c.state] || 'secondary'} className="text-[10px]">{c.state.replace('_', ' ')}</Badge>
              </div>
              <div className="flex items-center justify-between gap-2 mt-1">
                <span className="text-xs text-muted-foreground">{c.channel_type || 'WEBSITE'}</span>
                {c.last_message_at && (
                  <span className="text-xs text-muted-foreground">
                    {formatDistanceToNow(new Date(c.last_message_at), { addSuffix: true })}
                  </span>
                )}
              </div>
            </button>
          ))}
        </div>
      </div>

      <div className="flex-1 flex flex-col">
        {!selected ? (
          <div className="flex-1 flex items-center justify-center text-muted-foreground">
            Select a conversation to view messages
          </div>
        ) : (
          <>
            <div className="border-b px-6 py-4 flex items-center justify-between">
              <div>
                <h2 className="font-semibold">{selected.customer_name || selected.customer_email || 'Anonymous visitor'}</h2>
                <p className="text-xs text-muted-foreground">{selected.customer_email}</p>
              </div>
              <Badge variant={STATE_VARIANT[selected.state] || 'secondary'}>{selected.state.replace('_', ' ')}</Badge>
            </div>

            <div className="flex-1 overflow-auto p-6 space-y-4">
              {messages?.filter((m) => !m.is_internal).map((m) => {
                const isCustomer = m.sender_type === 'CUSTOMER'
                return (
                  <div key={m.id} className={cn("flex gap-3", isCustomer ? "" : "flex-row-reverse")}>
                    <Avatar className="h-8 w-8 mt-0.5">
                      <AvatarFallback className={cn(
                        m.sender_type === 'AI' && "bg-accent text-accent-foreground",
                        m.sender_type === 'HUMAN' && "bg-primary text-primary-foreground",
                        isCustomer && "bg-muted text-muted-foreground"
                      )}>
                        {senderIcon(m.sender_type)}
                      </AvatarFallback>
                    </Avatar>
                    <div className={cn("max-w-[70%] rounded-2xl px-4 py-2 text-sm", isCustomer ? "bg-muted" : "bg-primary text-primary-foreground")}>
                      <p className="whitespace-pre-wrap">{m.content}</p>
                      <p className={cn("mt-1 text-[10px]", isCustomer ? "text-muted-foreground" : "text-primary-foreground/70")}>
                        {formatDistanceToNow(new Date(m.created_at), { addSuffix: true })}
                      </p>
                    </div>
                  </div>
                )
              })}
              {(!messages || messages.length === 0) && (
                <p className="text-sm text-muted-foreground text-center mt-10">No messages yet.</p>
              )}
            </div>

            <div className="border-t p-4 flex items-end gap-2">
              <Textarea
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault()
                    handleSend()
                  }
                }}
                placeholder="Type a reply..."
                className="min-h-[44px] max-h-32 resize-none"
              />
              <Button onClick={handleSend} disabled={!draft.trim() || sendMessage.isPending} size="icon" className="h-11 w-11 flex-shrink-0">
                <Send className="h-4 w-4" />
              </Button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
