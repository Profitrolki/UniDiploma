import React, { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, Image, Loader2, X } from 'lucide-react'

const MAX_FILES = 5

export default function ImageUploader({ onUpload, loading, existingCount }) {
  const [selectedFiles, setSelectedFiles] = useState([])
  const [previews, setPreviews] = useState([])

  const remaining = MAX_FILES - existingCount

  const onDrop = useCallback((accepted) => {
    const toAdd = accepted.slice(0, remaining - selectedFiles.length)
    const newFiles = [...selectedFiles, ...toAdd]
    setSelectedFiles(newFiles)

    const newPreviews = toAdd.map((f) => ({
      name: f.name,
      size: f.size,
      url: URL.createObjectURL(f),
    }))
    setPreviews((prev) => [...prev, ...newPreviews])
  }, [selectedFiles, remaining])

  const removeFile = (index) => {
    URL.revokeObjectURL(previews[index].url)
    setSelectedFiles((prev) => prev.filter((_, i) => i !== index))
    setPreviews((prev) => prev.filter((_, i) => i !== index))
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/jpeg': [], 'image/png': [], 'image/webp': [] },
    maxSize: 10 * 1024 * 1024,
    disabled: loading || selectedFiles.length >= remaining,
  })

  const handleSubmit = () => {
    if (selectedFiles.length > 0) {
      onUpload(selectedFiles)
      setSelectedFiles([])
      setPreviews([])
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8">
        <h2 className="text-lg font-semibold text-slate-800 mb-1">Upload Vehicle Photos</h2>
        <p className="text-sm text-slate-500 mb-6">
          Upload up to {remaining} photo{remaining !== 1 ? 's' : ''} of the damaged vehicle (JPG, PNG, WebP, max 10 MB each)
        </p>

        {/* Dropzone */}
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all ${
            isDragActive
              ? 'border-blue-400 bg-blue-50'
              : selectedFiles.length >= remaining
                ? 'border-slate-200 bg-slate-50 cursor-not-allowed'
                : 'border-slate-300 hover:border-slate-400 hover:bg-slate-50'
          }`}
        >
          <input {...getInputProps()} />
          <Upload className="mx-auto mb-3 text-slate-400" size={40} />
          {isDragActive ? (
            <p className="text-blue-600 font-medium">Drop files here...</p>
          ) : selectedFiles.length >= remaining ? (
            <p className="text-slate-400">Maximum files reached</p>
          ) : (
            <>
              <p className="text-slate-600 font-medium">Drag & drop images here</p>
              <p className="text-slate-400 text-sm mt-1">or click to browse</p>
            </>
          )}
        </div>

        {/* Previews */}
        {previews.length > 0 && (
          <div className="mt-6">
            <p className="text-sm font-medium text-slate-600 mb-3">
              Selected ({previews.length}/{remaining})
            </p>
            <div className="grid grid-cols-3 gap-3">
              {previews.map((p, i) => (
                <div key={i} className="relative group">
                  <img
                    src={p.url}
                    alt={p.name}
                    className="w-full h-28 object-cover rounded-lg border border-slate-200"
                  />
                  <button
                    onClick={() => removeFile(i)}
                    className="absolute top-1 right-1 bg-red-500 text-white rounded-full p-0.5 opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    <X size={14} />
                  </button>
                  <p className="text-xs text-slate-400 mt-1 truncate">{p.name}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Submit */}
        <button
          onClick={handleSubmit}
          disabled={selectedFiles.length === 0 || loading}
          className="mt-6 w-full py-3 bg-slate-800 text-white rounded-lg font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-700 transition-colors flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader2 size={18} className="animate-spin" />
              Analyzing...
            </>
          ) : (
            <>
              <Image size={18} />
              Analyze {selectedFiles.length} Photo{selectedFiles.length !== 1 ? 's' : ''}
            </>
          )}
        </button>
      </div>
    </div>
  )
}
