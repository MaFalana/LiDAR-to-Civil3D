import { useState } from 'react'
import Layout from '@/components/Layout'
import FileUpload from '@/components/FileUpload'
import ProcessingOptions from '@/components/ProcessingOptions'
import ProgressIndicator from '@/components/ProgressIndicator'
import PNEZDPreview from '@/components/PNEZDPreview'
import RealtimeProgress from '@/components/RealtimeProgress'
import { JobStatus } from '@/lib/realtime'

export default function Home() {
  const [files, setFiles] = useState<File[]>([])
  const [processingOptions, setProcessingOptions] = useState({
    gridSpacing: 25,
    sourceCRS: null,
    targetCRS: null,
    outputFormats: ['dxf'],
    outputUnits: 'unitless',
    combineToDXF: false
  })
  const [isProcessing, setIsProcessing] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const [previewData, setPreviewData] = useState<any>(null)
  const [showPreview, setShowPreview] = useState(false)
  const [currentStatus, setCurrentStatus] = useState<JobStatus | null>(null)

  const steps = [
    { id: 'upload', name: 'Upload', status: files.length > 0 ? 'completed' : 'active' },
    { id: 'configure', name: 'Configure', status: 'pending' },
    { id: 'process', name: 'Process', status: 'pending' },
    { id: 'download', name: 'Download', status: 'pending' }
  ] as const

  const handleStartProcessing = async () => {
    if (files.length === 0) {
      alert('Please select at least one file')
      return
    }

    setIsProcessing(true)
    setShowPreview(false)
    setPreviewData(null)
    
    try {
      // Start processing job
      const response = await fetch(`${process.env.NEXT_PUBLIC_PROCESSING_API_URL}/process`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          grid_spacing: processingOptions.gridSpacing,
          source_crs: processingOptions.sourceCRS,
          target_crs: processingOptions.targetCRS,
          output_formats: processingOptions.outputFormats,
          output_units: processingOptions.outputUnits,
          combine_to_dxf: processingOptions.combineToDXF
        })
      })
      
      if (!response.ok) {
        throw new Error('Failed to start processing')
      }
      
      const jobData = await response.json()
      setJobId(jobData.job_id)
      
      // Upload files to processing service
      const formData = new FormData()
      files.forEach(file => {
        formData.append('files', file)
      })
      
      const uploadResponse = await fetch(`${process.env.NEXT_PUBLIC_PROCESSING_API_URL}/upload/${jobData.job_id}`, {
        method: 'POST',
        body: formData
      })
      
      if (!uploadResponse.ok) {
        throw new Error('Failed to upload files')
      }
      
    } catch (error) {
      console.error('Error:', error)
      alert('An error occurred during processing')
      setIsProcessing(false)
    }
  }

  const handleStatusChange = (status: JobStatus) => {
    setCurrentStatus(status)
  }

  const handleProcessingComplete = async (status: JobStatus) => {
    setIsProcessing(false)
    
    if (status.status === 'completed' && jobId) {
      try {
        // Load preview data when processing completes
        const previewResponse = await fetch(`/api/preview/${jobId}`)
        if (previewResponse.ok) {
          const previewData = await previewResponse.json()
          setPreviewData(previewData)
          setShowPreview(true)
        }
      } catch (error) {
        console.error('Preview error:', error)
      }
    }
  }

  const handleExportCSV = async () => {
    if (!jobId) return
    
    try {
      const response = await fetch(`/api/export/${jobId}?format=csv`)
      if (response.ok) {
        const blob = await response.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `pnezd_preview_${jobId}.csv`
        document.body.appendChild(a)
        a.click()
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      }
    } catch (error) {
      console.error('Export error:', error)
      alert('Failed to export CSV')
    }
  }

  return (
    <Layout>
      <div className="max-w-6xl mx-auto">
        <div className="text-center mb-12">
          <div className="inline-block">
            <h2 className="text-4xl font-bold mb-3 bg-gradient-to-r from-hwc-red to-red-600 bg-clip-text text-transparent">
              LiDAR Surface Generator
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Transform your LiDAR point clouds into Civil3D-ready surfaces with professional precision
            </p>
          </div>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          <div className="card group hover:scale-[1.02] transition-transform duration-300">
            <div className="flex items-center gap-3 mb-6">
              <div className="h-12 w-12 bg-gradient-to-br from-hwc-red to-red-600 rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-lg">
                1
              </div>
              <h3 className="text-2xl font-bold text-gray-800">Select Point Cloud Files</h3>
            </div>
            <FileUpload onFilesSelected={setFiles} />
          </div>

          <div className="card group hover:scale-[1.02] transition-transform duration-300">
            <div className="flex items-center gap-3 mb-6">
              <div className="h-12 w-12 bg-gradient-to-br from-hwc-red to-red-600 rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-lg">
                2
              </div>
              <h3 className="text-2xl font-bold text-gray-800">Configure Processing</h3>
            </div>
            <ProcessingOptions 
              options={processingOptions} 
              onChange={setProcessingOptions} 
            />
          </div>
        </div>

        {files.length > 0 && (
          <div className="mt-12 text-center">
            <div className="inline-block">
              <button
                onClick={handleStartProcessing}
                disabled={isProcessing}
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed group relative overflow-hidden"
              >
                <span className="relative z-10 flex items-center gap-3">
                  {isProcessing ? (
                    <>
                      <div className="h-5 w-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      Processing...
                    </>
                  ) : (
                    <>
                      <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                      </svg>
                      Generate Surface
                    </>
                  )}
                </span>
                {!isProcessing && (
                  <div className="absolute inset-0 bg-gradient-to-r from-red-600 to-red-700 transform scale-x-0 group-hover:scale-x-100 transition-transform duration-300 origin-left" />
                )}
              </button>
              {!isProcessing && (
                <p className="text-sm text-gray-500 mt-3">
                  Ready to process {files.length} file{files.length > 1 ? 's' : ''}
                </p>
              )}
            </div>
          </div>
        )}

        {jobId && (isProcessing || currentStatus) && (
          <div className="mt-12">
            <RealtimeProgress 
              jobId={jobId}
              onStatusChange={handleStatusChange}
              onComplete={handleProcessingComplete}
            />
          </div>
        )}

        {showPreview && previewData && (
          <div className="mt-12">
            <PNEZDPreview 
              points={previewData.points}
              totalPoints={previewData.total_points}
              originalPoints={previewData.original_points}
              onExportCSV={handleExportCSV}
            />
          </div>
        )}
      </div>
    </Layout>
  )
}