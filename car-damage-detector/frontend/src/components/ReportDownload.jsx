import React, { useState } from 'react'
import { FileDown, Loader2, CheckCircle, RotateCcw, AlertTriangle, FileText } from 'lucide-react'

export default function ReportDownload({ claimId, results, onReset }) {
  const [generating, setGenerating] = useState(false)
  const [reportUrl, setReportUrl] = useState(null)
  const [error, setError] = useState(null)

  const allDetections = results.flatMap((r) => r.detections)
  const highCount = allDetections.filter((d) => d.severity === 'high').length
  const medCount = allDetections.filter((d) => d.severity === 'medium').length
  const lowCount = allDetections.filter((d) => d.severity === 'low').length

  const handleGenerate = async () => {
    setGenerating(true)
    setError(null)

    const body = {
      claim_id: claimId,
      images: results.map((r) => ({
        image_id: r.image_id,
        original_image_url: r.original_image_url,
        annotated_image_url: r.annotated_image_url,
        detections: r.detections,
      })),
    }

    try {
      const res = await fetch('/api/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Report generation failed')
      }
      const data = await res.json()
      setReportUrl(data.report_url)
    } catch (e) {
      setError(e.message)
    } finally {
      setGenerating(false)
    }
  }

  return (
    <div className="max-w-xl mx-auto">
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8">
        <div className="text-center mb-6">
          <FileText className="mx-auto mb-3 text-slate-400" size={48} />
          <h2 className="text-lg font-semibold text-slate-800">Insurance Claim Report</h2>
          <p className="text-sm text-slate-500 mt-1">Claim ID: {claimId}</p>
        </div>

        {/* Summary stats */}
        <div className="grid grid-cols-3 gap-3 mb-6">
          <div className="bg-red-50 rounded-lg p-3 text-center">
            <AlertTriangle className="mx-auto mb-1 text-red-500" size={20} />
            <p className="text-xl font-bold text-red-700">{highCount}</p>
            <p className="text-xs text-red-500">High</p>
          </div>
          <div className="bg-orange-50 rounded-lg p-3 text-center">
            <AlertTriangle className="mx-auto mb-1 text-orange-500" size={20} />
            <p className="text-xl font-bold text-orange-700">{medCount}</p>
            <p className="text-xs text-orange-500">Medium</p>
          </div>
          <div className="bg-yellow-50 rounded-lg p-3 text-center">
            <AlertTriangle className="mx-auto mb-1 text-yellow-600" size={20} />
            <p className="text-xl font-bold text-yellow-700">{lowCount}</p>
            <p className="text-xs text-yellow-600">Low</p>
          </div>
        </div>

        <div className="text-sm text-slate-600 mb-6 bg-slate-50 rounded-lg p-4">
          <p><strong>Images analyzed:</strong> {results.length}</p>
          <p><strong>Total damages found:</strong> {allDetections.length}</p>
          <p><strong>Recommendation:</strong> {
            highCount > 0
              ? 'Expert inspection required'
              : medCount > 0
                ? 'Repair recommended'
                : 'Minor damages'
          }</p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
            {error}
          </div>
        )}

        {!reportUrl ? (
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="w-full py-3 bg-slate-800 text-white rounded-lg font-medium disabled:opacity-50 hover:bg-slate-700 transition-colors flex items-center justify-center gap-2"
          >
            {generating ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Generating PDF...
              </>
            ) : (
              <>
                <FileDown size={18} />
                Generate PDF Report
              </>
            )}
          </button>
        ) : (
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-emerald-600 justify-center mb-2">
              <CheckCircle size={18} />
              <span className="text-sm font-medium">Report generated successfully!</span>
            </div>
            <a
              href={reportUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="block w-full py-3 bg-emerald-600 text-white rounded-lg font-medium hover:bg-emerald-700 transition-colors text-center"
            >
              <FileDown size={18} className="inline mr-2" />
              Download PDF Report
            </a>
          </div>
        )}

        <button
          onClick={onReset}
          className="mt-4 w-full py-2.5 bg-slate-100 text-slate-600 rounded-lg text-sm font-medium hover:bg-slate-200 transition-colors flex items-center justify-center gap-2"
        >
          <RotateCcw size={16} />
          Start New Claim
        </button>
      </div>
    </div>
  )
}
