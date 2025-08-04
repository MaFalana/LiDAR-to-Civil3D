# LiDAR Processing Service

Heavy computation service for processing LiDAR point clouds. This service handles the actual LiDAR processing that's too intensive for Vercel's serverless functions.

## Features

- **LiDAR Processing**: Ground point extraction, voxel downsampling, breakline extraction
- **Multiple Formats**: DXF, CSV, DWG output support
- **Coordinate Transformation**: EPSG code-based reprojection
- **Background Processing**: Async processing with status tracking
- **File Storage**: Local file storage with cleanup capabilities
- **Preview Generation**: PNEZD point data for frontend preview

## Architecture

```
Frontend (Vercel) → Processing Service (Docker) → Output Files
                                ↓
                           Preview Data (JSON)
```

## Setup

### Development
```bash
cd processing-service
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Production (Docker)
```bash
cd processing-service
docker-compose up -d
```

## API Endpoints

- `POST /process` - Start processing job
- `GET /status/{job_id}` - Get job status
- `GET /preview/{job_id}` - Get PNEZD preview data
- `GET /download/{job_id}/{format}` - Download output files
- `POST /upload/{job_id}` - Upload LiDAR files

## Processing Flow

1. **Upload**: LAS/LAZ files uploaded to service
2. **Queue**: Job queued for background processing
3. **Process**: 
   - Ground point extraction (ASPRS classification 2)
   - Voxel downsampling (25/50 ft grid)
   - Delaunay triangulation for breaklines
   - Output generation (DXF/CSV/DWG)
4. **Preview**: PNEZD data generated for frontend
5. **Download**: Processed files available for download

## Configuration

Environment variables:
- `LOG_LEVEL`: Logging level (INFO, DEBUG, etc.)
- `DATA_PATH`: Base path for file storage
- `MAX_FILE_SIZE`: Maximum upload file size
- `CLEANUP_INTERVAL`: File cleanup interval

## Deployment Options

### AWS Lambda (Large Memory)
- Use serverless framework
- Increase memory to 3008MB
- Set timeout to 15 minutes
- Use S3 for file storage

### Google Cloud Run
- Build container image
- Deploy with 4GB memory
- Set timeout to 60 minutes
- Use Cloud Storage for files

### DigitalOcean Droplet
- Deploy with docker-compose
- Use block storage for data
- Set up reverse proxy with nginx
- Configure SSL with Let's Encrypt

### Railway/Render
- Connect GitHub repo
- Auto-deploy on push
- Use persistent volumes
- Scale based on demand

## Performance

- **Small files** (< 10MB): ~30 seconds
- **Medium files** (10-100MB): 1-5 minutes  
- **Large files** (100MB+): 5-15 minutes
- **Multiple files**: Scales linearly

## Monitoring

The service provides:
- Health check endpoint (`/`)
- Job status tracking
- Storage usage statistics
- Processing time metrics
- Error logging and reporting