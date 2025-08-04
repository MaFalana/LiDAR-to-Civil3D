from fastapi import WebSocket
from typing import Dict, List
import json
import asyncio
from app.models import JobStatus

class WebSocketManager:
    """Manages WebSocket connections for real-time status updates"""
    
    def __init__(self):
        # Dictionary mapping job_id to list of connected WebSockets
        self.connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, job_id: str):
        """Accept a new WebSocket connection for a job"""
        await websocket.accept()
        
        if job_id not in self.connections:
            self.connections[job_id] = []
        
        self.connections[job_id].append(websocket)
        print(f"WebSocket connected for job {job_id}. Total connections: {len(self.connections[job_id])}")
    
    def disconnect(self, websocket: WebSocket, job_id: str):
        """Remove a WebSocket connection"""
        if job_id in self.connections:
            if websocket in self.connections[job_id]:
                self.connections[job_id].remove(websocket)
                print(f"WebSocket disconnected for job {job_id}. Remaining connections: {len(self.connections[job_id])}")
                
                # Clean up empty job entries
                if not self.connections[job_id]:
                    del self.connections[job_id]
    
    async def send_status_update(self, job_id: str, status: JobStatus):
        """Send status update to all connected clients for a job"""
        if job_id not in self.connections:
            return
        
        # Convert status to dict for JSON serialization
        status_dict = {
            "job_id": status.job_id,
            "status": status.status,
            "progress": status.progress,
            "message": status.message,
            "error": status.error,
            "file_paths": status.file_paths,
            "created_at": status.created_at,
            "completed_at": status.completed_at
        }
        
        message = json.dumps(status_dict)
        
        # Send to all connected clients
        disconnected = []
        for websocket in self.connections[job_id]:
            try:
                await websocket.send_text(message)
            except Exception as e:
                print(f"Error sending to WebSocket: {e}")
                disconnected.append(websocket)
        
        # Remove disconnected WebSockets
        for ws in disconnected:
            self.disconnect(ws, job_id)
    
    async def send_custom_message(self, job_id: str, message_type: str, data: dict):
        """Send a custom message to all connected clients for a job"""
        if job_id not in self.connections:
            return
        
        message = json.dumps({
            "type": message_type,
            "job_id": job_id,
            "data": data
        })
        
        # Send to all connected clients
        disconnected = []
        for websocket in self.connections[job_id]:
            try:
                await websocket.send_text(message)
            except Exception as e:
                print(f"Error sending custom message to WebSocket: {e}")
                disconnected.append(websocket)
        
        # Remove disconnected WebSockets
        for ws in disconnected:
            self.disconnect(ws, job_id)
    
    def get_connection_count(self, job_id: str = None) -> int:
        """Get the number of active connections"""
        if job_id:
            return len(self.connections.get(job_id, []))
        else:
            return sum(len(conns) for conns in self.connections.values())
    
    def get_active_jobs(self) -> List[str]:
        """Get list of job IDs with active connections"""
        return list(self.connections.keys())