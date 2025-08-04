import laspy
import numpy as np
import json
from pathlib import Path
from typing import List, Dict, Any

class RealLASProcessor:
    """Process real LAS files for the web service"""
    
    def __init__(self):
        pass
    
    def process_las_file(self, file_path: str, grid_spacing: int = 25) -> Dict[str, Any]:
        """Process a real LAS file and extract ground points"""
        try:
            print(f"Processing LAS file: {file_path}")
            
            # Read LAS file
            with laspy.open(file_path) as las_file:
                las = las_file.read()
            
            print(f"Total points in file: {len(las.x)}")
            print(f"Available attributes: {list(las.point_format.dimension_names)}")
            
            # Check for classification
            if hasattr(las, 'classification'):
                print(f"Classification values: {np.unique(las.classification)}")
                # Filter ground points (classification 2)
                ground_mask = las.classification == 2
                ground_count = np.sum(ground_mask)
                print(f"Ground points (class 2): {ground_count}")
                
                if ground_count > 0:
                    # Use ground points
                    x_coords = las.x[ground_mask]
                    y_coords = las.y[ground_mask]
                    z_coords = las.z[ground_mask]
                else:
                    print("No classification 2 points found, using all points")
                    x_coords = las.x
                    y_coords = las.y
                    z_coords = las.z
            else:
                print("No classification attribute found, using all points")
                x_coords = las.x
                y_coords = las.y
                z_coords = las.z
            
            # Simple downsampling (every nth point based on grid spacing)
            total_points = len(x_coords)
            downsample_factor = max(1, total_points // (grid_spacing * 100))  # Approximate grid
            
            if downsample_factor > 1:
                indices = np.arange(0, total_points, downsample_factor)
                x_coords = x_coords[indices]
                y_coords = y_coords[indices]
                z_coords = z_coords[indices]
                print(f"Downsampled to {len(x_coords)} points (factor: {downsample_factor})")
            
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
                "original_points": total_points,
                "processing_info": {
                    "ground_points_found": ground_count if hasattr(las, 'classification') else total_points,
                    "downsample_factor": downsample_factor,
                    "grid_spacing": grid_spacing
                }
            }
            
        except Exception as e:
            print(f"Error processing LAS file: {e}")
            raise e

if __name__ == "__main__":
    # Test with the provided file
    processor = RealLASProcessor()
    result = processor.process_las_file("/Users/malik/Downloads/MC_01501680.las")
    print(f"Processed {result['total_points']} points")
    print(f"Bounds: {result['bounds']}")