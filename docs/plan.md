# LiDAR-to-Civil3D Web App Migration Plan

## Current Architecture Analysis
The existing desktop application uses:
- **Frontend**: CustomTkinter (Python GUI)
- **Core Processing**: 
  - laspy (LAS/LAZ reading)
  - numpy/scipy (point processing, Delaunay triangulation)
  - open3d (voxel downsampling)
  - ezdxf (DXF creation)
  - pyproj (coordinate reprojection)
- **Features**:
  - Ground point extraction (ASPRS classification 2)
  - Breakline extraction via gradient analysis
  - Voxel-based downsampling (25/50 ft grid)
  - DXF output with points/breaklines layers
  - Coordinate reprojection between EPSG codes

## Proposed Web Architecture

### Backend (Python/FastAPI)
- **API Framework**: FastAPI for async processing
- **File Handling**: Multipart uploads with streaming for large LAS/LAZ files
- **Processing**: Keep existing core libraries (laspy, numpy, scipy, open3d, ezdxf)
- **Background Jobs**: Celery/Redis for long-running LiDAR processing
- **WebSocket**: Real-time progress updates

### Frontend (React)
- **UI Framework**: React with TypeScript
- **State Management**: Context API or Zustand
- **File Upload**: React Dropzone with chunked uploads
- **3D Visualization**: Three.js or Potree for point cloud preview
- **UI Components**: Custom components matching HWC brand
- **CRS Selection**: Searchable dropdown using Indiana CRS API

## Implementation Steps

### Phase 1: Backend Foundation
1. Set up FastAPI project structure
2. Create file upload endpoints with validation
3. Port Surface_Manager core logic to async handlers
4. Implement WebSocket for progress tracking
5. Add endpoints for:
   - File upload (single/multiple)
   - Processing status
   - PNEZD preview data
   - CSV/DXF/DWG download
   - CRS list fetching

### Phase 2: Frontend Development
1. Initialize React project with TypeScript
2. Create layout with HWC branding
3. Build components:
   - File upload area with drag-drop
   - Processing workflow stepper
   - CRS selection dropdowns
   - PNEZD data table with export
   - 3D point cloud viewer
   - Progress indicators
4. Integrate with backend APIs

### Phase 3: Enhanced Features
1. Multi-file DXF generation
2. DWG template integration
3. Point cloud preview with Three.js
4. Advanced progress tracking
5. Error handling and recovery

### Phase 4: Testing & Deployment
1. Unit tests for processing logic
2. Integration tests for API endpoints
3. E2E tests for critical workflows
4. Docker containerization
5. Deployment configuration

## Key Improvements Over Desktop Version
- No installation required
- Concurrent multi-file processing
- Real-time progress updates
- Preview before download
- Better error handling
- Scalable architecture

Would you like me to proceed with Phase 1 and start setting up the backend structure?