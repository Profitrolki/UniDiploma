import React, { useRef, useState, useEffect, useCallback } from 'react'
import { Video, VideoOff, AlertCircle } from 'lucide-react'

// Interval between frames sent to the server (ms).
// ~500ms = ~2 FPS — balances responsiveness with server load.
const FRAME_INTERVAL = 500

export default function WebcamCapture({ maskedMode, onResult }) {
  const videoRef = useRef(null)
  const canvasRef = useRef(null)
  const wsRef = useRef(null)
  const intervalRef = useRef(null)
  const [streaming, setStreaming] = useState(false)
  const [error, setError] = useState(null)
  const [annotatedFrame, setAnnotatedFrame] = useState(null)
  const [connected, setConnected] = useState(false)

  // Start webcam and WebSocket connection
  const startStream = useCallback(async () => {
    setError(null)

    // Request webcam access
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, facingMode: 'user' },
      })
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        await videoRef.current.play()
      }
    } catch (err) {
      setError('Camera access denied. Please allow camera permissions.')
      return
    }

    // Connect WebSocket
    const wsUrl = `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${window.location.host}/ws/stream`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      setConnected(true)
      setStreaming(true)

      // Start sending frames at regular intervals
      intervalRef.current = setInterval(() => {
        if (ws.readyState !== WebSocket.OPEN) return
        sendFrame(ws)
      }, FRAME_INTERVAL)
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.error) {
          console.warn('Server:', data.error)
          return
        }
        // Display annotated frame from server
        if (data.annotated_frame) {
          setAnnotatedFrame(`data:image/jpeg;base64,${data.annotated_frame}`)
        }
        onResult(data)
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e)
      }
    }

    ws.onerror = () => {
      setError('WebSocket connection failed. Is the backend running?')
    }

    ws.onclose = () => {
      setConnected(false)
      setStreaming(false)
    }
  }, [maskedMode, onResult])

  // Send a single video frame to the server
  const sendFrame = useCallback((ws) => {
    const video = videoRef.current
    const canvas = canvasRef.current
    if (!video || !canvas || video.readyState < 2) return

    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    const ctx = canvas.getContext('2d')
    ctx.drawImage(video, 0, 0)

    // Encode frame as JPEG base64
    const dataUrl = canvas.toDataURL('image/jpeg', 0.7)
    const base64 = dataUrl.split(',')[1]

    ws.send(JSON.stringify({
      frame: base64,
      masked_mode: maskedMode,
    }))
  }, [maskedMode])

  // Stop everything
  const stopStream = useCallback(() => {
    if (intervalRef.current) clearInterval(intervalRef.current)
    if (wsRef.current) wsRef.current.close()
    if (videoRef.current?.srcObject) {
      videoRef.current.srcObject.getTracks().forEach((t) => t.stop())
    }
    setStreaming(false)
    setConnected(false)
    setAnnotatedFrame(null)
  }, [])

  // Cleanup on unmount
  useEffect(() => {
    return () => stopStream()
  }, [stopStream])

  // When masked_mode changes during streaming, the next frame will use the new value
  // (it's read fresh from props in sendFrame via closure)

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 overflow-hidden">
      {/* Video display */}
      <div className="relative bg-black aspect-video flex items-center justify-center">
        {/* Hidden raw video (used to capture frames) */}
        <video ref={videoRef} className="hidden" playsInline muted />
        <canvas ref={canvasRef} className="hidden" />

        {/* Show annotated frame from server, or live video preview */}
        {annotatedFrame ? (
          <img
            src={annotatedFrame}
            alt="Annotated"
            className="w-full h-full object-contain"
          />
        ) : streaming ? (
          <div className="text-gray-500 text-sm">Connecting to server...</div>
        ) : (
          <div className="text-center text-gray-500">
            <Video size={48} className="mx-auto mb-2 opacity-30" />
            <p className="text-sm">Click Start to begin emotion detection</p>
          </div>
        )}

        {/* Connection indicator */}
        {streaming && (
          <div className="absolute top-3 left-3 flex items-center gap-1.5">
            <div className={`w-2 h-2 rounded-full ${connected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
            <span className="text-xs text-gray-400">{connected ? 'LIVE' : 'Disconnected'}</span>
          </div>
        )}

        {/* Mode indicator */}
        {streaming && (
          <div className="absolute top-3 right-3 px-2 py-1 bg-black/50 rounded text-xs text-gray-300">
            {maskedMode ? 'Upper Face Only (Mask Mode)' : 'Full Face Mode'}
          </div>
        )}
      </div>

      {/* Controls */}
      <div className="p-4 border-t border-gray-800">
        {error && (
          <div className="flex items-center gap-2 mb-3 p-2 bg-red-900/30 border border-red-800 rounded-lg text-red-300 text-xs">
            <AlertCircle size={14} />
            {error}
          </div>
        )}

        <div className="flex gap-3">
          {!streaming ? (
            <button
              onClick={startStream}
              className="flex-1 flex items-center justify-center gap-2 py-2.5 bg-violet-600 text-white rounded-lg font-medium hover:bg-violet-700 transition-colors"
            >
              <Video size={16} />
              Start Webcam
            </button>
          ) : (
            <button
              onClick={stopStream}
              className="flex-1 flex items-center justify-center gap-2 py-2.5 bg-red-600 text-white rounded-lg font-medium hover:bg-red-700 transition-colors"
            >
              <VideoOff size={16} />
              Stop
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
