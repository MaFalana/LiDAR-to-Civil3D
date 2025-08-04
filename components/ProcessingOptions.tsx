import CRSSelector from './CRSSelector'

interface ProcessingOptionsProps {
  options: {
    gridSpacing: number
    sourceCRS: number | null
    targetCRS: number | null
    outputFormats: string[]
    outputUnits: string
    combineToDXF: boolean
  }
  onChange: (options: any) => void
}

export default function ProcessingOptions({ options, onChange }: ProcessingOptionsProps) {
  const updateOption = (key: string, value: any) => {
    onChange({ ...options, [key]: value })
  }

  return (
    <div className="space-y-6">
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">Grid Spacing (Feet)</label>
        <div className="grid grid-cols-2 gap-3">
          {[25, 50].map(spacing => (
            <button
              key={spacing}
              type="button"
              onClick={() => updateOption('gridSpacing', spacing)}
              className={`p-4 rounded-xl font-medium transition-all duration-200 ${
                options.gridSpacing === spacing
                  ? 'bg-gradient-to-r from-hwc-red to-red-600 text-white shadow-lg scale-105'
                  : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
              }`}
            >
              {spacing} feet
            </button>
          ))}
        </div>
      </div>

      <CRSSelector
        label="Source Coordinate System"
        value={options.sourceCRS}
        onChange={(epsg) => updateOption('sourceCRS', epsg)}
      />

      <CRSSelector
        label="Target Coordinate System"
        value={options.targetCRS}
        onChange={(epsg) => updateOption('targetCRS', epsg)}
      />

      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">Output Formats (select multiple)</label>
        <div className="grid grid-cols-3 gap-3">
          {['DXF', 'CSV', 'DWG'].map(format => {
            const isSelected = options.outputFormats?.includes(format.toLowerCase())
            return (
              <button
                key={format}
                type="button"
                onClick={() => {
                  const formats = options.outputFormats || []
                  if (isSelected) {
                    updateOption('outputFormats', formats.filter(f => f !== format.toLowerCase()))
                  } else {
                    updateOption('outputFormats', [...formats, format.toLowerCase()])
                  }
                }}
                className={`relative p-4 rounded-xl font-medium transition-all duration-200 border-2 ${
                  isSelected
                    ? 'border-hwc-red bg-red-50 text-hwc-red'
                    : 'border-gray-200 bg-white hover:border-gray-300 text-gray-700'
                }`}
              >
                <span className="flex items-center justify-center gap-2">
                  {isSelected && (
                    <svg className="h-5 w-5 text-hwc-red" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 111.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                    </svg>
                  )}
                  {format}
                </span>
              </button>
            )
          })}
        </div>
      </div>

      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">Output Units</label>
        <div className="relative">
          <select
            value={options.outputUnits}
            onChange={(e) => updateOption('outputUnits', e.target.value)}
            className="w-full text-left bg-gradient-to-r from-gray-50 to-white border border-gray-200 rounded-xl px-5 py-4 focus:outline-none focus:ring-2 focus:ring-hwc-red hover:shadow-lg transition-all duration-200 appearance-none cursor-pointer"
          >
            <option value="unitless">Unitless</option>
            <option value="us-survey-feet">US Survey Feet</option>
          </select>
          <svg className="absolute right-4 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-500 pointer-events-none" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
          </svg>
        </div>
      </div>

      <div className="bg-gradient-to-r from-gray-50 to-white p-4 rounded-xl border border-gray-200">
        <label className="flex items-center justify-between cursor-pointer">
          <span className="font-medium text-gray-700">
            Combine multiple point clouds into single DXF
          </span>
          <div className="relative">
            <input
              type="checkbox"
              checked={options.combineToDXF}
              onChange={(e) => updateOption('combineToDXF', e.target.checked)}
              className="sr-only"
            />
            <div className={`w-11 h-6 rounded-full transition-colors duration-200 ease-in-out ${
              options.combineToDXF ? 'bg-hwc-red' : 'bg-gray-300'
            }`}>
              <div className={`absolute top-0.5 left-0.5 bg-white w-5 h-5 rounded-full shadow-md transform transition-transform duration-200 ease-in-out ${
                options.combineToDXF ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </div>
          </div>
        </label>
      </div>

      <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-6 rounded-2xl border border-blue-200">
        <div className="flex items-start gap-3">
          <div className="h-8 w-8 bg-blue-500 rounded-lg flex items-center justify-center flex-shrink-0">
            <svg className="h-4 w-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div>
            <p className="font-semibold text-blue-900 mb-2">Indiana Statewide LiDAR Reference</p>
            <div className="space-y-1 text-sm text-blue-700">
              <p>NAD83(HARN) / Indiana East (ftUS) = EPSG:2967</p>
              <p>NAD83(HARN) / Indiana West (ftUS) = EPSG:2968</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}