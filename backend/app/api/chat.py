from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/chat", tags=["Real-Time Chat"])


class StartConversationRequest(BaseModel):
    recipient_id: str
    context_type: str = Field(
        default="general",
        pattern="^(general|tractor_listing|equipment_listing|dealer|mechanic)$",
    )
    context_id: Optional[str] = None


class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=2000)


@router.get("/conversations")
async def list_my_conversations(current_user: CurrentUser = Depends(get_current_user)):
    sb = get_supabase_admin()
    memberships = (
        sb.table("conversation_members")
        .select("conversation_id, last_read_at, is_blocked, conversations(*)")
        .eq("user_id", current_user.id)
        .execute()
    )
    return {"items": memberships.data or []}


@router.post("/conversations", status_code=status.HTTP_201_CREATED)
async def start_or_get_conversation(
    payload: StartConversationRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    if payload.recipient_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot start a conversation with yourself.")

    sb = get_supabase_admin()
    conv = (
        sb.table("conversations")
        .insert(
            {
                "context_type": payload.context_type,
                "context_id": payload.context_id,
            }
        )
        .execute()
    )
    conv_id = conv.data[0]["id"]
    sb.table("conversation_members").insert(
        [
            {"conversation_id": conv_id, "user_id": current_user.id},
            {"conversation_id": conv_id, "user_id": payload.recipient_id},
        ]
    ).execute()
    return conv.data[0]


@router.get("/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=30, ge=1, le=100),
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    member = (
        sb.table("conversation_members")
        .select("id")
        .eq("conversation_id", conversation_id)
        .eq("user_id", current_user.id)
        .maybe_single()
        .execute()
    )
    if not member.data:
        raise HTTPException(status_code=403, detail="Not a member of this conversation.")

    start = (page - 1) * page_size
    end = start + page_size - 1
    res = (
        sb.table("messages")
        .select("*, message_attachments(*)", count="exact")
        .eq("conversation_id", conversation_id)
        .order("created_at", desc=True)
        .range(start, end)
        .execute()
    )
    return {
        "items": list(reversed(res.data or [])),
        "total": res.count or 0,
        "page": page,
        "page_size": page_size,
    }


@router.post("/conversations/{conversation_id}/messages", status_code=status.HTTP_201_CREATED)
async def send_message(
    conversation_id: str,
    payload: SendMessageRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    member = (
        sb.table("conversation_members")
        .select("is_blocked")
        .eq("conversation_id", conversation_id)
        .eq("user_id", current_user.id)
        .maybe_single()
        .execute()
    )
    if not member.data:
        raise HTTPException(status_code=403, detail="Not a member of this conversation.")
    if member.data.get("is_blocked"):
        raise HTTPException(status_code=403, detail="You are blocked in this conversation.")

    res = (
        sb.table("messages")
        .insert(
            {
                "conversation_id": conversation_id,
                "sender_id": current_user.id,
                "content": payload.content,
            }
        )
        .execute()
    )
    return res.data[0]
