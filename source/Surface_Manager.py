import threading
import logging
import os
import time
import laspy
import numpy as np
from scipy.spatial import Delaunay
import ezdxf
import open3d as o3d
import customtkinter as ctk

import csv
from pyproj import Transformer, CRS
#import pdal
import json


class Surface_Manager:
    def __init__(self):
        # Configure logging
        log_file = "LiDAR_processing.log"
        logging.basicConfig(
            filename=log_file,
            filemode="w",  # Overwrite log file each time
            format="%(asctime)s - %(levelname)s - %(message)s",
            level=logging.INFO
        )
        self.logger = logging.getLogger()
        
        self.path = ctk.StringVar()

        self.paths = []

        self.basename = ctk.StringVar()
        self.directory = ctk.StringVar()
        self.voxel_size = 25  
        self.threshold = 0.50  
        self.nth_point = 1  
        self.las = None  
        self.points = None  
        self.doc = ezdxf.new(setup=True)
        self.logger.info("Surface Manager initialized.")

    def run(self):
        # Start a new thread so the GUI remains responsive
        thread = threading.Thread(target=self._run_process)
        thread.daemon = True  # This allows the thread to exit when the main program closes
        thread.start()


    def _run_process(self):
        
        self.start_time_beg = time.time()

        for path in self.paths:

            self.path.set(path)

            basename = os.path.basename(path) # Get the base name of the file

            self.basename.set(os.path.splitext(basename)[0]) # Set the base name of the file without the extension

            self.directory.set(os.path.dirname(path)) # Set the directory of the file

            self.logger.info(f"Starting LiDAR surface processing for file: {self.basename.get()}")

            self.las = self.read_every_nth_point(self.nth_point)

            #self.detect_crs()

            if self.las is None or len(self.las) == 0:
                self.logger.error("No LiDAR points available.")
                return

            if self.las.classification is not None and 2 in self.las.classification: # if Point cloud is classified, filter ground points
                self.points = self.ground_point_reduction()
                self.logger.info(f"After down-sampling: {len(self.points)} points")
            else:
                self.points = np.column_stack((self.las.x, self.las.y, self.las.z))

                self.logger.info(f"{len(self.points)} unclassified points")

            self.logger.info("Extracting breaklines...")
            self.breaklines = self.extract_breaklines(self.path.get(), self.threshold)

            if not self.breaklines:
                self.logger.warning("No breaklines extracted.")
                return

            self.logger.info("Creating DXF file...")
            self.create_DXF(self.breaklines)

            self.logger.info("Saving DXF file...")
            self.save_DXF()

            self.logger.info("Processing completed for file: " + self.basename.get())

        self.end_time = time.time()
        self.elapsed_time = self.end_time - self.start_time_beg
        self.logger.info(f"Processing completed in {self.elapsed_time / 60:.2f} minutes.")



    def extract_breaklines(self, laz_file, threshold):
        try:
            # Read the LAZ file
            with laspy.open(laz_file) as file:
                points = file.read()
                self.logger.info(np.unique(points.classification))

            # Filter ground points (classification 2)
            #ground_points = points.points[points.classification == 2]
            ground_points = points.points

            if len(ground_points) == 0:
                self.logger.error("No ground points found in the LAZ file.")
                return []

            # Extract coordinates
            x_coords = ground_points.x
            y_coords = ground_points.y
            z_coords = ground_points.z

            #coords = np.vstack((x_coords, y_coords, z_coords)).T

            coords = self.points  # Use the downsampled points from voxel filtering
            
            self.logger.info(f"Shape of coordinates array: {coords.shape}")

            # Ensure there are enough points for triangulation
            if len(coords) < 3:
                self.logger.error("Not enough points for Delaunay triangulation!")
                return []

            # Build a Delaunay triangulation
            tri = Delaunay(coords[:, :2])
            self.logger.info(f"Triangulation completed. Number of simplices: {len(tri.simplices)}")

            # Calculate elevation gradients for each edge
            gradients = []
            for simplex in tri.simplices:
                p1, p2, p3 = coords[simplex]
                edges = [(p1, p2), (p2, p3), (p3, p1)]
                for p_start, p_end in edges:
                    dx = p_end[0] - p_start[0]
                    dy = p_end[1] - p_start[1]
                    dz = p_end[2] - p_start[2]
                    if (dx**2 + dy**2) > 1:
                        gradient = abs(dz / (dx**2 + dy**2)**0.5) if dx != 0 or dy != 0 else 0
                    gradients.append((p_start, p_end, gradient))
            self.logger.info(f"Calculated {len(gradients)} edge gradients.")

            # Filter edges with high gradients as breaklines and length greater than 1
            breaklines = []
            for p_start, p_end, gradient in gradients:
                if gradient > threshold and p_start is not None and p_end is not None:
                    if len(p_start) == 3 and len(p_end) == 3:  # Ensure 3D points
                        if np.linalg.norm(np.array(p_start) - np.array(p_end)) > 1:  # Check length
                            breaklines.append([p_start, p_end])

            # Deduplicate and format breaklines as lists of points
            formatted_breaklines = []
            for breakline in breaklines:
                valid_breakline = [(p[0], p[1], p[2]) for p in breakline if len(p) == 3]
                if len(valid_breakline) > 0:
                    formatted_breaklines.append(valid_breakline)

            self.logger.info(f"Extracted {len(formatted_breaklines)} 3D Breaklines.")
            return formatted_breaklines

        except Exception as e:
            print(f"Error: {e}")
            self.logger.error(f"Error: {e}")
            return []

    
    def read_every_nth_point(self, n): #Ground Point Reduction
        with laspy.open(self.path.get()) as file:
            points = file.read()
            return points[::n]
        

    def ground_point_reduction(self):
        self.logger.info("Checking available classifications...")
        self.logger.info(f"Available classifications: {np.unique(self.las.classification)}")
        #print([dimension.name for dimension in las.point_format.dimensions])

        #ground_points = las.points[las.classification == 2]  # Class 2: Ground
        #print(las)
        print(self.las.classification)
        pts_mask = self.las.classification == 2  #BUILDING CLASSIFICATION
        #print(pts_mask)
        self.logger.info(f"Number of points with classification 2: {np.sum(pts_mask)}")
        xyz_t = np.vstack((self.las.x[pts_mask], self.las.y[pts_mask], self.las.z[pts_mask]))
        #print(xyz_t)
        pcd_o3d = o3d.geometry.PointCloud()
        pcd_o3d.points = o3d.utility.Vector3dVector(xyz_t.transpose())

        self.logger.info(f"Before down-sampling: {len(pcd_o3d.points)} points")

        voxel_down_pcd_o3d = pcd_o3d.voxel_down_sample(self.voxel_size)
        #print(voxel_down_pcd_o3d)

        return np.asarray(voxel_down_pcd_o3d.points)

    def create_DXF(self, breaklines): # DXF Creation
        #doc = ezdxf.new()

        # Set units to US Survey Feet
        self.doc.header["$INSUNITS"] = 6  # 6 corresponds to "US Survey Feet" in AutoCAD

        msp = self.doc.modelspace()

        # Add each breakline as a polyline and filter out if length is less than 1
        for breakline in breaklines:
            #points_2d = [(x, y) for x, y, z in breakline]  # Ignore Z for 2D polyline
            points_3d = [(x, y, z) for x, y, z in breakline]
            #if points_3d > 1:
                #msp.add_lwpolyline(points_2d, dxfattribs={'layer': 'Breaklines'})
            msp.add_polyline3d(points_3d, dxfattribs={'layer': 'Breaklines'})

        for x, y, z in self.points:
            msp.add_point((x, y, z), dxfattribs={'layer': 'Points'})

        # save points to CSV
        #self.create_csv(self.points)


    def save_DXF(self): # Save the DXF file

        # output_dir = os.path.join(self.directory.get(), "_statewide", "County") # Set the output directory to the same parent directory as the input file

        # os.makedirs(output_dir, exist_ok=True) # Create the new directory if it doesn't exist 

        units = self.doc.header["$INSUNITS"]

        output_file = os.path.join(self.directory.get(), f"{self.basename.get()}.dxf")  # Set the output file path

        self.doc.saveas(output_file) # Save the DXF file

        self.logger.info(f"DXF file saved as {output_file}") 

    def create_csv(self, points):
        output_dir = os.path.join(self.directory.get(), "County") # Set the output directory to the same parent directory as the input file

        os.makedirs(output_dir, exist_ok=True) # Create the new directory if it doesn't exist 

        output_file = os.path.join(output_dir, f"{self.basename.get()}.csv")  # Set the output file path

        with open(output_file, "w", newline="") as file:
            writer = csv.writer(file)
            for i, point in enumerate(points):
                writer.writerow([i+1] + list(point)) # Write the index and point coordinates to the CSV file as a row - i.e. [#, x, y, z]
        print(f"✅ CSV file saved as {output_file}")
        


