"""File handling utilities."""
import os
import mimetypes
from typing import Optional
from pathlib import Path


class FileManager:
    """File management utilities."""

    ALLOWED_EXTENSIONS = {
        'pdf', 'docx', 'doc', 'txt', 'xlsx', 'xls',
        'jpg', 'jpeg', 'png', 'gif', 'bmp'
    }

    UPLOAD_DIR = "uploads"

    @classmethod
    def ensure_upload_dir(cls):
        """Ensure upload directory exists."""
        os.makedirs(cls.UPLOAD_DIR, exist_ok=True)

    @staticmethod
    def get_file_extension(filename: str) -> str:
        """Get file extension."""
        return filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''

    @staticmethod
    def is_allowed_file(filename: str) -> bool:
        """Check if file extension is allowed."""
        ext = FileManager.get_file_extension(filename)
        return ext in FileManager.ALLOWED_EXTENSIONS

    @staticmethod
    def get_mime_type(filename: str) -> str:
        """Get MIME type of file."""
        mime_type, _ = mimetypes.guess_type(filename)
        return mime_type or "application/octet-stream"

    @staticmethod
    def get_file_size(filepath: str) -> int:
        """Get file size in bytes."""
        return os.path.getsize(filepath)

    @staticmethod
    def delete_file(filepath: str) -> bool:
        """Delete file."""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
            return False
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False

    @staticmethod
    def clean_old_files(days: int = 30):
        """Delete files older than specified days."""
        import time
        cutoff_time = time.time() - (days * 86400)

        for filename in os.listdir(FileManager.UPLOAD_DIR):
            filepath = os.path.join(FileManager.UPLOAD_DIR, filename)
            if os.path.isfile(filepath):
                if os.stat(filepath).st_mtime < cutoff_time:
                    try:
                        os.remove(filepath)
                    except Exception as e:
                        print(f"Error deleting file {filepath}: {e}")
