#!/usr/bin/env python3
"""
Development server startup script
"""
import uvicorn
import os
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

if __name__ == "__main__":
    # Create data directories if they don't exist
    data_dirs = ["data/uploads", "data/outputs", "data/previews", "logs"]
    for dir_path in data_dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    # Set environment variables for development
    os.environ.setdefault("PYTHONPATH", str(Path(__file__).parent))
    os.environ.setdefault("LOG_LEVEL", "INFO")
    
    print("🚀 Starting LiDAR Processing Service...")
    print("📁 Data directories created")
    print("🌐 Server will be available at: http://localhost:8001")
    print("📖 API docs at: http://localhost:8001/docs")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        reload_dirs=["app"],
        log_level="info"
    )