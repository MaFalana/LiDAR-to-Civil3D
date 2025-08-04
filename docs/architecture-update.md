# Updated Architecture for Vercel Deployment

## Overview
Since we're deploying on Vercel, I've restructured the project to use Next.js, which provides:
- Built-in API routes for serverless functions
- Optimized React framework
- Easy Vercel deployment

## Structure
```
LiDAR-to-Civil3D/
├── pages/           # Next.js pages (React components)
├── api/             # Serverless API endpoints
├── components/      # React components
├── lib/             # Shared utilities
├── styles/          # CSS/Tailwind styles
├── public/          # Static assets
└── processing/      # Python processing service (separate deployment)
```

## Two-Part Architecture

### 1. Vercel App (Next.js + React)
- User interface
- File upload handling
- API routes for:
  - CRS data fetching
  - Job status checking
  - File downloads
- Real-time updates via polling or SSE

### 2. Processing Service (Python)
The heavy LiDAR processing needs a separate service because:
- Vercel functions have a 10-second timeout (too short for LiDAR processing)
- Large file processing needs more memory
- Python dependencies (laspy, open3d) are too large for serverless

Options for the processing service:
1. **AWS Lambda** with larger timeouts
2. **Google Cloud Run** for containerized processing
3. **Dedicated server** (DigitalOcean, Linode, etc.)
4. **AWS EC2 Spot Instances** for cost-effective processing

## Next Steps
1. Complete the Next.js frontend with all UI components
2. Create a separate Python processing service
3. Use S3 or similar for file storage between services
4. Implement job queue (Redis/SQS) for processing tasks