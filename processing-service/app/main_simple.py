from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from typing import List, Optional, Dict
import os
import uuid
import json
import asyncio
from pathlib import Path
import time
import laspy
import numpy as np

# Simplified models for testing
from pydantic import BaseModel

class ProcessingRequest(BaseModel):
    grid_spacing: int = 25
    source_crs: Optional[int] = None
    target_crs: Optional[int] = None
    output_formats: List[str] = ["dxf"]
    output_units: str = "unitless"
    combine_to_dxf: bool = False

class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: int = 0
    message: str = ""
    error: Optional[str] = None
    file_paths: List[str] = []
    created_at: Optional[str] = None
    completed_at: Optional[str] = None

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

# In-memory job tracking (use Redis in production)
jobs = {}

# Simple WebSocket manager
class SimpleWebSocketManager:
    def __init__(self):
        self.connections = {}
    
    async def connect(self, websocket: WebSocket, job_id: str):
        await websocket.accept()
        if job_id not in self.connections:
            self.connections[job_id] = []
        self.connections[job_id].append(websocket)
        print(f"WebSocket connected for job {job_id}")
    
    def disconnect(self, websocket: WebSocket, job_id: str):
        if job_id in self.connections:
            if websocket in self.connections[job_id]:
                self.connections[job_id].remove(websocket)
                if not self.connections[job_id]:
                    del self.connections[job_id]
    
    async def send_status_update(self, job_id: str, status: JobStatus):
        if job_id not in self.connections:
            return
        
        status_dict = {
            "job_id": status.job_id,
            "status": status.status,
            "progress": status.progress,
            "message": status.message,
            "error": status.error
        }
        
        message = json.dumps(status_dict)
        disconnected = []
        
        for websocket in self.connections[job_id]:
            try:
                await websocket.send_text(message)
            except:
                disconnected.append(websocket)
        
        for ws in disconnected:
            self.disconnect(ws, job_id)

websocket_manager = SimpleWebSocketManager()

