interface Step {
  id: string
  name: string
  status: 'pending' | 'active' | 'completed' | 'error'
}

interface ProgressIndicatorProps {
  steps: Step[]
  currentStep?: string
  progress?: number
}

export default function ProgressIndicator({ steps, currentStep, progress = 0 }: ProgressIndicatorProps) {
  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between relative">
        {steps.map((step, index) => (
          <div key={step.id} className="flex items-center flex-1 last:flex-none">
            <div className="relative z-10">
              <div className={`
                w-14 h-14 rounded-2xl flex items-center justify-center font-bold text-lg shadow-lg transform transition-all duration-300
                ${step.status === 'completed' ? 'bg-gradient-to-br from-green-500 to-green-600 text-white scale-110' : 
                  step.status === 'active' ? 'bg-gradient-to-br from-hwc-red to-red-600 text-white scale-110 animate-pulse' :
                  step.status === 'error' ? 'bg-gradient-to-br from-red-500 to-red-600 text-white' :
                  'bg-gradient-to-br from-gray-200 to-gray-300 text-gray-500'}
              `}>
                {step.status === 'completed' ? (
                  <svg className="h-7 w-7" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                  </svg>
                ) : step.status === 'error' ? (
                  <svg className="h-7 w-7" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                ) : (
                  index + 1
                )}
              </div>
              <div className="absolute -bottom-8 left-1/2 transform -translate-x-1/2 whitespace-nowrap">
                <p className={`text-sm font-semibold ${
                  step.status === 'active' ? 'text-hwc-red' : 
                  step.status === 'completed' ? 'text-green-600' :
                  'text-gray-500'
                }`}>
                  {step.name}
                </p>
              </div>
            </div>
            {index < steps.length - 1 && (
              <div className="flex-1 h-1 mx-3 relative">
                <div className="absolute inset-0 bg-gray-200 rounded-full" />
                <div className={`absolute inset-0 rounded-full transition-all duration-500 ${
                  steps[index + 1].status !== 'pending' ? 'bg-gradient-to-r from-hwc-red to-red-600' : ''
                }`} style={{
                  width: steps[index + 1].status !== 'pending' ? '100%' : '0%'
                }} />
              </div>
            )}
          </div>
        ))}
      </div>

      {currentStep && (
        <div className="mt-10 bg-gradient-to-r from-gray-50 to-white p-6 rounded-2xl border border-gray-100">
          <div className="flex justify-between items-center mb-3">
            <div className="flex items-center gap-3">
              <div className="h-8 w-8 bg-hwc-red rounded-lg flex items-center justify-center animate-pulse">
                <svg className="h-4 w-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <span className="font-semibold text-gray-700">
                {steps.find(s => s.id === currentStep)?.name}
              </span>
            </div>
            <span className="text-2xl font-bold text-hwc-red">{Math.round(progress)}%</span>
          </div>
          <div className="relative h-4 bg-gray-200 rounded-full overflow-hidden">
            <div 
              className="absolute inset-y-0 left-0 bg-gradient-to-r from-hwc-red to-red-600 rounded-full transition-all duration-300 ease-out"
              style={{ width: `${progress}%` }}
            >
              <div className="absolute inset-0 bg-white/20 animate-pulse" />
            </div>
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="h-2 w-full bg-gradient-to-r from-transparent via-white/30 to-transparent animate-slide" />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}