"""Activity logging utilities."""
from datetime import datetime
from typing import Optional, Dict, Any
import uuid

from app.core.database import get_supabase_client


class ActivityLogger:
    """Helper class for logging user activities."""

    @staticmethod
    async def log_activity(
        user_id: str,
        action: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        details: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        status: str = "success",
        db = None
    ) -> str:
        """Log user activity."""
        if db is None:
            db = get_supabase_client()

        log_id = str(uuid.uuid4())
        activity_data = {
            "id": log_id,
            "user_id": user_id,
            "action": action,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "details": details,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "status": status,
            "timestamp": datetime.utcnow().isoformat()
        }

        db.table("activity_logs").insert(activity_data).execute()
        return log_id

    @staticmethod
    async def get_activity_stats(
        user_id: str,
        days: int = 30,
        db = None
    ) -> Dict[str, Any]:
        """Get activity statistics for user."""
        if db is None:
            db = get_supabase_client()

        from datetime import timedelta
        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat()

        response = db.table("activity_logs").select("action, COUNT(*) as count").eq("user_id", user_id).gte("timestamp", start_date).group_by("action").execute()

        stats = {}
        total = 0
        for log in response.data:
            stats[log["action"]] = log.get("count", 0)
            total += log.get("count", 0)

        return {
            "total_activities": total,
            "period_days": days,
            "breakdown": stats
        }
