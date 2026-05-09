"""Calendar routes."""
from fastapi import APIRouter, Depends, HTTPException, status, Query, Header
from datetime import datetime, timedelta
from typing import List, Optional
from app.schemas.schemas import (
    CalendarCreate, CalendarUpdate, CalendarResponse,
    EventCreate, EventUpdate, EventResponse, EventDetailResponse
)
from app.core.database import get_supabase_client
from app.services.calendar_service import CalendarService
from app.core.security import security_manager
import uuid

router = APIRouter(prefix="/api/calendars", tags=["calendars"])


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


@router.post("", response_model=CalendarResponse)
async def create_calendar(
    calendar: CalendarCreate,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Create a new calendar."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        calendar_id = str(uuid.uuid4())
        calendar_data = {
            "id": calendar_id,
            "user_id": user_id,
            "name": calendar.name,
            "description": calendar.description,
            "color": calendar.color,
            "is_public": calendar.is_public,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }

        db.table("calendars").insert(calendar_data).execute()
        return calendar_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[CalendarResponse])
async def get_calendars(
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get all calendars for user."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))
        response = db.table("calendars").select("*").eq("user_id", user_id).execute()
        return response.data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{calendar_id}", response_model=CalendarResponse)
async def get_calendar(
    calendar_id: str,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get specific calendar."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))
        response = db.table("calendars").select("*").eq("id", calendar_id).eq("user_id", user_id).execute()

        if not response.data:
            raise HTTPException(status_code=404, detail="Calendar not found")

        return response.data[0]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{calendar_id}", response_model=CalendarResponse)
async def update_calendar(
    calendar_id: str,
    update: CalendarUpdate,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Update calendar."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        # Verify ownership
        response = db.table("calendars").select("id").eq("id", calendar_id).eq("user_id", user_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Calendar not found")

        update_data = update.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow().isoformat()

        db.table("calendars").update(update_data).eq("id", calendar_id).execute()

        response = db.table("calendars").select("*").eq("id", calendar_id).execute()
        return response.data[0]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{calendar_id}")
async def delete_calendar(
    calendar_id: str,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Delete calendar."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        db.table("calendars").delete().eq("id", calendar_id).eq("user_id", user_id).execute()
        return {"message": "Calendar deleted"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{calendar_id}/events", response_model=EventResponse)
async def create_event(
    calendar_id: str,
    event: EventCreate,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Create event in calendar."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        # Verify calendar ownership
        cal_response = db.table("calendars").select("id").eq("id", calendar_id).eq("user_id", user_id).execute()
        if not cal_response.data:
            raise HTTPException(status_code=404, detail="Calendar not found")

        event_id = str(uuid.uuid4())
        event_data = {
            "id": event_id,
            "calendar_id": calendar_id,
            "user_id": user_id,
            "title": event.title,
            "description": event.description,
            "event_type": event.event_type,
            "start_time": event.start_time.isoformat(),
            "end_time": event.end_time.isoformat(),
            "location": event.location,
            "is_all_day": event.is_all_day,
            "reminder_minutes": event.reminder_minutes,
            "is_recurring": bool(event.recurrence_rule),
            "recurrence_rule": event.recurrence_rule,
            "recurrence_end": event.recurrence_end.isoformat() if event.recurrence_end else None,
            "is_cancelled": False,
            "status": "scheduled",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }

        db.table("events").insert(event_data).execute()
        return event_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{calendar_id}/events", response_model=List[EventResponse])
async def get_events(
    calendar_id: str,
    start_date: datetime = Query(None),
    end_date: datetime = Query(None),
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get events from calendar."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        query = db.table("events").select("*").eq("calendar_id", calendar_id).eq("user_id", user_id)

        if start_date:
            query = query.gte("start_time", start_date.isoformat())
        if end_date:
            query = query.lte("end_time", end_date.isoformat())

        response = query.execute()
        return response.data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{calendar_id}/events/available-slots", response_model=List[tuple])
async def get_available_slots(
    calendar_id: str,
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    duration_minutes: int = Query(60),
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get available time slots."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        response = db.table("events").select("*").eq("calendar_id", calendar_id).eq("user_id", user_id).execute()
        events = response.data

        slots = CalendarService.get_available_slots(
            events,
            start_date,
            end_date,
            duration_minutes
        )

        return slots

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{calendar_id}/events/{event_id}", response_model=EventResponse)
async def update_event(
    calendar_id: str,
    event_id: str,
    update: EventUpdate,
    authorization: str = None,
    db=Depends(get_supabase_client)
):
    """Update event."""
    try:
        user_id = verify_token(authorization.replace("Bearer ", ""))

        update_data = update.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow().isoformat()

        db.table("events").update(update_data).eq("id", event_id).eq("user_id", user_id).execute()

        response = db.table("events").select("*").eq("id", event_id).execute()
        return response.data[0]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{calendar_id}/events/{event_id}")
async def delete_event(
    calendar_id: str,
    event_id: str,
    authorization: str = None,
    db=Depends(get_supabase_client)
):
    """Delete event."""
    try:
        user_id = verify_token(authorization.replace("Bearer ", ""))

        db.table("events").delete().eq("id", event_id).eq("user_id", user_id).execute()
        return {"message": "Event deleted"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
