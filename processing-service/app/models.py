from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from enum import Enum

class JobStatusEnum(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ProcessingRequest(BaseModel):
    grid_spacing: int = 25
    source_crs: Optional[int] = None
    target_crs: Optional[int] = None
    output_formats: List[str] = ["dxf"]
    output_units: str = "unitless"
    combine_to_dxf: bool = False
    file_urls: Optional[List[str]] = None  # For remote file processing

class JobStatus(BaseModel):
    job_id: str
    status: JobStatusEnum
    progress: int = 0
    message: str = ""
    error: Optional[str] = None
    file_paths: Optional[List[str]] = None
    created_at: Optional[str] = None
    completed_at: Optional[str] = None

class PNEZDPoint(BaseModel):
    point_number: int
    northing: float
    easting: float
    elevation: float
    description: str = "Ground Point"

class ProcessingResult(BaseModel):
    job_id: str
    points: List[PNEZDPoint]
    bounds: Dict[str, float]
    total_points: int
    processing_time: float
    output_files: List[str]