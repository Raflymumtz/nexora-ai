'use client'

import { useEffect, useRef, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, FileText, Upload, BookOpen } from 'lucide-react'
import { api } from '@/lib/api'
import { useOrganization } from '@/lib/use-organization'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Skeleton } from '@/components/ui/skeleton'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'

interface KnowledgeBase {
  id: string
  name: string
  description: string | null
  is_active: boolean
}

interface KnowledgeDocument {
  id: string
  file_name: string
  file_type: string
  status: string
  total_chunks: number
}

const STATUS_VARIANT: Record<string, 'default' | 'secondary' | 'success' | 'warning' | 'destructive'> = {
  UPLOADED: 'secondary',
  PROCESSING: 'warning',
  INDEXED: 'success',
  FAILED: 'destructive',
}

export default function KnowledgePage() {
  const { organization } = useOrganization()
  const queryClient = useQueryClient()
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [createOpen, setCreateOpen] = useState(false)
  const [newKb, setNewKb] = useState({ name: '', description: '' })
  const fileInputRef = useRef<HTMLInputElement>(null)

  const { data: bases, isLoading } = useQuery({
    enabled: !!organization,
    queryKey: ['knowledge-bases', organization?.id],
    queryFn: () => api.get<KnowledgeBase[]>(`/api/v1/knowledge/bases?organization_id=${organization!.id}`),
  })

  useEffect(() => {
    if (!selectedId && bases && bases.length > 0) setSelectedId(bases[0].id)
  }, [bases, selectedId])

  const { data: documents, isLoading: docsLoading } = useQuery({
    enabled: !!selectedId && !!organization,
    queryKey: ['documents', selectedId],
    queryFn: () => api.get<KnowledgeDocument[]>(`/api/v1/knowledge/bases/${selectedId}/documents?organization_id=${organization!.id}`),
  })

  const createKb = useMutation({
    mutationFn: () => api.post(`/api/v1/knowledge/bases?organization_id=${organization!.id}`, newKb),
    onSuccess: (kb: any) => {
      queryClient.invalidateQueries({ queryKey: ['knowledge-bases', organization?.id] })
      setCreateOpen(false)
      setNewKb({ name: '', description: '' })
      setSelectedId(kb.id)
    },
  })

  const uploadDoc = useMutation({
    mutationFn: (file: File) =>
      api.uploadFile(`/api/v1/knowledge/bases/${selectedId}/documents?organization_id=${organization!.id}`, file),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['documents', selectedId] }),
  })

  const selected = bases?.find((b) => b.id === selectedId)

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Knowledge Base</h1>
          <p className="text-muted-foreground mt-2">Documents your AI agents retrieve accurate answers from.</p>
        </div>
        <Dialog open={createOpen} onOpenChange={setCreateOpen}>
          <DialogTrigger asChild>
            <Button><Plus className="mr-1.5 h-4 w-4" /> New Knowledge Base</Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Create Knowledge Base</DialogTitle>
              <DialogDescription>Group related documents together, e.g. "Policies" or "Product Docs".</DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div className="space-y-1.5">
                <Label htmlFor="kb-name">Name</Label>
                <Input id="kb-name" value={newKb.name} onChange={(e) => setNewKb({ ...newKb, name: e.target.value })} placeholder="Customer Support Knowledge" />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="kb-description">Description</Label>
                <Input id="kb-description" value={newKb.description} onChange={(e) => setNewKb({ ...newKb, description: e.target.value })} placeholder="Policies, FAQs, and product info" />
              </div>
            </div>
            <DialogFooter>
              <Button onClick={() => createKb.mutate()} disabled={!newKb.name || createKb.isPending}>
                {createKb.isPending ? 'Creating...' : 'Create'}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      {isLoading && (
        <div className="grid gap-4 md:grid-cols-3">{[...Array(3)].map((_, i) => <Skeleton key={i} className="h-24" />)}</div>
      )}

      {!isLoading && bases?.length === 0 && (
        <Card className="p-10 text-center text-muted-foreground">
          No knowledge bases yet. Create one, then upload PDFs, DOCX, TXT, or Markdown files.
        </Card>
      )}

      {bases && bases.length > 0 && (
        <div className="grid gap-6 lg:grid-cols-3">
          <div className="space-y-2">
            {bases.map((kb) => (
              <button
                key={kb.id}
                onClick={() => setSelectedId(kb.id)}
                className={cn(
                  "w-full text-left p-4 rounded-lg border transition-colors",
                  selectedId === kb.id ? "border-primary bg-accent" : "hover:bg-muted/60"
                )}
              >
                <div className="flex items-center gap-2 font-medium">
                  <BookOpen className="h-4 w-4 text-primary" /> {kb.name}
                </div>
                {kb.description && <p className="text-xs text-muted-foreground mt-1 line-clamp-2">{kb.description}</p>}
              </button>
            ))}
          </div>

          <div className="lg:col-span-2">
            {selected && (
              <Card className="p-6">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="font-semibold text-lg">{selected.name}</h2>
                  <div>
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept=".pdf,.docx,.txt,.md"
                      className="hidden"
                      onChange={(e) => {
                        const file = e.target.files?.[0]
                        if (file) uploadDoc.mutate(file)
                        e.target.value = ''
                      }}
                    />
                    <Button size="sm" variant="outline" onClick={() => fileInputRef.current?.click()} disabled={uploadDoc.isPending}>
                      <Upload className="mr-1.5 h-3.5 w-3.5" /> {uploadDoc.isPending ? 'Uploading...' : 'Upload Document'}
                    </Button>
                  </div>
                </div>

                {docsLoading && <Skeleton className="h-10 w-full" />}

                {!docsLoading && documents?.length === 0 && (
                  <p className="text-sm text-muted-foreground text-center py-8">No documents uploaded yet.</p>
                )}

                <div className="space-y-2">
                  {documents?.map((doc) => (
                    <div key={doc.id} className="flex items-center justify-between rounded-md border px-3 py-2">
                      <div className="flex items-center gap-2 min-w-0">
                        <FileText className="h-4 w-4 flex-shrink-0 text-muted-foreground" />
                        <span className="text-sm truncate">{doc.file_name}</span>
                      </div>
                      <Badge variant={STATUS_VARIANT[doc.status] || 'secondary'} className="flex-shrink-0">{doc.status}</Badge>
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
