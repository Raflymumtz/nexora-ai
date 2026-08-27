"""
WebSocket Connection Manager

Rooms are string keys. Two kinds are used across the app:
- "org:{organization_id}"        -> agent dashboard (Inbox) listeners
- "conversation:{conversation_id}" -> a single widget/customer session
"""
from typing import Dict, Set, Any
from fastapi import WebSocket
import asyncio
import json


class ConnectionManager:
    def __init__(self) -> None:
        self._rooms: Dict[str, Set[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, room: str, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._rooms.setdefault(room, set()).add(websocket)

    async def disconnect(self, room: str, websocket: WebSocket) -> None:
        async with self._lock:
            connections = self._rooms.get(room)
            if connections and websocket in connections:
                connections.discard(websocket)
                if not connections:
                    self._rooms.pop(room, None)

    async def send_to_room(self, room: str, payload: Dict[str, Any]) -> None:
        connections = self._rooms.get(room)
        if not connections:
            return
        message = json.dumps(payload, default=str)
        dead: Set[WebSocket] = set()
        for connection in list(connections):
            try:
                await connection.send_text(message)
            except Exception:
                dead.add(connection)
        if dead:
            async with self._lock:
                for ws in dead:
                    connections.discard(ws)

    async def broadcast_message_event(
        self,
        event: str,
        organization_id: str,
        conversation_id: str,
        data: Dict[str, Any],
    ) -> None:
        payload = {"event": event, "conversation_id": conversation_id, "data": data}
        await self.send_to_room(f"org:{organization_id}", payload)
        await self.send_to_room(f"conversation:{conversation_id}", payload)


manager = ConnectionManager()
