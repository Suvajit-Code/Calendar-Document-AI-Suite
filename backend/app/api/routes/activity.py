"""Activity logging routes."""
from fastapi import APIRouter, Depends, HTTPException, Header
from typing import List, Optional
from datetime import datetime, timedelta

from app.schemas.schemas import ActivityLogResponse
from app.core.database import get_supabase_client
from app.core.security import security_manager

router = APIRouter(prefix="/api/activity-logs", tags=["activity"])


def verify_token(token: str) -> str:
    """Verify JWT token and return user ID."""
    try:
        payload = security_manager.verify_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.get("", response_model=List[ActivityLogResponse])
async def get_activity_logs(
    days: int = 30,
    action: str = None,
    entity_type: str = None,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get activity logs for user."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat()

        query = db.table("activity_logs").select("*").eq("user_id", user_id).gte("timestamp", start_date)

        if action:
            query = query.eq("action", action)
        if entity_type:
            query = query.eq("entity_type", entity_type)

        response = query.order("timestamp", desc=True).execute()
        return response.data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summary")
async def get_activity_summary(
    days: int = 7,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get activity summary."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat()

        response = db.table("activity_logs").select("action, COUNT(*) as count").eq("user_id", user_id).gte("timestamp", start_date).group_by("action").execute()

        summary = {log.get("action"): log.get("count") for log in response.data}
        return {
            "period_days": days,
            "summary": summary,
            "total_activities": sum(summary.values())
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{entity_id}")
async def get_entity_activity(
    entity_id: str,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get activity log for specific entity."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        response = db.table("activity_logs").select("*").eq("user_id", user_id).eq("entity_id", entity_id).order("timestamp", desc=True).execute()
        return response.data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
