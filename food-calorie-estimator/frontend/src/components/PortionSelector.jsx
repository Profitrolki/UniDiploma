import React from 'react'

const PRESETS = [0.5, 1.0, 1.5, 2.0]

export default function PortionSelector({ portion, onChange }) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-green-100 p-4">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-sm font-semibold text-gray-600">Portion Size</h3>
        <span className="text-sm font-bold text-green-700">{portion}x</span>
      </div>

      {/* Preset buttons */}
      <div className="flex gap-2 mb-3">
        {PRESETS.map((p) => (
          <button
            key={p}
            onClick={() => onChange(p)}
            className={`flex-1 py-1.5 rounded-lg text-sm font-medium transition-all ${
              portion === p
                ? 'bg-green-600 text-white shadow-sm'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            {p}x
          </button>
        ))}
      </div>

      {/* Slider */}
      <input
        type="range"
        min="0.25"
        max="3.0"
        step="0.25"
        value={portion}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="w-full h-2 bg-green-100 rounded-lg appearance-none cursor-pointer accent-green-600"
      />
      <div className="flex justify-between text-xs text-gray-400 mt-1">
        <span>0.25x</span>
        <span>3x</span>
      </div>
    </div>
  )
}
