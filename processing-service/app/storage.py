import os
import aiofiles
from pathlib import Path
from typing import List
from fastapi import UploadFile
import shutil

class FileStorage:
    """Handles file storage for the processing service"""
    
    def __init__(self, base_path: str = "./data"):
        self.base_path = Path(base_path)
        self.uploads_path = self.base_path / "uploads"
        self.outputs_path = self.base_path / "outputs"
        self.previews_path = self.base_path / "previews"
        
        # Create directories
        for path in [self.uploads_path, self.outputs_path, self.previews_path]:
            path.mkdir(parents=True, exist_ok=True)
    
    def get_job_upload_dir(self, job_id: str) -> Path:
        """Get upload directory for a specific job"""
        job_dir = self.uploads_path / job_id
        job_dir.mkdir(exist_ok=True)
        return job_dir
    
    def get_job_output_dir(self, job_id: str) -> Path:
        """Get output directory for a specific job"""
        job_dir = self.outputs_path / job_id
        job_dir.mkdir(exist_ok=True)
        return job_dir
    
    async def save_upload(self, job_id: str, file: UploadFile) -> Path:
        """Save uploaded file"""
        upload_dir = self.get_job_upload_dir(job_id)
        file_path = upload_dir / file.filename
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        return file_path
    
    def get_upload_files(self, job_id: str) -> List[Path]:
        """Get list of uploaded files for a job"""
        upload_dir = self.get_job_upload_dir(job_id)
        return list(upload_dir.glob("*.las")) + list(upload_dir.glob("*.laz"))
    
    def get_output_path(self, job_id: str, format: str) -> Path:
        """Get output file path for specific format"""
        output_dir = self.get_job_output_dir(job_id)
        return output_dir / f"surface.{format.lower()}"
    
    def get_preview_path(self, job_id: str) -> Path:
        """Get preview data file path"""
        return self.previews_path / f"{job_id}_preview.json"
    
    def cleanup_job(self, job_id: str):
        """Clean up job files (optional)"""
        try:
            upload_dir = self.uploads_path / job_id
            output_dir = self.outputs_path / job_id
            preview_file = self.get_preview_path(job_id)
            
            if upload_dir.exists():
                shutil.rmtree(upload_dir)
            if output_dir.exists():
                shutil.rmtree(output_dir)
            if preview_file.exists():
                preview_file.unlink()
        except Exception as e:
            print(f"Error cleaning up job {job_id}: {e}")
    
    def get_storage_stats(self) -> dict:
        """Get storage usage statistics"""
        try:
            def get_dir_size(path: Path) -> int:
                if not path.exists():
                    return 0
                return sum(f.stat().st_size for f in path.rglob('*') if f.is_file())
            
            return {
                "uploads_size_mb": get_dir_size(self.uploads_path) / (1024 * 1024),
                "outputs_size_mb": get_dir_size(self.outputs_path) / (1024 * 1024),
                "previews_size_mb": get_dir_size(self.previews_path) / (1024 * 1024),
                "total_jobs": len(list(self.uploads_path.iterdir())),
            }
        except Exception:
            return {"error": "Could not calculate storage stats"}