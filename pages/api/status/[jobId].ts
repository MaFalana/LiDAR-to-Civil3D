import type { NextApiRequest, NextApiResponse } from 'next';

// Mock job status for demonstration
const mockJobStatus = {
  'demo-123': {
    status: 'processing',
    progress: 45,
    message: 'Extracting ground points...',
    currentFile: 'site_survey.las',
    totalFiles: 3,
    currentFileIndex: 1
  }
};

export default function handler(
  req: NextApiRequest,
  res: NextApiResponse
) {
  const { jobId } = req.query;

  if (req.method === 'GET') {
    // Regular status check
    const status = mockJobStatus[jobId as string] || {
      status: 'not_found',
      progress: 0,
      message: 'Job not found'
    };

    return res.status(200).json(status);
  }

  if (req.method === 'POST' && req.headers.accept === 'text/event-stream') {
    // Server-Sent Events for real-time updates
    res.writeHead(200, {
      'Content-Type': 'text/event-stream',
      'Cache-Control': 'no-cache',
      'Connection': 'keep-alive',
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Headers': 'Cache-Control'
    });

    // Send initial status
    const initialStatus = mockJobStatus[jobId as string] || {
      status: 'processing',
      progress: 0,
      message: 'Starting processing...'
    };

    res.write(`data: ${JSON.stringify(initialStatus)}\n\n`);

    // Simulate real-time updates
    let progress = initialStatus.progress;
    const interval = setInterval(() => {
      progress += Math.random() * 10;
      
      if (progress >= 100) {
        const finalStatus = {
          status: 'completed',
          progress: 100,
          message: 'Processing completed successfully!',
          currentFile: null,
          totalFiles: 3,
          currentFileIndex: 3
        };
        
        res.write(`data: ${JSON.stringify(finalStatus)}\n\n`);
        clearInterval(interval);
        res.end();
        return;
      }

      const stages = [
        { threshold: 20, message: 'Loading LiDAR files...' },
        { threshold: 40, message: 'Extracting ground points...' },
        { threshold: 60, message: 'Computing triangulation...' },
        { threshold: 80, message: 'Extracting breaklines...' },
        { threshold: 95, message: 'Generating outputs...' }
      ];

      let currentMessage = 'Processing...';
      for (const stage of stages) {
        if (progress >= stage.threshold) {
          currentMessage = stage.message;
        }
      }

      const status = {
        status: 'processing',
        progress: Math.min(Math.round(progress), 99),
        message: currentMessage,
        currentFile: progress < 60 ? 'site_survey.las' : 'boundary_topo.las',
        totalFiles: 3,
        currentFileIndex: progress < 30 ? 1 : progress < 70 ? 2 : 3
      };

      res.write(`data: ${JSON.stringify(status)}\n\n`);
    }, 1000);

    // Clean up on client disconnect
    req.on('close', () => {
      clearInterval(interval);
    });

    return;
  }

  res.status(405).json({ error: 'Method not allowed' });
}