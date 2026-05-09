"""Document routes with AI analysis."""
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, status, Header, BackgroundTasks
from fastapi.responses import FileResponse
from typing import List, Optional
import uuid
import os
from datetime import datetime

from app.schemas.schemas import (
    DocumentResponse, DocumentDetailResponse, DocumentUpdate, DocumentSummary
)
from app.core.database import get_supabase_client
from app.core.security import security_manager, encryption_manager
from app.ml.document_analyzer import get_analyzer

router = APIRouter(prefix="/api/documents", tags=["documents"])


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

async def run_background_analysis(doc_id: str, file_path: str, file_extension: str, db):
    """Perform AI analysis and update the document record."""
    try:
        analyzer = get_analyzer()
        analysis = analyzer.analyze_document(
            text="",
            file_path=file_path,
            file_type=file_extension
        )
        
        db.table("documents").update({
            "summary": analysis.get("summary", ""),
            "key_points": str(analysis.get("key_points", [])),
            "sentiment": analysis.get("sentiment", {}).get("sentiment", ""),
            "entities": str(analysis.get("entities", [])),
            "status": "completed",
            "updated_at": datetime.utcnow().isoformat()
        }).eq("id", doc_id).execute()
    except Exception as e:
        print(f"Background analysis failed for {doc_id}: {str(e)}")
        db.table("documents").update({"status": "failed"}).eq("id", doc_id).execute()

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    title: str = None,
    description: str = None,
    is_encrypted: bool = True,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Upload and analyze document."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        if not title:
            title = file.filename

        # Create upload directory
        os.makedirs("uploads", exist_ok=True)

        # Save file
        file_id = str(uuid.uuid4())
        file_extension = file.filename.split(".")[-1].lower()
        file_path = f"uploads/{file_id}.{file_extension}"

        contents = await file.read()
        file_size = len(contents)

        # Encrypt if needed
        if is_encrypted:
            encryption_key = encryption_manager.generate_file_key()
            encrypted_contents = encryption_manager.encrypt_file_content(contents, encryption_key)
            with open(file_path, "wb") as f:
                f.write(encrypted_contents)
        else:
            with open(file_path, "wb") as f:
                f.write(contents)
            encryption_key = None

        # Store in database
        document_data = {
            "id": file_id,
            "user_id": user_id,
            "title": title,
            "description": description,
            "file_name": file.filename,
            "file_type": file_extension,
            "file_size": file_size,
            "file_path": file_path,
            "is_encrypted": is_encrypted,
            "encryption_key": encryption_key,
            "status": "processing",
            "summary": None,  # Will be populated by background task
            "key_points": None,
            "sentiment": None,
            "entities": None,
            "is_public": False,
            "upload_date": datetime.utcnow().isoformat(),
            "access_count": 0,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }

        db.table("documents").insert(document_data).execute()

        # Queue the AI analysis
        background_tasks.add_task(run_background_analysis, file_id, file_path, file_extension, db)

        # Log activity
        activity_data = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "action": "upload",
            "entity_type": "document",
            "entity_id": file_id,
            "status": "success",
            "timestamp": datetime.utcnow().isoformat()
        }
        db.table("activity_logs").insert(activity_data).execute()

        return document_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[DocumentResponse])
async def get_documents(
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get all documents for user."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))
        response = db.table("documents").select("*").eq("user_id", user_id).execute()
        return response.data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document(
    document_id: str,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Get document details."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        response = db.table("documents").select("*").eq("id", document_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Document not found")

        document = response.data[0]

        # Check access
        if document["user_id"] != user_id and not document.get("is_public"):
            raise HTTPException(status_code=403, detail="Access denied")

        # Increment access count
        db.table("documents").update(
            {"access_count": document.get("access_count", 0) + 1,
             "last_accessed": datetime.utcnow().isoformat()}
        ).eq("id", document_id).execute()

        return document

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: str,
    update: DocumentUpdate,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Update document."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        response = db.table("documents").select("id").eq("id", document_id).eq("user_id", user_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Document not found")

        update_data = update.model_dump(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow().isoformat()

        db.table("documents").update(update_data).eq("id", document_id).execute()

        response = db.table("documents").select("*").eq("id", document_id).execute()
        return response.data[0]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Delete document."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        # Get document to delete file
        response = db.table("documents").select("file_path").eq("id", document_id).eq("user_id", user_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Document not found")

        file_path = response.data[0].get("file_path")
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

        db.table("documents").delete().eq("id", document_id).execute()

        # Log activity
        activity_data = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "action": "delete",
            "entity_type": "document",
            "entity_id": document_id,
            "status": "success",
            "timestamp": datetime.utcnow().isoformat()
        }
        db.table("activity_logs").insert(activity_data).execute()

        return {"message": "Document deleted"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{document_id}/share")
async def share_document(
    document_id: str,
    shared_with: str,
    access_type: str = "view",
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Share document with another user."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        response = db.table("documents").select("id").eq("id", document_id).eq("user_id", user_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Document not found")

        share_id = str(uuid.uuid4())
        import secrets
        share_link = secrets.token_urlsafe(32)

        share_data = {
            "id": share_id,
            "document_id": document_id,
            "shared_by": user_id,
            "shared_with": shared_with,
            "share_link": share_link,
            "access_type": access_type,
            "is_active": True,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }

        db.table("shared_files").insert(share_data).execute()

        # Log activity
        activity_data = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "action": "share",
            "entity_type": "document",
            "entity_id": document_id,
            "details": f"Shared with {shared_with}",
            "status": "success",
            "timestamp": datetime.utcnow().isoformat()
        }
        db.table("activity_logs").insert(activity_data).execute()

        return {"share_link": share_link, "share_id": share_id}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{document_id}/download")
async def download_document(
    document_id: str,
    authorization: str = None,
    db=Depends(get_supabase_client)
):
    """Download document."""
    try:
        user_id = verify_token(authorization.replace("Bearer ", ""))

        response = db.table("documents").select("*").eq("id", document_id).eq("user_id", user_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Document not found")

        document = response.data[0]
        file_path = document.get("file_path")

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")

        # Log activity
        activity_data = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "action": "download",
            "entity_type": "document",
            "entity_id": document_id,
            "status": "success",
            "timestamp": datetime.utcnow().isoformat()
        }
        db.table("activity_logs").insert(activity_data).execute()

        return FileResponse(file_path, filename=document.get("file_name"))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/bulk")
async def delete_documents_bulk(
    document_ids: List[str],
    authorization: Optional[str] = Header(None),
    db=Depends(get_supabase_client)
):
    """Delete multiple documents at once."""
    try:
        if not authorization:
            raise HTTPException(status_code=401, detail="Missing authorization header")
        user_id = verify_token(authorization.replace("Bearer ", ""))

        # Fetch all file paths first to clean up local storage
        response = db.table("documents")\
            .select("id, file_path")\
            .in_("id", document_ids)\
            .eq("user_id", user_id)\
            .execute()
        
        valid_docs = response.data
        if not valid_docs:
            return {"message": "No valid documents found to delete", "deleted_count": 0}

        # Remove files from disk
        for doc in valid_docs:
            file_path = doc.get("file_path")
            if file_path and os.path.exists(file_path):
                os.remove(file_path)

        # Delete records from DB
        valid_ids = [d["id"] for d in valid_docs]
        db.table("documents").delete().in_("id", valid_ids).execute()

        return {"message": f"Successfully deleted {len(valid_ids)} documents", "deleted_count": len(valid_ids)}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