class Reprojection_Manager:
    def __init__(self):
        # Configure logging
        log_file = "LiDAR_processing.log"
        logging.basicConfig(
            filename=log_file,
            filemode="w",  # Overwrite log file each time
            format="%(asctime)s - %(levelname)s - %(message)s",
            level=logging.INFO
        )
        self.logger = logging.getLogger()
        
        self.path = ctk.StringVar()

        self.paths = []

        self.basename = ctk.StringVar()
        self.directory = ctk.StringVar()
        self.voxel_size = 25  
        self.threshold = 0.50  
        self.nth_point = 1  
        self.las = None  
        self.points = None  
        self.doc = ezdxf.new(setup=True)
        self.logger.info("Reprojection Manager initialized.")

        self.source = ctk.IntVar()
        self.target = ctk.IntVar()
        self.transformer = None

    def run(self):
        # Start a new thread so the GUI remains responsive
        thread = threading.Thread(target=self._run_process)
        thread.daemon = True  # This allows the thread to exit when the main program closes
        thread.start()

    def _run_process(self):
        
        self.start_time_beg = time.time()

        self.transformer = Transformer.from_crs(self.source.get(), self.target.get(), always_xy=True)
        
        # Read points from the DXF file
        self.logger.info(f"Reading points from DXF file: {self.basename.get()}")
        dxf_points, self.breaklines = self.read_points(self.path.get())

        # Reproject the points to the target EPSG code
        self.logger.info(f"Reprojecting points to EPSG:{self.target.get()}")

        reprojected_points = self.reproject_points(dxf_points)

        reproject_breaklines = self.reproject_breaklines(self.breaklines)


        # Extract breaklines from the DXF file
        #self.logger.info("Extracting breaklines...")
        #self.breaklines = self.extract_breaklines(reprojected_points, self.threshold)

        if not self.breaklines:
            self.logger.warning("No breaklines extracted.")
            return

        # Create a new DXF file with the reprojected points
        self.logger.info(f"Creating new DXF file with reprojected breaklines...")
        self.create_DXF(reproject_breaklines,  reprojected_points)
        print(f"✅ DXF file saved as {self.basename.get()}.dxf")

        self.end_time = time.time()
        self.elapsed_time = self.end_time - self.start_time_beg
        print(f"✅ Processing completed in {self.elapsed_time / 60:.2f} minutes.")
        self.logger.info(f"Processing completed in {self.elapsed_time / 60:.2f} minutes.")

    def read_points(self, file_path):
        if not ezdxf.is_dxf_file(file_path):
            print(f"❌ Skipping non-DXF file: {file_path}")
            return [], []

        doc = ezdxf.readfile(file_path)
        msp = doc.modelspace()

        all_points = []
        breaklines = []

        for entity in msp:
            if entity.dxftype() == "LINE":
                start_point = entity.dxf.start
                end_point = entity.dxf.end
                all_points.extend([start_point, end_point])
                breaklines.append([start_point, end_point])  # LINE = 2-point breakline

            elif entity.dxftype() == "LWPOLYLINE":
                poly_points = []
                for vertex in entity.get_points():
                    x, y = vertex[0], vertex[1]
                    point = (x, y, 0)  # Assume Z = 0 if missing
                    poly_points.append(point)
                    all_points.append(point)
                if len(poly_points) > 1:
                    breaklines.append(poly_points)  # Collect as breakline

            elif entity.dxftype() == "POLYLINE":
                poly_points = []
                for vertex in entity.vertices:
                    x, y, z = vertex.dxf.location
                    point = (x, y, z)
                    poly_points.append(point)
                    all_points.append(point)
                if len(poly_points) > 1:
                    breaklines.append(poly_points)

            elif entity.dxftype() == "POINT":
                x, y, z = entity.dxf.location
                point = (x, y, z)
                all_points.append(point)

        print(f"✅ Found {len(all_points)} total points.")
        print(f"📐 Found {len(breaklines)} breaklines.")
        return all_points, breaklines

    def reproject_points(self, points):

        reprojected_points = []

        for point in points:
            x, y, z = point
            lon, lat = self.transformer.transform(x, y) # PNEZD
            reprojected_points.append((lon, lat, z))

        return reprojected_points

    def reproject_breaklines(self, breaklines):
        reprojected_breaklines = []

        for line in breaklines:
            transformed_line = []
            for x, y, z in line:
                x_new, y_new = self.transformer.transform(x, y)
                transformed_line.append((x_new, y_new, z))  # Keep Z as-is
            reprojected_breaklines.append(transformed_line)

        return reprojected_breaklines

    def extract_breaklines(self, points, threshold):
        try:
            #three_d_points = [p if len(p) == 3 else (p[0], p[1], 0) for p in points]  # Assume Z = 0 if missing

            # Extract coordinates
            x_coords = [p[0] for p in points]
            y_coords = [p[1] for p in points]
            z_coords = [p[2] for p in points]

            coords = np.vstack((x_coords, y_coords, z_coords)).T
            self.logger.info(f"Shape of coordinates array: {coords.shape}")

            # Ensure there are enough points for triangulation
            if len(coords) < 3:
                self.logger.error("Not enough points for Delaunay triangulation!")
                return []

            # Build a Delaunay triangulation
            tri = Delaunay(coords[:, :2])
            self.logger.info(f"Triangulation completed. Number of simplices: {len(tri.simplices)}")

            # Calculate elevation gradients for each edge
            gradients = []
            for simplex in tri.simplices:
                p1, p2, p3 = coords[simplex]
                edges = [(p1, p2), (p2, p3), (p3, p1)]
                for p_start, p_end in edges:
                    dx = p_end[0] - p_start[0]
                    dy = p_end[1] - p_start[1]
                    dz = p_end[2] - p_start[2]
                    if (dx**2 + dy**2) > 1:
                        gradient = abs(dz / (dx**2 + dy**2)**0.5) if dx != 0 or dy != 0 else 0
                    gradients.append((p_start, p_end, gradient))
            self.logger.info(f"Calculated {len(gradients)} edge gradients.")

            # Filter edges with high gradients as breaklines and length greater than 1
            breaklines = []
            for p_start, p_end, gradient in gradients:
                if gradient > threshold and p_start is not None and p_end is not None:
                    if len(p_start) == 3 and len(p_end) == 3:  # Ensure 3D points
                        if np.linalg.norm(np.array(p_start) - np.array(p_end)) > 1:  # Check length
                            breaklines.append([p_start, p_end])

            # Deduplicate and format breaklines as lists of points
            formatted_breaklines = []
            for breakline in breaklines:
                valid_breakline = [(p[0], p[1], p[2]) for p in breakline if len(p) == 3]
                if len(valid_breakline) > 0:
                    formatted_breaklines.append(valid_breakline)

            self.logger.info(f"Extracted {len(formatted_breaklines)} 3D Breaklines.")
            return formatted_breaklines

        except Exception as e:
            print(f"Error: {e}")
            self.logger.error(f"Error: {e}")
            return []

    def create_DXF(self, breaklines, points):
        self.doc.header["$INSUNITS"] = 6  # US Survey Feet
        msp = self.doc.modelspace()

        # Track all breakline points to filter out duplicates later
        used_in_breaklines = set()

        for breakline in breaklines:
            points_3d = [(x, y, z) for x, y, z in breakline]
            msp.add_polyline3d(points_3d, dxfattribs={'layer': 'Breaklines'})
            for pt in points_3d:
                used_in_breaklines.add(tuple(pt))

        # Only add points that are not part of breaklines
        standalone_points = [pt for pt in points if tuple(pt) not in used_in_breaklines]

        for x, y, z in standalone_points:
            msp.add_point((x, y, z), dxfattribs={'layer': 'Points'})

        # Save the DXF file
        output_file = os.path.join(self.directory.get(), f"{self.basename.get()}_reprojected.dxf")
        self.doc.saveas(output_file)

        print(f"✅ DXF created: {output_file}")
        print(f"📐 Breaklines: {len(breaklines)}, Points: {len(standalone_points)}")

    def create_CSV(self, points):
        output_dir = os.path.join(self.directory.get(), "County") # Set the output directory to the same parent directory as the input file
        os.makedirs(output_dir, exist_ok=True) # Create the new directory if it doesn't exist 
        output_file = os.path.join(output_dir, f"{self.basename.get()}.csv")  # Set the output file path
        with open(output_file, 'w', newline='') as file:
            writer = csv.writer(file)
            for i, point in enumerate(points):
                writer.writerow([i+1] + list(point)) # Write the index and point coordinates to the CSV file as a row - i.e. [#, x, y, z] PNEZD
        self.logger.info(f"CSV file saved as {output_file}")    



