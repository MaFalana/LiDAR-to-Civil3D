# Mission Statement

I want to update and or repurpose my existing *LiDAR Surface Generator* so that it functions as a Web App instead of an exe that has to install all the python libraries used, wasting precious time for the user. The goal is to improve performance time and user experience. Source code can be found [here](/source/)

## How it Currently Works

Right now it works by taking a classified (ASPRS) point cloud or multiple clouds (las/laz) extracting the points and breaklines from the ground class and outputting those points and breaklines into a dxf in the same directory the point cloud was pulled from.

It also has a reprojection mode where it can reproject the points and breaklines in a dxf from state plane to county coordinates using EPSG codes.


## How I *Want* It To Work

- Option for the user to make a single DXF file from multiple point clouds

- Option to preview the points and breaklines in PNEZD

- Option to download the preview as a csv

- For users to select source and target coordinate reference systems EPSG codes from a combobox.

- Option to set the coordinate reference system of the DXF file

- Point Cloud(s) Preview?

- Workflow/progress indicators

- Output DXF file in Unitless or US Survey Feet

- Output options of CSV, DXF, or DWG (DXF and DWG should be based on this [template](/assets/17XXX.LiDAR-IN83EF.dwg))
