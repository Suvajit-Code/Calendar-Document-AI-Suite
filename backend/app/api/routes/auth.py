"""Authentication routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime, timedelta
from app.core.security import security_manager
from app.core.database import get_supabase_client
from app.schemas.schemas import (
    UserCreate, UserLogin, UserResponse, UserWithToken, Token
)
import uuid

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/register", response_model=UserWithToken)
async def register(user: UserCreate, db=Depends(get_supabase_client)):
    """Register a new user."""
    try:
        # Check if user exists
        response = db.table("users").select("id").eq("email", user.email).execute()
        if response.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Hash password
        hashed_password = security_manager.hash_password(user.password)

        # Create user
        user_id = str(uuid.uuid4())
        user_data = {
            "id": user_id,
            "email": user.email,
            "full_name": user.full_name,
            "hashed_password": hashed_password,
            "is_active": True,
            "is_verified": False
        }
        user_data["created_at"] = datetime.utcnow()

        db.table("users").insert(user_data).execute()

        # Generate tokens
        access_token = security_manager.create_access_token(
            data={"sub": user_id, "email": user.email}
        )
        refresh_token = security_manager.create_refresh_token(
            data={"sub": user_id}
        )

        return {
            "id": user_id,
            "email": user.email,
            "full_name": user.full_name,
            "is_active": True,
            "is_verified": False,
            "created_at": user_data["created_at"],
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/login", response_model=UserWithToken)
async def login(user: UserLogin, db=Depends(get_supabase_client)):
    """Login user."""
    try:
        # Find user
        response = db.table("users").select("*").eq("email", user.email).execute()
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        user_data = response.data[0]

        # Verify password
        if not security_manager.verify_password(user.password, user_data["hashed_password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        # Generate tokens
        access_token = security_manager.create_access_token(
            data={"sub": user_data["id"], "email": user_data["email"]}
        )
        refresh_token = security_manager.create_refresh_token(
            data={"sub": user_data["id"]}
        )

        return {
            "id": user_data["id"],
            "email": user_data["email"],
            "full_name": user_data["full_name"],
            "is_active": user_data["is_active"],
            "is_verified": user_data["is_verified"],
            "created_at": user_data["created_at"],
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/refresh", response_model=Token)
async def refresh_token(token: str):
    """Refresh access token."""
    try:
        payload = security_manager.verify_token(token)
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )

        user_id = payload.get("sub")
        access_token = security_manager.create_access_token(
            data={"sub": user_id}
        )

        return {
            "access_token": access_token,
            "refresh_token": token,
            "token_type": "bearer"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