# Real LAS processing function
def process_real_las_file(file_path: str, grid_spacing: int = 25):
    """Process a real LAS file and extract ground points"""
    try:
        print(f"Processing LAS file: {file_path}")
        
        # Read LAS file
        with laspy.open(file_path) as las_file:
            las = las_file.read()
        
        total_points = len(las.x)
        print(f"Total points in file: {total_points}")
        
        # Check for classification and extract ground points
        if hasattr(las, 'classification'):
            ground_mask = las.classification == 2
            ground_count = np.sum(ground_mask)
            print(f"Ground points (class 2): {ground_count}")
            
            if ground_count > 0:
                x_coords = las.x[ground_mask]
                y_coords = las.y[ground_mask]
                z_coords = las.z[ground_mask]
            else:
                print("No ground points found, using all points")
                x_coords = las.x
                y_coords = las.y
                z_coords = las.z
        else:
            print("No classification found, using all points")
            x_coords = las.x
            y_coords = las.y
            z_coords = las.z
        
        # Simple downsampling
        points_count = len(x_coords)
        downsample_factor = max(1, points_count // (grid_spacing * 100))
        
        if downsample_factor > 1:
            indices = np.arange(0, points_count, downsample_factor)
            x_coords = x_coords[indices]
            y_coords = y_coords[indices]
            z_coords = z_coords[indices]
            print(f"Downsampled to {len(x_coords)} points")
        
        # Create PNEZD points
        points = []
        for i, (x, y, z) in enumerate(zip(x_coords, y_coords, z_coords), 1):
            points.append({
                "point_number": i,
                "northing": float(y),
                "easting": float(x), 
                "elevation": float(z),
                "description": "Ground Point"
            })
        
        # Calculate bounds
        bounds = {
            "min_northing": float(np.min(y_coords)),
            "max_northing": float(np.max(y_coords)),
            "min_easting": float(np.min(x_coords)),
            "max_easting": float(np.max(x_coords)),
            "min_elevation": float(np.min(z_coords)),
            "max_elevation": float(np.max(z_coords))
        }
        
        return {
            "points": points,
            "bounds": bounds,
            "total_points": len(points),
            "original_points": total_points
        }
        
    except Exception as e:
        print(f"Error processing LAS file: {e}")
        raise e

# Store processed results
processed_results = {}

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
    background_tasks.add_task(process_lidar_files_mock, job_id, request)
    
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
    
    # Check if we have real processed data
    if job_id in processed_results:
        result = processed_results[job_id]
        # Limit points for preview
        points = result["points"][:limit] if limit else result["points"]
        
        return {
            "points": points,
            "total_points": result["total_points"],
            "bounds": result["bounds"],
            "job_id": job_id,
            "original_points": result.get("original_points", len(points))
        }
    else:
        # Fallback to mock data if no real processing occurred
        total_mock_points = 2500
        actual_limit = min(limit, total_mock_points) if limit else total_mock_points
        
        mock_points = [
            {"point_number": i, "northing": 1000.0 + i*0.5, "easting": 2000.0 + i*0.3, "elevation": 100.0 + i/50, "description": "Ground Point"}
            for i in range(1, actual_limit + 1)
        ]
        
        return {
            "points": mock_points,
            "total_points": len(mock_points),
            "bounds": {
                "min_northing": 1000.0,
                "max_northing": 1000.0 + actual_limit*0.5,
                "min_easting": 2000.0,
                "max_easting": 2000.0 + actual_limit*0.3,
                "min_elevation": 100.0,
                "max_elevation": 100.0 + actual_limit/50
            },
            "job_id": job_id
        }

@app.get("/export/{job_id}")
async def export_csv(job_id: str, format: str = "csv"):
    """Export preview data as CSV"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    if job.status != "completed":
        raise HTTPException(status_code=400, detail="Job not completed")
    
    # Create mock CSV content
    csv_content = "Point,Northing,Easting,Elevation,Description\n"
    for i in range(1, 11):
        csv_content += f"{i},{1000.0 + i},{2000.0 + i},{100.0 + i/10},Ground Point\n"
    
    # Save to temp file and return
    temp_file = f"/tmp/pnezd_preview_{job_id}.csv"
    with open(temp_file, 'w') as f:
        f.write(csv_content)
    
    return FileResponse(
        temp_file,
        filename=f"pnezd_preview_{job_id}.csv",
        media_type="text/csv"
    )

@app.post("/upload/{job_id}")
async def upload_files(job_id: str, files: List[UploadFile] = File(...)):
    """Upload LiDAR files for processing"""
    try:
        uploaded_paths = []
        
        for file in files:
            if not file.filename.lower().endswith(('.las', '.laz')):
                raise HTTPException(status_code=400, detail=f"Invalid file type: {file.filename}")
            
            # Mock file saving
            uploaded_paths.append(f"/mock/path/{file.filename}")
        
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

async def process_lidar_files_mock(job_id: str, request: ProcessingRequest):
    """Process LAS files with real data"""
    try:
        jobs[job_id].status = "processing"
        jobs[job_id].message = "Starting LiDAR processing"
        jobs[job_id].progress = 10
        
        # Send WebSocket update
        await websocket_manager.send_status_update(job_id, jobs[job_id])
        
        # Check if we should process the real LAS file
        las_file_path = "/Users/malik/Downloads/MC_01501680.las"
        if Path(las_file_path).exists():
            # Process real LAS file
            steps = [
                (20, "Loading LAS file..."),
                (40, "Extracting ground points..."),
                (60, "Downsampling points..."),
                (80, "Creating PNEZD data..."),
                (90, "Calculating bounds..."),
                (95, "Generating preview data..."),
            ]
            
            for progress, message in steps:
                jobs[job_id].progress = progress
                jobs[job_id].message = message
                await websocket_manager.send_status_update(job_id, jobs[job_id])
                await asyncio.sleep(1)  # Brief pause for UI updates
            
            # Actually process the LAS file
            try:
                result = process_real_las_file(las_file_path, request.grid_spacing)
                processed_results[job_id] = result
                jobs[job_id].message = f"Processed {result['total_points']} points from {result['original_points']} original points"
            except Exception as e:
                print(f"LAS processing error: {e}")
                jobs[job_id].message = "LAS processing failed, using mock data"
        else:
            # Fallback to mock processing
            steps = [
                (20, "Loading LiDAR files..."),
                (40, "Extracting ground points..."),
                (60, "Downsampling points..."),
                (80, "Extracting breaklines..."),
                (90, "Creating output files..."),
                (95, "Generating preview data..."),
            ]
            
            for progress, message in steps:
                await asyncio.sleep(2)  # Simulate processing time
                jobs[job_id].progress = progress
                jobs[job_id].message = message
                await websocket_manager.send_status_update(job_id, jobs[job_id])
        
        jobs[job_id].status = "completed"
        jobs[job_id].progress = 100
        if job_id not in processed_results:
            jobs[job_id].message = "Processing completed successfully (mock data)"
        
        # Final WebSocket update
        await websocket_manager.send_status_update(job_id, jobs[job_id])
        
    except Exception as e:
        jobs[job_id].status = "failed"
        jobs[job_id].message = f"Processing failed: {str(e)}"
        jobs[job_id].error = str(e)
        
        # Error WebSocket update
        await websocket_manager.send_status_update(job_id, jobs[job_id])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)