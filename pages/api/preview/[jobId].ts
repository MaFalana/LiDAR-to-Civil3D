import type { NextApiRequest, NextApiResponse } from 'next';

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse
) {
  if (req.method !== 'GET') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  const { jobId, limit } = req.query;

  if (!jobId) {
    return res.status(400).json({ error: 'Job ID is required' });
  }

  try {
    // Proxy the request to the processing service
    const processingApiUrl = process.env.PROCESSING_API_URL || 'http://localhost:8001';
    const url = new URL(`${processingApiUrl}/preview/${jobId}`);
    
    if (limit) {
      url.searchParams.append('limit', limit as string);
    }

    const response = await fetch(url.toString());
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return res.status(response.status).json(errorData);
    }

    const data = await response.json();
    
    // Transform the data to match the expected format if needed
    const transformedData = {
      points: data.points.map((point: any, index: number) => ({
        pointNumber: point.pointNumber || index + 1,
        northing: point.northing || point.y || point[1],
        easting: point.easting || point.x || point[0],
        elevation: point.elevation || point.z || point[2],
        description: point.description || 'Ground Point'
      })),
      totalPoints: data.total_points || data.totalPoints || data.points.length,
      originalPoints: data.original_points,
      bounds: data.bounds,
      jobId: data.job_id || jobId
    };

    return res.status(200).json(transformedData);
  } catch (error) {
    console.error('Error fetching preview data:', error);
    return res.status(500).json({ error: 'Failed to fetch preview data' });
  }
}