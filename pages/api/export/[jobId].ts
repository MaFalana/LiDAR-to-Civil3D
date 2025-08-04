import type { NextApiRequest, NextApiResponse } from 'next';

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse
) {
  if (req.method !== 'GET') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  const { jobId } = req.query;
  const { format = 'csv' } = req.query;

  if (!jobId) {
    return res.status(400).json({ error: 'Job ID is required' });
  }

  try {
    if (format === 'csv') {
      // Fetch real preview data from the processing service
      const processingApiUrl = process.env.PROCESSING_API_URL || 'http://localhost:8001';
      const response = await fetch(`${processingApiUrl}/preview/${jobId}`);
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        return res.status(response.status).json(errorData);
      }

      const data = await response.json();
      
      // Generate CSV content from real data
      const csvHeader = 'Point Number,Northing,Easting,Elevation,Description\n';
      const csvRows = data.points.map((point: any, index: number) => {
        const pointNumber = point.pointNumber || index + 1;
        const northing = point.northing || point.y || point[1];
        const easting = point.easting || point.x || point[0];
        const elevation = point.elevation || point.z || point[2];
        const description = point.description || 'Ground Point';
        
        return `${pointNumber},${northing},${easting},${elevation},"${description}"`;
      }).join('\n');
      
      const csvContent = csvHeader + csvRows;

      res.setHeader('Content-Type', 'text/csv');
      res.setHeader('Content-Disposition', `attachment; filename="pnezd_${jobId}.csv"`);
      return res.status(200).send(csvContent);
    }

    // For other formats (dxf, dwg), proxy to the processing service download endpoint
    const processingApiUrl = process.env.PROCESSING_API_URL || 'http://localhost:8001';
    const response = await fetch(`${processingApiUrl}/download/${jobId}/${format}`);
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return res.status(response.status).json(errorData);
    }

    // Stream the file response
    const contentType = response.headers.get('content-type') || 'application/octet-stream';
    const contentDisposition = response.headers.get('content-disposition') || `attachment; filename="output_${jobId}.${format}"`;
    
    res.setHeader('Content-Type', contentType);
    res.setHeader('Content-Disposition', contentDisposition);
    
    const buffer = await response.arrayBuffer();
    return res.status(200).send(Buffer.from(buffer));

  } catch (error) {
    console.error('Error exporting data:', error);
    return res.status(500).json({ error: 'Failed to export data' });
  }
}