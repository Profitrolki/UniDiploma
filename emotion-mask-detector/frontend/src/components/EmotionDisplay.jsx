import React from 'react'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  ResponsiveContainer, Tooltip,
} from 'recharts'

// Emoji mapping for each emotion
const EMOJIS = {
  angry: '\u{1F621}',
  disgust: '\u{1F922}',
  fear: '\u{1F628}',
  happy: '\u{1F604}',
  neutral: '\u{1F610}',
  sad: '\u{1F622}',
  surprise: '\u{1F632}',
}

// Color for each emotion (used in confidence bars)
const EMOTION_COLORS = {
  angry: '#ef4444',
  disgust: '#84cc16',
  fear: '#a855f7',
  happy: '#22c55e',
  neutral: '#94a3b8',
  sad: '#3b82f6',
  surprise: '#eab308',
}

export default function EmotionDisplay({ face, maskedMode }) {
  if (!face) {
    return (
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-6 flex flex-col items-center justify-center min-h-[400px]">
        <span className="text-5xl mb-3 opacity-30">😷</span>
        <p className="text-gray-500 text-sm text-center">
          No face detected yet.
          <br />
          Start the webcam or upload an image.
        </p>
      </div>
    )
  }

  const { dominant_emotion, confidence, all_emotions, emoji } = face

  // Prepare radar chart data
  const radarData = Object.entries(all_emotions || {}).map(([emotion, value]) => ({
    emotion: emotion.charAt(0).toUpperCase() + emotion.slice(1),
    value: Math.round(value * 100),
    fullMark: 100,
  }))

  // Sort all_emotions by confidence descending for the bar list
  const sortedEmotions = Object.entries(all_emotions || {})
    .sort(([, a], [, b]) => b - a)

  return (
    <div className="space-y-4">
      {/* Primary emotion card */}
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-6 text-center">
        {/* Large emoji */}
        <div className="text-6xl mb-2">{emoji || EMOJIS[dominant_emotion] || '❓'}</div>

        {/* Emotion label */}
        <h2 className="text-2xl font-bold text-white capitalize mb-1">
          {dominant_emotion}
        </h2>

        {/* Confidence */}
        <p className="text-sm text-gray-400 mb-3">
          {(confidence * 100).toFixed(1)}% confidence
        </p>

        {/* Big confidence bar */}
        <div className="w-full h-3 bg-gray-800 rounded-full overflow-hidden">
          <div
            className="h-full rounded-full transition-all duration-300"
            style={{
              width: `${confidence * 100}%`,
              backgroundColor: EMOTION_COLORS[dominant_emotion] || '#8b5cf6',
            }}
          />
        </div>

        {/* Mode badge */}
        <div className="mt-3 inline-flex items-center gap-1 px-2 py-0.5 bg-gray-800 rounded text-xs text-gray-400">
          {maskedMode ? '😷 Mask Mode (Upper Face)' : '👤 Full Face Mode'}
        </div>
      </div>

      {/* 7-emotion radar chart */}
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
        <h3 className="text-sm font-semibold text-gray-400 mb-2">Emotion Distribution</h3>
        <div style={{ width: '100%', height: 220 }}>
          <ResponsiveContainer>
            <RadarChart data={radarData} cx="50%" cy="50%" outerRadius="70%">
              <PolarGrid stroke="#374151" />
              <PolarAngleAxis
                dataKey="emotion"
                tick={{ fill: '#9ca3af', fontSize: 10 }}
              />
              <PolarRadiusAxis
                angle={90}
                domain={[0, 100]}
                tick={{ fill: '#4b5563', fontSize: 8 }}
              />
              <Radar
                name="Emotion"
                dataKey="value"
                stroke="#8b5cf6"
                fill="#8b5cf6"
                fillOpacity={0.3}
                strokeWidth={2}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                  fontSize: '12px',
                  color: '#e5e7eb',
                }}
                formatter={(value) => [`${value}%`, 'Confidence']}
              />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* All emotions bar list */}
      <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
        <h3 className="text-sm font-semibold text-gray-400 mb-3">All Emotions</h3>
        <div className="space-y-2">
          {sortedEmotions.map(([emotion, value]) => (
            <div key={emotion} className="flex items-center gap-2">
              <span className="text-base w-6">{EMOJIS[emotion]}</span>
              <span className="text-xs text-gray-400 w-16 capitalize">{emotion}</span>
              <div className="flex-1 h-2 bg-gray-800 rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-300"
                  style={{
                    width: `${value * 100}%`,
                    backgroundColor: EMOTION_COLORS[emotion],
                  }}
                />
              </div>
              <span className="text-xs text-gray-500 w-10 text-right font-mono">
                {(value * 100).toFixed(0)}%
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
