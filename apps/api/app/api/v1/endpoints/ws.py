"""
WebSocket Endpoints

Two connection types:
- /ws/org/{organization_id}?token=...   Agent dashboard, requires a valid JWT
  for a user who is an active member of the organization.
- /ws/conversation/{conversation_id}    Public, used by the embeddable widget
  to receive AI/agent replies for its own conversation only.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
import uuid

from app.core.websocket import manager
from app.core.security import decode_access_token
from app.db.session import SessionLocal
from app.models.user import User
from app.models.organization import OrganizationMember

router = APIRouter()


def _authorize_org_socket(token: str, organization_id: str) -> bool:
    payload = decode_access_token(token)
    if not payload:
        return False
    user_id = payload.get("sub")
    if not user_id:
        return False

    db: Session = SessionLocal()
    try:
        user = db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user or not user.is_active:
            return False
        member = db.query(OrganizationMember).filter(
            OrganizationMember.organization_id == uuid.UUID(organization_id),
            OrganizationMember.user_id == user.id,
            OrganizationMember.is_active == True,
        ).first()
        return member is not None
    except ValueError:
        return False
    finally:
        db.close()


@router.websocket("/org/{organization_id}")
async def org_socket(websocket: WebSocket, organization_id: str):
    token = websocket.query_params.get("token")
    if not token or not _authorize_org_socket(token, organization_id):
        await websocket.close(code=4401)
        return

    room = f"org:{organization_id}"
    await manager.connect(room, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(room, websocket)


@router.websocket("/conversation/{conversation_id}")
async def conversation_socket(websocket: WebSocket, conversation_id: str):
    room = f"conversation:{conversation_id}"
    await manager.connect(room, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(room, websocket)
