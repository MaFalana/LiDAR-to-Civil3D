interface PNEZDPoint {
  pointNumber: number
  northing: number
  easting: number
  elevation: number
  description: string
}

interface PNEZDPreviewProps {
  points: PNEZDPoint[]
  totalPoints?: number
  originalPoints?: number
  isLoading?: boolean
  onExportCSV?: () => void
}

export default function PNEZDPreview({ points, totalPoints, originalPoints, isLoading = false, onExportCSV }: PNEZDPreviewProps) {
  if (isLoading) {
    return (
      <div className="card">
        <div className="flex items-center gap-4 mb-6">
          <div className="h-12 w-12 bg-gradient-to-br from-green-500 to-green-600 rounded-xl flex items-center justify-center animate-pulse">
            <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <div>
            <h3 className="text-2xl font-bold text-gray-800">Generating Preview...</h3>
            <p className="text-gray-600">Processing point data</p>
          </div>
        </div>
        <div className="animate-pulse space-y-3">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-12 bg-gray-200 rounded-xl"></div>
          ))}
        </div>
      </div>
    )
  }

  if (!points || points.length === 0) {
    return (
      <div className="card text-center py-12">
        <div className="mx-auto h-16 w-16 bg-gray-200 rounded-2xl flex items-center justify-center mb-4">
          <svg className="h-8 w-8 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        </div>
        <h3 className="text-lg font-semibold text-gray-700 mb-2">No Preview Available</h3>
        <p className="text-gray-500">Process your LiDAR files to see the PNEZD point data</p>
      </div>
    )
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <div className="h-12 w-12 bg-gradient-to-br from-green-500 to-green-600 rounded-xl flex items-center justify-center">
            <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <div>
            <h3 className="text-2xl font-bold text-gray-800">PNEZD Point Data</h3>
            <p className="text-gray-600">
              {totalPoints ? `${totalPoints.toLocaleString()} points extracted` : `${points.length.toLocaleString()} points available`}
              {originalPoints && ` from ${originalPoints.toLocaleString()} original points`}
            </p>
          </div>
        </div>
        
        {onExportCSV && (
          <button
            onClick={onExportCSV}
            className="btn-secondary flex items-center gap-2"
          >
            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Export CSV
          </button>
        )}
      </div>

      <div className="bg-gradient-to-r from-gray-50 to-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gradient-to-r from-hwc-dark to-gray-800 text-white">
              <tr>
                <th className="px-6 py-4 text-left font-semibold">Point #</th>
                <th className="px-6 py-4 text-left font-semibold">Northing</th>
                <th className="px-6 py-4 text-left font-semibold">Easting</th>
                <th className="px-6 py-4 text-left font-semibold">Elevation</th>
                <th className="px-6 py-4 text-left font-semibold">Description</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {points.slice(0, 50).map((point, index) => (
                <tr key={index} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4 font-mono text-sm font-medium text-gray-900">
                    {point.pointNumber}
                  </td>
                  <td className="px-6 py-4 font-mono text-sm text-gray-700">
                    {point.northing.toFixed(3)}
                  </td>
                  <td className="px-6 py-4 font-mono text-sm text-gray-700">
                    {point.easting.toFixed(3)}
                  </td>
                  <td className="px-6 py-4 font-mono text-sm text-gray-700">
                    {point.elevation.toFixed(3)}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-700">
                    {point.description || 'Ground Point'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
        {((totalPoints && totalPoints > 50) || points.length > 50) && (
          <div className="bg-gray-50 px-6 py-4 border-t border-gray-200">
            <p className="text-sm text-gray-600 text-center">
              Showing first 50 of {totalPoints ? totalPoints.toLocaleString() : points.length.toLocaleString()} points. 
              <span className="font-medium"> Export CSV to see all data.</span>
            </p>
          </div>
        )}
      </div>

      <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-xl border border-blue-200">
          <div className="text-sm text-blue-600 font-medium">Total Extracted</div>
          <div className="text-2xl font-bold text-blue-900">{totalPoints ? totalPoints.toLocaleString() : points.length.toLocaleString()}</div>
        </div>
        <div className="bg-gradient-to-br from-green-50 to-green-100 p-4 rounded-xl border border-green-200">
          <div className="text-sm text-green-600 font-medium">Avg Elevation</div>
          <div className="text-2xl font-bold text-green-900">
            {(points.reduce((sum, p) => sum + p.elevation, 0) / points.length).toFixed(1)}
          </div>
        </div>
        <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-4 rounded-xl border border-purple-200">
          <div className="text-sm text-purple-600 font-medium">Min Elevation</div>
          <div className="text-2xl font-bold text-purple-900">
            {Math.min(...points.map(p => p.elevation)).toFixed(1)}
          </div>
        </div>
        <div className="bg-gradient-to-br from-orange-50 to-orange-100 p-4 rounded-xl border border-orange-200">
          <div className="text-sm text-orange-600 font-medium">Max Elevation</div>
          <div className="text-2xl font-bold text-orange-900">
            {Math.max(...points.map(p => p.elevation)).toFixed(1)}
          </div>
        </div>
      </div>
    </div>
  )
}