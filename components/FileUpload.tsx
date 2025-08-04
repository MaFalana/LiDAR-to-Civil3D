import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'

interface FileUploadProps {
  onFilesSelected: (files: File[]) => void
  multiple?: boolean
}

export default function FileUpload({ onFilesSelected, multiple = true }: FileUploadProps) {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const lasFiles = acceptedFiles.filter(file => 
      file.name.endsWith('.las') || file.name.endsWith('.laz')
    )
    
    if (lasFiles.length !== acceptedFiles.length) {
      alert('Only LAS/LAZ files are accepted')
    }
    
    setSelectedFiles(lasFiles)
    onFilesSelected(lasFiles)
  }, [onFilesSelected])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/las': ['.las', '.laz']
    },
    multiple
  })

  const removeFile = (index: number) => {
    const newFiles = selectedFiles.filter((_, i) => i !== index)
    setSelectedFiles(newFiles)
    onFilesSelected(newFiles)
  }

  return (
    <div className="space-y-4">
      <div
        {...getRootProps()}
        className={`relative overflow-hidden border-3 border-dashed rounded-3xl p-12 text-center cursor-pointer transition-all duration-300 group
          ${isDragActive ? 'border-hwc-red bg-gradient-to-br from-red-50 to-red-100 scale-105' : 'border-gray-300 bg-gradient-to-br from-gray-50 to-white hover:border-hwc-red hover:shadow-xl'}`}
      >
        <input {...getInputProps()} />
        <div className="absolute inset-0 bg-gradient-to-br from-hwc-red/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
        
        <div className="relative">
          <div className="mx-auto h-16 w-16 bg-gradient-to-br from-hwc-red to-red-600 rounded-2xl flex items-center justify-center mb-6 shadow-lg group-hover:scale-110 transition-transform duration-300">
            <svg className="h-8 w-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
          </div>
          
          {isDragActive ? (
            <div>
              <p className="text-xl font-semibold text-hwc-red">Drop your files here!</p>
              <p className="text-sm text-gray-500 mt-2">Release to upload</p>
            </div>
          ) : (
            <div>
              <p className="text-xl font-semibold text-gray-700">Drag & drop LAS/LAZ files</p>
              <p className="text-sm text-gray-500 mt-2">or click to browse your computer</p>
              <button className="mt-4 px-6 py-2 bg-hwc-red text-white rounded-xl font-medium hover:bg-red-600 transition-colors">
                Select Files
              </button>
            </div>
          )}
        </div>
      </div>

      {selectedFiles.length > 0 && (
        <div className="space-y-3">
          <h3 className="font-semibold text-lg flex items-center gap-2">
            <span className="h-6 w-6 bg-green-500 text-white rounded-full text-xs flex items-center justify-center">{selectedFiles.length}</span>
            Selected Files
          </h3>
          <div className="space-y-2">
            {selectedFiles.map((file, index) => (
              <div key={index} className="flex items-center justify-between bg-gradient-to-r from-gray-50 to-white p-4 rounded-xl border border-gray-200 hover:shadow-md transition-shadow">
                <div className="flex items-center gap-3">
                  <div className="h-10 w-10 bg-gradient-to-br from-hwc-red to-red-600 rounded-lg flex items-center justify-center">
                    <svg className="h-5 w-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </div>
                  <div>
                    <p className="font-medium text-gray-700">{file.name}</p>
                    <p className="text-xs text-gray-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                  </div>
                </div>
                <button
                  onClick={() => removeFile(index)}
                  className="h-8 w-8 bg-red-100 hover:bg-red-200 text-hwc-red rounded-lg flex items-center justify-center transition-colors"
                >
                  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}