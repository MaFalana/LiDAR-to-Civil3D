from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from typing import List, Optional, Dict
import os
import uuid
import json
import asyncio
from pathlib import Path

from app.models import ProcessingRequest, JobStatus
from app.lidar_processor import LidarProcessor
from app.storage import FileStorage
from app.websocket_manager import WebSocketManager

app = FastAPI(
    title="LiDAR Processing Service",
    description="Heavy computation service for LiDAR point cloud processing",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on your deployment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize storage and WebSocket manager
storage = FileStorage()
websocket_manager = WebSocketManager()
processor = LidarProcessor(storage, websocket_manager)

# In-memory job tracking (use Redis in production)
jobs = {}

@app.get("/")
async def root():
    return {"message": "LiDAR Processing Service is running"}

@app.post("/process")
async def start_processing(
    request: ProcessingRequest,
    background_tasks: BackgroundTasks
):
    """Start LiDAR processing job"""
    job_id = str(uuid.uuid4())
    
    # Initialize job status
    jobs[job_id] = JobStatus(
        job_id=job_id,
        status="queued",
        progress=0,
        message="Job queued for processing"
    )
    
    # Start background processing
    background_tasks.add_task(process_lidar_files, job_id, request)
    
    return {"job_id": job_id, "status": "queued"}

@app.get("/status/{job_id}")
async def get_job_status(job_id: str):
    """Get processing job status"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return jobs[job_id]

@app.get("/preview/{job_id}")
async def get_preview_data(job_id: str, limit: int = 1000):
    """Get PNEZD preview data for processed job"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    if job.status != "completed":
        raise HTTPException(status_code=400, detail="Job not completed")
    
    try:
        preview_file = storage.get_preview_path(job_id)
        if not preview_file.exists():
            raise HTTPException(status_code=404, detail="Preview data not found")
        
        with open(preview_file, 'r') as f:
            data = json.load(f)
        
        # Limit points for preview
        points = data["points"][:limit] if limit else data["points"]
        
        return {
            "points": points,
            "total_points": len(data["points"]),
            "bounds": data.get("bounds", {}),
            "job_id": job_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading preview: {str(e)}")

@app.get("/download/{job_id}/{format}")
async def download_output(job_id: str, format: str):
    """Download processed output file"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    if job.status != "completed":
        raise HTTPException(status_code=400, detail="Job not completed")
    
    try:
        output_file = storage.get_output_path(job_id, format)
        if not output_file.exists():
            raise HTTPException(status_code=404, detail=f"{format.upper()} file not found")
        
        return FileResponse(
            output_file,
            filename=f"lidar_surface_{job_id}.{format}",
            media_type="application/octet-stream"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading file: {str(e)}")

@app.post("/upload/{job_id}")
async def upload_files(job_id: str, files: List[UploadFile] = File(...)):
    """Upload LiDAR files for processing"""
    try:
        uploaded_paths = []
        
        for file in files:
            if not file.filename.lower().endswith(('.las', '.laz')):
                raise HTTPException(status_code=400, detail=f"Invalid file type: {file.filename}")
            
            file_path = await storage.save_upload(job_id, file)
            uploaded_paths.append(str(file_path))
        
        # Update job with file paths
        if job_id in jobs:
            jobs[job_id].file_paths = uploaded_paths
            jobs[job_id].message = f"Uploaded {len(uploaded_paths)} files"
        
        return {"job_id": job_id, "uploaded_files": len(uploaded_paths)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.websocket("/ws/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    """WebSocket endpoint for real-time status updates"""
    await websocket_manager.connect(websocket, job_id)
    try:
        while True:
            # Keep connection alive and listen for client messages
            data = await websocket.receive_text()
            # Echo back for connection testing
            await websocket.send_text(f"Received: {data}")
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket, job_id)

async def process_lidar_files(job_id: str, request: ProcessingRequest):
    """Background task to process LiDAR files"""
    try:
        jobs[job_id].status = "processing"
        jobs[job_id].message = "Starting LiDAR processing"
        
        # Notify WebSocket clients
        await websocket_manager.send_status_update(job_id, jobs[job_id])
        
        # Process with the LidarProcessor
        await processor.process_job(job_id, request, jobs)
        
        jobs[job_id].status = "completed"
        jobs[job_id].progress = 100
        jobs[job_id].message = "Processing completed successfully"
        
        # Final status update
        await websocket_manager.send_status_update(job_id, jobs[job_id])
        
    except Exception as e:
        jobs[job_id].status = "failed"
        jobs[job_id].message = f"Processing failed: {str(e)}"
        jobs[job_id].error = str(e)
        
        # Error status update
        await websocket_manager.send_status_update(job_id, jobs[job_id])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)