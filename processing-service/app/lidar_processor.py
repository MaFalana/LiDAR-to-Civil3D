import asyncio
import json
import time
import os
from pathlib import Path
from typing import Dict, List, Any
import logging

# LiDAR processing imports
import laspy
import numpy as np
from scipy.spatial import Delaunay
import ezdxf
import open3d as o3d
from pyproj import Transformer, CRS

from app.models import ProcessingRequest, PNEZDPoint
from app.storage import FileStorage

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LidarProcessor:
    """
    Processes LiDAR files using the same logic as the original Surface_Manager
    but adapted for async processing and web service architecture
    """
    
    def __init__(self, storage: FileStorage, websocket_manager=None):
        self.storage = storage
        self.websocket_manager = websocket_manager
    
    async def process_job(self, job_id: str, request: ProcessingRequest, jobs: Dict):
        """Main processing function for a job"""
        start_time = time.time()
        
        try:
            # Update status
            jobs[job_id].message = "Loading LiDAR files..."
            jobs[job_id].progress = 10
            
            # Send WebSocket update
            if self.websocket_manager:
                await self.websocket_manager.send_status_update(job_id, jobs[job_id])
            
            # Get uploaded files
            input_files = self.storage.get_upload_files(job_id)
            if not input_files:
                raise Exception("No LiDAR files found for processing")
            
            logger.info(f"Processing {len(input_files)} files for job {job_id}")
            
            all_points = []
            all_breaklines = []
            
            # Process each file
            for i, file_path in enumerate(input_files):
                jobs[job_id].message = f"Processing file {i+1}/{len(input_files)}: {file_path.name}"
                jobs[job_id].progress = 20 + (i * 40 // len(input_files))
                
                # Send WebSocket update
                if self.websocket_manager:
                    await self.websocket_manager.send_status_update(job_id, jobs[job_id])
                
                # Process single file
                points, breaklines = await self._process_single_file(
                    file_path, request.grid_spacing
                )
                
                if request.combine_to_dxf:
                    all_points.extend(points)
                    all_breaklines.extend(breaklines)
                else:
                    # Create individual output for each file
                    await self._create_outputs(
                        job_id, f"{file_path.stem}_{i}", 
                        points, breaklines, request
                    )
            
            # Create combined output if requested
            if request.combine_to_dxf and input_files:
                jobs[job_id].message = "Creating combined output..."
                jobs[job_id].progress = 70
                
                await self._create_outputs(
                    job_id, "combined", all_points, all_breaklines, request
                )
            
            # Generate preview data
            jobs[job_id].message = "Generating preview data..."
            jobs[job_id].progress = 85
            
            preview_points = all_points if request.combine_to_dxf else points
            await self._generate_preview(job_id, preview_points)
            
            # Apply coordinate transformation if needed
            if request.source_crs and request.target_crs:
                jobs[job_id].message = "Applying coordinate transformation..."
                jobs[job_id].progress = 95
                
                await self._apply_coordinate_transformation(
                    job_id, request.source_crs, request.target_crs
                )
            
            processing_time = time.time() - start_time
            logger.info(f"Job {job_id} completed in {processing_time:.2f} seconds")
            
        except Exception as e:
            logger.error(f"Error processing job {job_id}: {str(e)}")
            raise e
    
    async def _process_single_file(self, file_path: Path, voxel_size: int):
        """Process a single LiDAR file"""
        logger.info(f"Processing file: {file_path}")
        
        # Read LAS/LAZ file
        with laspy.open(file_path) as las_file:
            las = las_file.read()
        
        # Extract and downsample ground points
        if hasattr(las, 'classification') and 2 in las.classification:
            # Filter ground points (classification 2)
            ground_mask = las.classification == 2
            logger.info(f"Found {np.sum(ground_mask)} ground points")
            
            # Create point cloud for voxel downsampling
            xyz = np.vstack((las.x[ground_mask], las.y[ground_mask], las.z[ground_mask])).T
            
            # Voxel downsampling using Open3D
            pcd = o3d.geometry.PointCloud()
            pcd.points = o3d.utility.Vector3dVector(xyz)
            
            downsampled_pcd = pcd.voxel_down_sample(voxel_size)
            points = np.asarray(downsampled_pcd.points)
            
            logger.info(f"After downsampling: {len(points)} points")
        else:
            # Use all points if no classification
            points = np.column_stack((las.x, las.y, las.z))
            logger.info(f"No classification found, using all {len(points)} points")
        
        # Extract breaklines using Delaunay triangulation
        breaklines = await self._extract_breaklines(points, threshold=0.50)
        
        return points, breaklines
    
    async def _extract_breaklines(self, points: np.ndarray, threshold: float = 0.50):
        """Extract breaklines using the same algorithm as original Surface_Manager"""
        try:
            if len(points) < 3:
                logger.warning("Not enough points for triangulation")
                return []
            
            logger.info(f"Computing triangulation for {len(points)} points")
            
            # Build Delaunay triangulation
            tri = Delaunay(points[:, :2])  # Use only X, Y for triangulation
            
            # Calculate elevation gradients for each edge
            gradients = []
            for simplex in tri.simplices:
                p1, p2, p3 = points[simplex]
                edges = [(p1, p2), (p2, p3), (p3, p1)]
                
                for p_start, p_end in edges:
                    dx = p_end[0] - p_start[0]
                    dy = p_end[1] - p_start[1]
                    dz = p_end[2] - p_start[2]
                    
                    distance_2d = (dx**2 + dy**2)**0.5
                    if distance_2d > 1:  # Only consider edges longer than 1 unit
                        gradient = abs(dz / distance_2d) if distance_2d > 0 else 0
                        gradients.append((p_start, p_end, gradient))
            
            # Filter edges with high gradients as breaklines
            breaklines = []
            for p_start, p_end, gradient in gradients:
                if gradient > threshold:
                    breaklines.append([p_start.tolist(), p_end.tolist()])
            
            logger.info(f"Extracted {len(breaklines)} breaklines")
            return breaklines
            
        except Exception as e:
            logger.error(f"Error extracting breaklines: {e}")
            return []
    
    async def _create_outputs(self, job_id: str, name: str, points: np.ndarray, 
                            breaklines: List, request: ProcessingRequest):
        """Create output files in requested formats"""
        output_dir = self.storage.get_job_output_dir(job_id)
        
        for format in request.output_formats:
            if format.lower() == 'dxf':
                await self._create_dxf(output_dir / f"{name}.dxf", points, breaklines, request)
            elif format.lower() == 'csv':
                await self._create_csv(output_dir / f"{name}.csv", points)
            elif format.lower() == 'dwg':
                # DWG creation would require additional libraries
                logger.warning("DWG format not yet implemented")
    
    async def _create_dxf(self, file_path: Path, points: np.ndarray, 
                         breaklines: List, request: ProcessingRequest):
        """Create DXF file using ezdxf"""
        try:
            doc = ezdxf.new(setup=True)
            
            # Set units based on request
            if request.output_units == "us-survey-feet":
                doc.header["$INSUNITS"] = 6  # US Survey Feet
            else:
                doc.header["$INSUNITS"] = 0  # Unitless
            
            msp = doc.modelspace()
            
            # Add points
            for x, y, z in points:
                msp.add_point((x, y, z), dxfattribs={'layer': 'Points'})
            
            # Add breaklines as 3D polylines
            for breakline in breaklines:
                if len(breakline) >= 2:
                    points_3d = [(p[0], p[1], p[2]) for p in breakline]
                    msp.add_polyline3d(points_3d, dxfattribs={'layer': 'Breaklines'})
            
            doc.saveas(file_path)
            logger.info(f"Created DXF file: {file_path}")
            
        except Exception as e:
            logger.error(f"Error creating DXF: {e}")
            raise e
    
    async def _create_csv(self, file_path: Path, points: np.ndarray):
        """Create CSV file with PNEZD format"""
        try:
            with open(file_path, 'w') as f:
                f.write("Point,Northing,Easting,Elevation,Description\n")
                for i, (x, y, z) in enumerate(points, 1):
                    f.write(f"{i},{y:.3f},{x:.3f},{z:.3f},Ground Point\n")
            
            logger.info(f"Created CSV file: {file_path}")
            
        except Exception as e:
            logger.error(f"Error creating CSV: {e}")
            raise e
    
    async def _generate_preview(self, job_id: str, points: np.ndarray):
        """Generate preview data for the frontend"""
        try:
            # Convert points to PNEZD format
            pnezd_points = []
            for i, (x, y, z) in enumerate(points, 1):
                pnezd_points.append({
                    "point_number": i,
                    "northing": float(y),
                    "easting": float(x),
                    "elevation": float(z),
                    "description": "Ground Point"
                })
            
            # Calculate bounds
            bounds = {
                "min_northing": float(np.min(points[:, 1])),
                "max_northing": float(np.max(points[:, 1])),
                "min_easting": float(np.min(points[:, 0])),
                "max_easting": float(np.max(points[:, 0])),
                "min_elevation": float(np.min(points[:, 2])),
                "max_elevation": float(np.max(points[:, 2]))
            }
            
            preview_data = {
                "points": pnezd_points,
                "bounds": bounds,
                "total_points": len(pnezd_points)
            }
            
            # Save preview data
            preview_file = self.storage.get_preview_path(job_id)
            with open(preview_file, 'w') as f:
                json.dump(preview_data, f)
            
            logger.info(f"Generated preview data: {len(pnezd_points)} points")
            
        except Exception as e:
            logger.error(f"Error generating preview: {e}")
            raise e
    
    async def _apply_coordinate_transformation(self, job_id: str, source_crs: int, target_crs: int):
        """Apply coordinate transformation to output files"""
        try:
            transformer = Transformer.from_crs(source_crs, target_crs, always_xy=True)
            
            # Transform preview data
            preview_file = self.storage.get_preview_path(job_id)
            if preview_file.exists():
                with open(preview_file, 'r') as f:
                    data = json.load(f)
                
                # Transform each point
                for point in data["points"]:
                    x, y = transformer.transform(point["easting"], point["northing"])
                    point["easting"] = x
                    point["northing"] = y
                
                # Recalculate bounds
                eastings = [p["easting"] for p in data["points"]]
                northings = [p["northing"] for p in data["points"]]
                
                data["bounds"].update({
                    "min_easting": min(eastings),
                    "max_easting": max(eastings),
                    "min_northing": min(northings),
                    "max_northing": max(northings)
                })
                
                # Save transformed data
                with open(preview_file, 'w') as f:
                    json.dump(data, f)
                
                logger.info(f"Applied coordinate transformation: EPSG:{source_crs} -> EPSG:{target_crs}")
            
        except Exception as e:
            logger.error(f"Error applying coordinate transformation: {e}")
            raise e