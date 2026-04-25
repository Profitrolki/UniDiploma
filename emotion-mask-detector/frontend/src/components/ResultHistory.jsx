import React from 'react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts'

const EMOJIS = {
  angry: '\u{1F621}',
  disgust: '\u{1F922}',
  fear: '\u{1F628}',
  happy: '\u{1F604}',
  neutral: '\u{1F610}',
  sad: '\u{1F622}',
  surprise: '\u{1F632}',
}

const EMOTION_COLORS = {
  angry: '#ef4444',
  disgust: '#84cc16',
  fear: '#a855f7',
  happy: '#22c55e',
  neutral: '#94a3b8',
  sad: '#3b82f6',
  surprise: '#eab308',
}

export default function ResultHistory({ history }) {
  if (!history || history.length === 0) {
    return (
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-6 text-center">
        <p className="text-gray-600 text-sm">
          Detection history will appear here as emotions are recognized...
        </p>
      </div>
    )
  }

  // Build chart data: confidence over time for each emotion
  const chartData = history.map((entry, i) => {
    const point = { index: i, time: new Date(entry.timestamp).toLocaleTimeString() }
    if (entry.allEmotions) {
      for (const [emotion, value] of Object.entries(entry.allEmotions)) {
        point[emotion] = Math.round(value * 100)
      }
    }
    return point
  })

  // Get last 10 entries for the timeline strip
  const recentEntries = history.slice(-10)

  return (
    <div className="space-y-4">
      {/* Confidence over time chart */}
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
        <h3 className="text-sm font-semibold text-gray-400 mb-3">Emotion Timeline</h3>
        <div style={{ width: '100%', height: 200 }}>
          <ResponsiveContainer>
            <AreaChart data={chartData} margin={{ top: 5, right: 5, bottom: 5, left: -20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="time" tick={{ fontSize: 10, fill: '#4b5563' }} interval="preserveStartEnd" />
              <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: '#4b5563' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                  fontSize: '11px',
                  color: '#e5e7eb',
                }}
                formatter={(value, name) => [`${value}%`, name]}
              />
              {['happy', 'sad', 'angry', 'surprise', 'fear', 'neutral', 'disgust'].map((emotion) => (
                <Area
                  key={emotion}
                  type="monotone"
                  dataKey={emotion}
                  stroke={EMOTION_COLORS[emotion]}
                  fill={EMOTION_COLORS[emotion]}
                  fillOpacity={0.1}
                  strokeWidth={1.5}
                  dot={false}
                  isAnimationActive={false}
                />
              ))}
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent detection strip */}
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
        <h3 className="text-sm font-semibold text-gray-400 mb-3">
          Last {recentEntries.length} Detections
        </h3>
        <div className="flex gap-2 overflow-x-auto pb-1">
          {recentEntries.map((entry, i) => (
            <div
              key={i}
              className="flex-shrink-0 flex flex-col items-center p-2 bg-gray-800 rounded-lg min-w-[70px]"
            >
              <span className="text-2xl">{EMOJIS[entry.emotion] || '❓'}</span>
              <span className="text-[10px] text-gray-400 capitalize mt-0.5">{entry.emotion}</span>
              <span
                className="text-[10px] font-mono mt-0.5"
                style={{ color: EMOTION_COLORS[entry.emotion] }}
              >
                {(entry.confidence * 100).toFixed(0)}%
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
