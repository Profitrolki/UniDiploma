import React, { useState } from 'react'
import { ChevronLeft, ChevronRight, Layers, ImageIcon } from 'lucide-react'

export default function DamageViewer({ results }) {
  const [currentIdx, setCurrentIdx] = useState(0)
  const [showAnnotated, setShowAnnotated] = useState(true)

  if (!results || results.length === 0) return null

  const current = results[currentIdx]
  const imageUrl = showAnnotated ? current.annotated_image_url : current.original_image_url

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div className="flex items-center justify-between p-4 border-b border-slate-100">
        <h3 className="font-semibold text-slate-800">Detection Results</h3>
        <div className="flex items-center gap-2">
          {/* Toggle original / annotated */}
          <button
            onClick={() => setShowAnnotated(!showAnnotated)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              showAnnotated
                ? 'bg-blue-100 text-blue-700'
                : 'bg-slate-100 text-slate-600'
            }`}
          >
            {showAnnotated ? <Layers size={14} /> : <ImageIcon size={14} />}
            {showAnnotated ? 'Annotated' : 'Original'}
          </button>

          {/* Image navigator */}
          {results.length > 1 && (
            <div className="flex items-center gap-1 ml-2">
              <button
                onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
                disabled={currentIdx === 0}
                className="p-1 rounded hover:bg-slate-100 disabled:opacity-30"
              >
                <ChevronLeft size={18} />
              </button>
              <span className="text-sm text-slate-500">
                {currentIdx + 1}/{results.length}
              </span>
              <button
                onClick={() => setCurrentIdx((i) => Math.min(results.length - 1, i + 1))}
                disabled={currentIdx === results.length - 1}
                className="p-1 rounded hover:bg-slate-100 disabled:opacity-30"
              >
                <ChevronRight size={18} />
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Image */}
      <div className="relative bg-slate-900 flex items-center justify-center" style={{ minHeight: '400px' }}>
        <img
          src={imageUrl}
          alt="Vehicle damage detection"
          className="max-h-[500px] w-auto object-contain"
        />
        {current.detections.length === 0 && (
          <div className="absolute inset-0 flex items-center justify-center bg-black/30">
            <p className="bg-white/90 px-4 py-2 rounded-lg text-slate-700 font-medium">
              No damages detected
            </p>
          </div>
        )}
      </div>

      {/* Quick stats bar */}
      <div className="flex items-center gap-4 p-3 bg-slate-50 border-t border-slate-100 text-sm">
        <span className="text-slate-500">
          {current.detections.length} damage{current.detections.length !== 1 ? 's' : ''} found
        </span>
        <div className="flex gap-2 ml-auto">
          {['high', 'medium', 'low'].map((sev) => {
            const count = current.detections.filter((d) => d.severity === sev).length
            if (count === 0) return null
            const colors = {
              high: 'bg-red-100 text-red-700',
              medium: 'bg-orange-100 text-orange-700',
              low: 'bg-yellow-100 text-yellow-700',
            }
            return (
              <span key={sev} className={`px-2 py-0.5 rounded-full text-xs font-medium ${colors[sev]}`}>
                {count} {sev}
              </span>
            )
          })}
        </div>
      </div>
    </div>
  )
}
