import { useEffect, useState } from 'react'
import { useRealtimeStatus, createStatusPoller, JobStatus } from '@/lib/realtime'
import ProgressIndicator from './ProgressIndicator'

interface RealtimeProgressProps {
  jobId: string | null
  onStatusChange?: (status: JobStatus) => void
  onComplete?: (status: JobStatus) => void
}

export default function RealtimeProgress({ 
  jobId, 
  onStatusChange, 
  onComplete 
}: RealtimeProgressProps) {
  const [status, setStatus] = useState<JobStatus | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  const [connectionMethod, setConnectionMethod] = useState<'sse' | 'polling'>('sse')

  useEffect(() => {
    if (!jobId) return

    let poller: ReturnType<typeof createStatusPoller> | null = null
    let eventSource: EventSource | null = null

    const handleStatusUpdate = (newStatus: JobStatus) => {
      setStatus(newStatus)
      onStatusChange?.(newStatus)

      if (newStatus.status === 'completed' || newStatus.status === 'failed') {
        setIsConnected(false)
        onComplete?.(newStatus)
      }
    }

    // Try Server-Sent Events first
    const trySSE = () => {
      try {
        eventSource = new EventSource(`/api/status/${jobId}`)
        setConnectionMethod('sse')
        setIsConnected(true)

        eventSource.onmessage = (event) => {
          try {
            const newStatus: JobStatus = JSON.parse(event.data)
            handleStatusUpdate(newStatus)
          } catch (error) {
            console.error('Error parsing SSE data:', error)
          }
        }

        eventSource.onerror = () => {
          console.warn('SSE failed, falling back to polling')
          eventSource?.close()
          fallbackToPolling()
        }

        // Test SSE connection
        setTimeout(() => {
          if (eventSource?.readyState === EventSource.CLOSED) {
            fallbackToPolling()
          }
        }, 5000)

      } catch (error) {
        console.warn('SSE not supported, using polling')
        fallbackToPolling()
      }
    }

    const fallbackToPolling = () => {
      if (eventSource) {
        eventSource.close()
        eventSource = null
      }

      setConnectionMethod('polling')
      setIsConnected(true)
      
      poller = createStatusPoller(jobId, handleStatusUpdate)
      poller.start()
    }

    // Start with SSE
    trySSE()

    // Cleanup
    return () => {
      setIsConnected(false)
      eventSource?.close()
      poller?.stop()
    }
  }, [jobId, onStatusChange, onComplete])

  if (!jobId || !status) {
    return null
  }

  const steps = [
    { 
      id: 'upload', 
      name: 'Upload', 
      status: 'completed' as const
    },
    { 
      id: 'configure', 
      name: 'Configure', 
      status: 'completed' as const
    },
    { 
      id: 'process', 
      name: 'Process', 
      status: status.status === 'completed' ? 'completed' as const : 
              status.status === 'failed' ? 'error' as const :
              status.status === 'processing' ? 'active' as const : 'pending' as const
    },
    { 
      id: 'download', 
      name: 'Download', 
      status: status.status === 'completed' ? 'completed' as const : 'pending' as const
    }
  ]

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <div className={`h-12 w-12 rounded-xl flex items-center justify-center ${
            status.status === 'completed' ? 'bg-gradient-to-br from-green-500 to-green-600' :
            status.status === 'failed' ? 'bg-gradient-to-br from-red-500 to-red-600' :
            'bg-gradient-to-br from-blue-500 to-blue-600'
          }`}>
            {status.status === 'completed' ? (
              <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            ) : status.status === 'failed' ? (
              <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            ) : (
              <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            )}
          </div>
          <div>
            <h3 className="text-2xl font-bold text-gray-800">
              {status.status === 'completed' ? 'Processing Complete!' :
               status.status === 'failed' ? 'Processing Failed' :
               'Processing Your LiDAR Data'}
            </h3>
            <div className="flex items-center gap-2 text-gray-600">
              <span>{status.message}</span>
              {isConnected && status.status === 'processing' && (
                <div className="flex items-center gap-1">
                  <div className={`h-2 w-2 rounded-full ${
                    connectionMethod === 'sse' ? 'bg-green-500' : 'bg-blue-500'
                  } animate-pulse`} />
                  <span className="text-xs">
                    {connectionMethod === 'sse' ? 'Live' : 'Polling'}
                  </span>
                </div>
              )}
            </div>
          </div>
        </div>

        {status.currentFile && (
          <div className="text-right text-sm text-gray-500">
            <div>File {status.currentFileIndex} of {status.totalFiles}</div>
            <div className="font-mono text-xs">{status.currentFile}</div>
          </div>
        )}
      </div>

      <ProgressIndicator 
        steps={steps}
        currentStep={status.status === 'processing' ? 'process' : undefined}
        progress={status.progress}
      />

      {status.status === 'failed' && status.error && (
        <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-xl">
          <div className="flex items-start gap-3">
            <svg className="h-5 w-5 text-red-500 mt-0.5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div>
              <p className="font-medium text-red-900">Processing Error</p>
              <p className="text-sm text-red-700 mt-1">{status.error}</p>
            </div>
          </div>
        </div>
      )}

      {status.status === 'completed' && (
        <div className="mt-6 p-4 bg-green-50 border border-green-200 rounded-xl">
          <div className="flex items-center gap-3">
            <svg className="h-5 w-5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            <div>
              <p className="font-medium text-green-900">Ready for Download</p>
              <p className="text-sm text-green-700">Your processed LiDAR data is ready to preview and download.</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}