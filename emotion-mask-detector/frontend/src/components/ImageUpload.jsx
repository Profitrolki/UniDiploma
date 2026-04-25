import React, { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, Loader2, Image as ImageIcon, X } from 'lucide-react'

export default function ImageUpload({ maskedMode, onResult }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [annotatedImage, setAnnotatedImage] = useState(null)
  const [originalPreview, setOriginalPreview] = useState(null)

  const handleUpload = useCallback(async (files) => {
    if (!files || files.length === 0) return
    const file = files[0]

    setLoading(true)
    setError(null)
    setAnnotatedImage(null)
    setOriginalPreview(URL.createObjectURL(file))

    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await fetch(`/api/analyze?masked_mode=${maskedMode}`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Analysis failed')
      }
      const data = await res.json()

      if (data.annotated_image_b64) {
        setAnnotatedImage(`data:image/jpeg;base64,${data.annotated_image_b64}`)
      }

      onResult({
        faces: data.faces,
        face_count: data.face_count,
        processing_time_ms: data.processing_time_ms,
      })
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [maskedMode, onResult])

  const reset = () => {
    setAnnotatedImage(null)
    setOriginalPreview(null)
    setError(null)
    onResult(null)
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: handleUpload,
    accept: { 'image/jpeg': [], 'image/png': [], 'image/webp': [] },
    maxSize: 10 * 1024 * 1024,
    multiple: false,
    disabled: loading,
  })

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 overflow-hidden">
      {annotatedImage ? (
        // Show annotated result
        <div className="relative">
          <div className="aspect-video bg-black flex items-center justify-center">
            <img src={annotatedImage} alt="Annotated" className="max-h-full max-w-full object-contain" />
          </div>
          <div className="absolute top-3 right-3 px-2 py-1 bg-black/50 rounded text-xs text-gray-300">
            {maskedMode ? 'Mask Mode' : 'Full Face'}
          </div>
        </div>
      ) : (
        // Drop zone
        <div
          {...getRootProps()}
          className={`aspect-video flex items-center justify-center cursor-pointer transition-all ${
            isDragActive
              ? 'bg-violet-900/20 border-violet-500'
              : 'bg-gray-900 hover:bg-gray-800/50'
          }`}
        >
          <input {...getInputProps()} />
          {loading ? (
            <div className="text-center">
              <Loader2 className="animate-spin mx-auto mb-2 text-violet-400" size={36} />
              <p className="text-gray-400 text-sm">Analyzing emotion...</p>
            </div>
          ) : (
            <div className="text-center">
              <Upload className="mx-auto mb-2 text-gray-600" size={40} />
              <p className="text-gray-400 text-sm">Drag & drop a face photo here</p>
              <p className="text-gray-600 text-xs mt-1">or click to browse (JPG, PNG, WebP)</p>
            </div>
          )}
        </div>
      )}

      {/* Controls */}
      <div className="p-4 border-t border-gray-800">
        {error && (
          <div className="mb-3 p-2 bg-red-900/30 border border-red-800 rounded-lg text-red-300 text-xs">
            {error}
          </div>
        )}

        <div className="flex gap-3">
          {annotatedImage ? (
            <>
              <button
                onClick={reset}
                className="flex-1 flex items-center justify-center gap-2 py-2.5 bg-gray-800 text-gray-300 rounded-lg hover:bg-gray-700 transition-colors text-sm font-medium"
              >
                <X size={16} />
                Clear
              </button>
              <div {...getRootProps()} className="flex-1">
                <input {...getInputProps()} />
                <button
                  disabled={loading}
                  className="w-full flex items-center justify-center gap-2 py-2.5 bg-violet-600 text-white rounded-lg hover:bg-violet-700 transition-colors text-sm font-medium"
                >
                  <ImageIcon size={16} />
                  Upload Another
                </button>
              </div>
            </>
          ) : (
            <div {...getRootProps()} className="flex-1">
              <input {...getInputProps()} />
              <button
                disabled={loading}
                className="w-full flex items-center justify-center gap-2 py-2.5 bg-violet-600 text-white rounded-lg hover:bg-violet-700 transition-colors text-sm font-medium disabled:opacity-50"
              >
                <Upload size={16} />
                Select Image
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
