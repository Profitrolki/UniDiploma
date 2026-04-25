import React, { useState, useEffect } from 'react'
import { Droplets, Plus } from 'lucide-react'

const QUICK_AMOUNTS = [200, 250, 330, 500]

export default function WaterTracker() {
  const [data, setData] = useState({ total_ml: 0, goal_ml: 2000 })
  const [loading, setLoading] = useState(false)

  const fetchWater = async () => {
    try {
      const res = await fetch('/api/water/today')
      const json = await res.json()
      setData(json)
    } catch { /* ignore */ }
  }

  useEffect(() => { fetchWater() }, [])

  const addWater = async (ml) => {
    setLoading(true)
    try {
      await fetch('/api/water', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ amount_ml: ml }),
      })
      fetchWater()
    } catch { /* ignore */ }
    setLoading(false)
  }

  const progress = Math.min((data.total_ml / data.goal_ml) * 100, 100)
  const glasses = Math.floor(data.total_ml / 250)

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-xl shadow-sm border border-blue-100 p-6">
        <div className="text-center mb-6">
          <Droplets className="mx-auto mb-2 text-blue-500" size={40} />
          <h3 className="text-lg font-semibold text-gray-800">Water Intake</h3>
          <p className="text-sm text-gray-500">Stay hydrated throughout the day</p>
        </div>

        {/* Progress circle visualization */}
        <div className="flex justify-center mb-6">
          <div className="relative w-40 h-40">
            <svg viewBox="0 0 100 100" className="w-full h-full -rotate-90">
              <circle cx="50" cy="50" r="42" fill="none" stroke="#e0f2fe" strokeWidth="8" />
              <circle
                cx="50"
                cy="50"
                r="42"
                fill="none"
                stroke="#3b82f6"
                strokeWidth="8"
                strokeLinecap="round"
                strokeDasharray={`${progress * 2.64} ${264 - progress * 2.64}`}
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center">
              <span className="text-2xl font-bold text-blue-700">{data.total_ml}</span>
              <span className="text-xs text-gray-400">/ {data.goal_ml} ml</span>
            </div>
          </div>
        </div>

        {/* Glasses indicator */}
        <div className="flex justify-center gap-1 mb-4">
          {Array.from({ length: 8 }).map((_, i) => (
            <div
              key={i}
              className={`w-6 h-8 rounded-b-lg border-2 transition-colors ${
                i < glasses
                  ? 'bg-blue-400 border-blue-500'
                  : 'bg-gray-50 border-gray-200'
              }`}
            />
          ))}
        </div>
        <p className="text-center text-xs text-gray-400 mb-4">
          {glasses} glass{glasses !== 1 ? 'es' : ''} (250ml each)
        </p>

        {/* Quick add buttons */}
        <div className="grid grid-cols-4 gap-2">
          {QUICK_AMOUNTS.map((ml) => (
            <button
              key={ml}
              onClick={() => addWater(ml)}
              disabled={loading}
              className="flex flex-col items-center gap-1 py-3 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 disabled:opacity-50 transition-colors"
            >
              <Plus size={16} />
              <span className="text-sm font-medium">{ml}ml</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
