'use client'

import { useEffect, useRef } from 'react'
import { api } from '@/lib/api'

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'

export interface RealtimeEvent {
  event: 'message.created' | 'conversation.updated'
  conversation_id: string
  data: any
}

/**
 * Subscribes to /ws/org/{organizationId} for the lifetime of the component.
 * Reconnects with backoff on drop; the callback ref is kept fresh without
 * forcing a reconnect on every render.
 */
export function useOrgSocket(organizationId: string | undefined, onEvent: (event: RealtimeEvent) => void) {
  const onEventRef = useRef(onEvent)
  onEventRef.current = onEvent

  useEffect(() => {
    if (!organizationId) return

    const token = api.getToken()
    if (!token) return

    let socket: WebSocket | null = null
    let reconnectTimer: ReturnType<typeof setTimeout> | null = null
    let closedByEffect = false

    const connect = () => {
      socket = new WebSocket(`${WS_URL}/api/v1/ws/org/${organizationId}?token=${encodeURIComponent(token)}`)

      socket.onmessage = (message) => {
        try {
          const parsed = JSON.parse(message.data) as RealtimeEvent
          onEventRef.current(parsed)
        } catch {
          // ignore malformed frames
        }
      }

      socket.onclose = () => {
        if (!closedByEffect) {
          reconnectTimer = setTimeout(connect, 3000)
        }
      }
    }

    connect()

    return () => {
      closedByEffect = true
      if (reconnectTimer) clearTimeout(reconnectTimer)
      socket?.close()
    }
  }, [organizationId])
}
