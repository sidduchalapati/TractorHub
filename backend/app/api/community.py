from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from app.core.security import CurrentUser, get_current_user
from app.core.supabase_client import get_supabase_admin

router = APIRouter(prefix="/community", tags=["Tractor Community"])


class PostCreateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    content: str = Field(min_length=5, max_length=5000)
    category: str = Field(
        default="general",
        pattern="^(general|maintenance|buying_advice|implements|farming|reviews)$",
    )


class CommentCreateRequest(BaseModel):
    content: str = Field(min_length=1, max_length=1500)
    parent_comment_id: Optional[str] = None


@router.get("/posts")
async def list_posts(
    category: Optional[str] = None,
    sort_by: str = Query(default="latest", pattern="^(latest|popular)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
):
    sb = get_supabase_admin()
    q = (
        sb.table("posts")
        .select("*, profiles(id, full_name, state, avatar_url), post_images(image_url)", count="exact")
        .eq("is_removed", False)
    )
    if category:
        q = q.eq("category", category)
    if sort_by == "popular":
        q = q.order("likes_count", desc=True)
    else:
        q = q.order("created_at", desc=True)

    start = (page - 1) * page_size
    end = start + page_size - 1
    res = q.range(start, end).execute()
    total = res.count or 0
    return {
        "items": res.data or [],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/posts", status_code=status.HTTP_201_CREATED)
async def create_post(
    payload: PostCreateRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    data = payload.model_dump()
    data["author_id"] = current_user.id
    res = sb.table("posts").insert(data).execute()
    return res.data[0]


@router.post("/posts/{post_id}/like")
async def toggle_like(post_id: str, current_user: CurrentUser = Depends(get_current_user)):
    sb = get_supabase_admin()
    existing = (
        sb.table("likes")
        .select("id")
        .eq("post_id", post_id)
        .eq("user_id", current_user.id)
        .maybe_single()
        .execute()
    )
    if existing.data:
        sb.table("likes").delete().eq("id", existing.data["id"]).execute()
        return {"liked": False}
    sb.table("likes").insert({"post_id": post_id, "user_id": current_user.id}).execute()
    return {"liked": True}


@router.get("/posts/{post_id}/comments")
async def list_comments(post_id: str):
    sb = get_supabase_admin()
    res = (
        sb.table("comments")
        .select("*, profiles(id, full_name, avatar_url)")
        .eq("post_id", post_id)
        .eq("is_removed", False)
        .order("created_at", desc=False)
        .execute()
    )
    return {"items": res.data or []}


@router.post("/posts/{post_id}/comments", status_code=status.HTTP_201_CREATED)
async def create_comment(
    post_id: str,
    payload: CommentCreateRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    sb = get_supabase_admin()
    res = (
        sb.table("comments")
        .insert(
            {
                "post_id": post_id,
                "author_id": current_user.id,
                "parent_comment_id": payload.parent_comment_id,
                "content": payload.content,
            }
        )
        .execute()
    )
    return res.data[0]
