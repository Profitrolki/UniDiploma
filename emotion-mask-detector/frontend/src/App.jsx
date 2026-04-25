import React, { useState, useCallback } from 'react'
import WebcamCapture from './components/WebcamCapture'
import ImageUpload from './components/ImageUpload'
import EmotionDisplay from './components/EmotionDisplay'
import ResultHistory from './components/ResultHistory'
import { Video, Upload, Activity, Eye, EyeOff } from 'lucide-react'

export default function App() {
  // Current detection result from either webcam or image upload
  const [currentResult, setCurrentResult] = useState(null)
  // History of the last 30 detection results (for timeline)
  const [history, setHistory] = useState([])
  // Toggle: masked mode (upper face only) vs full face
  const [maskedMode, setMaskedMode] = useState(true)
  // Toggle: webcam vs image upload
  const [mode, setMode] = useState('webcam') // 'webcam' | 'upload'
  // FPS and processing metrics from WebSocket
  const [metrics, setMetrics] = useState({ fps: 0, processingMs: 0 })

  const handleDetectionResult = useCallback((result) => {
    setCurrentResult(result)
    if (result && result.faces && result.faces.length > 0) {
      setHistory((prev) => {
        const entry = {
          timestamp: Date.now(),
          emotion: result.faces[0].dominant_emotion,
          confidence: result.faces[0].confidence,
          allEmotions: result.faces[0].all_emotions,
        }
        const updated = [...prev, entry]
        // Keep last 60 entries (~30 seconds at 2fps)
        return updated.slice(-60)
      })
    }
    if (result) {
      setMetrics({ fps: result.fps || 0, processingMs: result.processing_time_ms || 0 })
    }
  }, [])

  const primaryFace = currentResult?.faces?.[0] || null

  return (
    <div className="min-h-screen bg-gray-950">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div>
            <h1 className="text-lg font-bold text-gray-100 flex items-center gap-2">
              <Activity size={20} className="text-violet-400" />
              Emotion Detection Through Masks
            </h1>
            <p className="text-xs text-gray-500">Real-time upper-face emotion recognition</p>
          </div>

          <div className="flex items-center gap-3">
            {/* Masked mode toggle */}
            <button
              onClick={() => setMaskedMode(!maskedMode)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                maskedMode
                  ? 'bg-violet-600/20 text-violet-300 border border-violet-500/30'
                  : 'bg-gray-800 text-gray-400 border border-gray-700'
              }`}
            >
              {maskedMode ? <EyeOff size={14} /> : <Eye size={14} />}
              {maskedMode ? 'Masked Mode' : 'Full Face'}
            </button>

            {/* Mode toggle */}
            <div className="flex bg-gray-800 rounded-lg p-0.5">
              <button
                onClick={() => setMode('webcam')}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-all ${
                  mode === 'webcam' ? 'bg-gray-700 text-white' : 'text-gray-500'
                }`}
              >
                <Video size={14} />
                Webcam
              </button>
              <button
                onClick={() => setMode('upload')}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-all ${
                  mode === 'upload' ? 'bg-gray-700 text-white' : 'text-gray-500'
                }`}
              >
                <Upload size={14} />
                Upload
              </button>
            </div>

            {/* Metrics */}
            {mode === 'webcam' && (
              <div className="text-xs text-gray-500 font-mono">
                {metrics.fps > 0 && <span>{metrics.fps} FPS</span>}
                {metrics.processingMs > 0 && <span className="ml-2">{metrics.processingMs}ms</span>}
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Main content */}
      <div className="max-w-7xl mx-auto px-4 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left panel: Camera/Upload */}
          <div className="lg:col-span-2">
            {mode === 'webcam' ? (
              <WebcamCapture
                maskedMode={maskedMode}
                onResult={handleDetectionResult}
              />
            ) : (
              <ImageUpload
                maskedMode={maskedMode}
                onResult={handleDetectionResult}
              />
            )}
          </div>

          {/* Right panel: Emotion display */}
          <div>
            <EmotionDisplay face={primaryFace} maskedMode={maskedMode} />
          </div>
        </div>

        {/* Bottom: History timeline */}
        <div className="mt-6">
          <ResultHistory history={history} />
        </div>
      </div>
    </div>
  )
}
