export interface JobStatus {
  status: 'queued' | 'processing' | 'completed' | 'failed'
  progress: number
  message: string
  currentFile?: string
  totalFiles?: number
  currentFileIndex?: number
  error?: string
}

export class RealtimeStatusUpdater {
  private websocket: WebSocket | null = null
  private callbacks: Set<(status: JobStatus) => void> = new Set()

  constructor(private jobId: string) {}

  subscribe(callback: (status: JobStatus) => void) {
    this.callbacks.add(callback)
    
    if (!this.websocket) {
      this.connect()
    }
    
    return () => {
      this.callbacks.delete(callback)
      if (this.callbacks.size === 0) {
        this.disconnect()
      }
    }
  }

  private connect() {
    try {
      // Use WebSocket for real-time updates
      const wsUrl = `${process.env.NEXT_PUBLIC_PROCESSING_API_URL?.replace('http', 'ws')}/ws/${this.jobId}`
      this.websocket = new WebSocket(wsUrl)

      this.websocket.onopen = () => {
        console.log('WebSocket connected for job', this.jobId)
      }

      this.websocket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          
          // Check if it's a status update or echo message
          if (data.job_id && data.status) {
            const status: JobStatus = data
            this.callbacks.forEach(callback => callback(status))
            
            // Auto-disconnect when job is complete
            if (status.status === 'completed' || status.status === 'failed') {
              this.disconnect()
            }
          }
        } catch (error) {
          console.error('Error parsing WebSocket data:', error)
        }
      }

      this.websocket.onerror = (error) => {
        console.error('WebSocket error:', error)
        this.fallbackToPolling()
      }

      this.websocket.onclose = () => {
        console.log('WebSocket closed for job', this.jobId)
        if (this.callbacks.size > 0) {
          this.fallbackToPolling()
        }
      }
    } catch (error) {
      console.error('Failed to create WebSocket:', error)
      this.fallbackToPolling()
    }
  }

  private disconnect() {
    if (this.websocket) {
      this.websocket.close()
      this.websocket = null
    }
  }

  private fallbackToPolling() {
    console.log('Falling back to polling for job', this.jobId)
    this.disconnect()
    this.startPolling()
  }

  // Fallback polling method
  async startPolling(interval: number = 2000) {
    const poll = async () => {
      try {
        const response = await fetch(`${process.env.NEXT_PUBLIC_PROCESSING_API_URL}/status/${this.jobId}`)
        if (response.ok) {
          const status: JobStatus = await response.json()
          this.callbacks.forEach(callback => callback(status))
          
          if (status.status === 'completed' || status.status === 'failed') {
            return // Stop polling
          }
        }
      } catch (error) {
        console.error('Polling error:', error)
      }
      
      if (this.callbacks.size > 0) {
        setTimeout(poll, interval)
      }
    }
    
    poll()
  }
}

// React hook for real-time status updates
import { useState, useEffect } from 'react'

export function useRealtimeStatus(jobId: string | null) {
  const [status, setStatus] = useState<JobStatus | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  
  useEffect(() => {
    if (!jobId) return
    
    const updater = new RealtimeStatusUpdater(jobId)
    setIsConnected(true)
    
    const unsubscribe = updater.subscribe((newStatus) => {
      setStatus(newStatus)
      
      if (newStatus.status === 'completed' || newStatus.status === 'failed') {
        setIsConnected(false)
      }
    })
    
    return () => {
      unsubscribe()
      setIsConnected(false)
    }
  }, [jobId])
  
  return { status, isConnected }
}

// Server-sent events are not widely supported in all scenarios,
// so we provide a polling fallback
export function createStatusPoller(jobId: string, onUpdate: (status: JobStatus) => void) {
  let intervalId: NodeJS.Timeout | null = null
  let isPolling = false

  const start = () => {
    if (isPolling) return

    isPolling = true
    
    const poll = async () => {
      try {
        const response = await fetch(`${process.env.NEXT_PUBLIC_PROCESSING_API_URL}/status/${jobId}`)
        if (response.ok) {
          const status: JobStatus = await response.json()
          onUpdate(status)
          
          if (status.status === 'completed' || status.status === 'failed') {
            stop()
            return
          }
        }
      } catch (error) {
        console.error('Status polling error:', error)
      }
    }

    // Poll immediately, then every 2 seconds
    poll()
    intervalId = setInterval(poll, 2000)
  }

  const stop = () => {
    isPolling = false
    if (intervalId) {
      clearInterval(intervalId)
      intervalId = null
    }
  }

  return { start, stop, isPolling: () => isPolling }
}