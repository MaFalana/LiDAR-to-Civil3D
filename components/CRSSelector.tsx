import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'

interface CRS {
  name: string
  unit: string
  proj4: string
  EPSG: number
}

interface CRSSelectorProps {
  label: string
  value: number | null
  onChange: (epsg: number) => void
}

export default function CRSSelector({ label, value, onChange }: CRSSelectorProps) {
  const [searchTerm, setSearchTerm] = useState('')
  const [isOpen, setIsOpen] = useState(false)

  const { data: crsList = [], isLoading } = useQuery<CRS[]>({
    queryKey: ['crs'],
    queryFn: async () => {
      const response = await fetch('/api/crs')
      if (!response.ok) throw new Error('Failed to fetch CRS data')
      return response.json()
    },
  })

  const filteredCRS = crsList.filter(crs =>
    crs.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    crs.EPSG.toString().includes(searchTerm)
  )

  const selectedCRS = crsList.find(crs => crs.EPSG === value)

  return (
    <div className="relative">
      <label className="block text-sm font-semibold text-gray-700 mb-3">{label}</label>
      
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="w-full text-left bg-gradient-to-r from-gray-50 to-white border border-gray-200 rounded-xl px-5 py-4 focus:outline-none focus:ring-2 focus:ring-hwc-red hover:shadow-lg transition-all duration-200"
      >
        {selectedCRS ? (
          <div>
            <div className="font-semibold text-gray-800">{selectedCRS.name}</div>
            <div className="text-sm text-gray-500 mt-1">EPSG:{selectedCRS.EPSG} • {selectedCRS.unit}</div>
          </div>
        ) : (
          <span className="text-gray-400">Select coordinate system...</span>
        )}
        <svg className={`absolute right-4 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-500 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
        </svg>
      </button>

      {isOpen && (
        <div className="absolute z-10 mt-2 w-full bg-white border border-gray-200 rounded-xl shadow-2xl overflow-hidden">
          <div className="p-3 border-b border-gray-100">
            <div className="relative">
              <input
                type="text"
                placeholder="Search by name or EPSG code..."
                className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-hwc-red bg-gray-50"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
              <svg className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
          </div>
          
          <div className="max-h-64 overflow-y-auto">
            {isLoading ? (
              <div className="p-8 text-center">
                <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-hwc-red border-r-transparent"></div>
                <p className="mt-2 text-gray-500">Loading coordinate systems...</p>
              </div>
            ) : filteredCRS.length === 0 ? (
              <div className="p-8 text-center text-gray-500">
                <svg className="mx-auto h-12 w-12 text-gray-300 mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                No results found
              </div>
            ) : (
              filteredCRS.map(crs => (
                <button
                  key={crs.EPSG}
                  type="button"
                  onClick={() => {
                    onChange(crs.EPSG)
                    setIsOpen(false)
                    setSearchTerm('')
                  }}
                  className="w-full text-left px-4 py-4 hover:bg-gradient-to-r hover:from-hwc-red/5 hover:to-transparent border-b border-gray-50 transition-colors duration-150"
                >
                  <div className="font-medium text-gray-800">{crs.name}</div>
                  <div className="text-sm text-gray-500 mt-1">EPSG:{crs.EPSG} • {crs.unit}</div>
                </button>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  )
}