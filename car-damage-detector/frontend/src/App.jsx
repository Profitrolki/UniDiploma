import React, { useState, useCallback } from 'react'
import ImageUploader from './components/ImageUploader'
import DamageViewer from './components/DamageViewer'
import DamageSummary from './components/DamageSummary'
import ReportDownload from './components/ReportDownload'
import { CheckCircle2, Upload, Search, FileText } from 'lucide-react'

const STEPS = [
  { id: 1, label: 'Upload', icon: Upload },
  { id: 2, label: 'Analysis', icon: Search },
  { id: 3, label: 'Report', icon: FileText },
]

export default function App() {
  const [step, setStep] = useState(1)
  const [claimId, setClaimId] = useState(null)
  const [results, setResults] = useState([]) // array of DetectionResponse
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleUpload = useCallback(async (files) => {
    setLoading(true)
    setError(null)

    const newResults = []
    let currentClaimId = claimId

    for (const file of files) {
      const formData = new FormData()
      formData.append('file', file)
      if (currentClaimId) {
        formData.append('claim_id', currentClaimId)
      }

      try {
        const res = await fetch('/api/detect', { method: 'POST', body: formData })
        if (!res.ok) {
          const err = await res.json()
          throw new Error(err.detail || 'Detection failed')
        }
        const data = await res.json()
        newResults.push(data)
        currentClaimId = data.claim_id
      } catch (e) {
        setError(e.message)
        setLoading(false)
        return
      }
    }

    setClaimId(currentClaimId)
    setResults((prev) => [...prev, ...newResults])
    setLoading(false)
    setStep(2)
  }, [claimId])

  const handleReset = () => {
    setStep(1)
    setClaimId(null)
    setResults([])
    setError(null)
  }

  const allDetections = results.flatMap((r) => r.detections)

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 shadow-sm">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold text-slate-800">
              AI Car Damage Detection
            </h1>
            <p className="text-sm text-slate-500">Insurance Claim Analysis System</p>
          </div>
          {claimId && (
            <div className="text-right">
              <p className="text-xs text-slate-400">Claim ID</p>
              <p className="text-sm font-mono text-slate-600">{claimId.slice(0, 8)}...</p>
            </div>
          )}
        </div>
      </header>

      {/* Stepper */}
      <div className="max-w-6xl mx-auto px-4 py-6">
        <div className="flex items-center justify-center gap-2 mb-8">
          {STEPS.map((s, i) => {
            const Icon = s.icon
            const isActive = step === s.id
            const isComplete = step > s.id
            return (
              <React.Fragment key={s.id}>
                {i > 0 && (
                  <div className={`h-0.5 w-12 ${isComplete ? 'bg-emerald-500' : 'bg-slate-200'}`} />
                )}
                <button
                  onClick={() => { if (isComplete) setStep(s.id) }}
                  className={`flex items-center gap-2 px-4 py-2 rounded-full text-sm font-medium transition-all ${
                    isActive
                      ? 'bg-slate-800 text-white shadow-lg'
                      : isComplete
                        ? 'bg-emerald-100 text-emerald-700 cursor-pointer hover:bg-emerald-200'
                        : 'bg-slate-100 text-slate-400'
                  }`}
                >
                  {isComplete ? <CheckCircle2 size={16} /> : <Icon size={16} />}
                  {s.label}
                </button>
              </React.Fragment>
            )
          })}
        </div>

        {/* Error banner */}
        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
            {error}
            <button onClick={() => setError(null)} className="ml-4 underline">Dismiss</button>
          </div>
        )}

        {/* Step content */}
        {step === 1 && (
          <ImageUploader
            onUpload={handleUpload}
            loading={loading}
            existingCount={results.length}
          />
        )}

        {step === 2 && (
          <div className="space-y-6">
            <DamageViewer results={results} />
            <DamageSummary detections={allDetections} />
            <div className="flex gap-3 justify-center">
              <button
                onClick={() => setStep(1)}
                className="px-6 py-2.5 bg-slate-200 text-slate-700 rounded-lg hover:bg-slate-300 transition-colors text-sm font-medium"
              >
                + Add More Photos
              </button>
              <button
                onClick={() => setStep(3)}
                className="px-6 py-2.5 bg-slate-800 text-white rounded-lg hover:bg-slate-700 transition-colors text-sm font-medium"
              >
                Generate Report
              </button>
            </div>
          </div>
        )}

        {step === 3 && (
          <ReportDownload claimId={claimId} results={results} onReset={handleReset} />
        )}
      </div>
    </div>
  )
}
