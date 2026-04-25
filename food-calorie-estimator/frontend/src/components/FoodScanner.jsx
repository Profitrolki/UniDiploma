import React, { useState, useRef, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import NutritionCard from './NutritionCard'
import PortionSelector from './PortionSelector'
import { Camera, Upload, Loader2, Search, X } from 'lucide-react'

export default function FoodScanner({ onFoodAdded }) {
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState(null)
  const [selectedIdx, setSelectedIdx] = useState(0)
  const [portion, setPortion] = useState(1.0)
  const [imageUrl, setImageUrl] = useState(null)
  const [error, setError] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState(null)
  const [adding, setAdding] = useState(false)
  const [mealType, setMealType] = useState('snack')
  const videoRef = useRef(null)
  const [cameraActive, setCameraActive] = useState(false)

  const handleUpload = useCallback(async (files) => {
    if (!files || files.length === 0) return
    setLoading(true)
    setError(null)
    setResults(null)
    setSearchResults(null)
    setPortion(1.0)

    const formData = new FormData()
    formData.append('file', files[0])

    try {
      const res = await fetch('/api/recognize', { method: 'POST', body: formData })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Recognition failed')
      }
      const data = await res.json()
      setResults(data)
      setImageUrl(data.image_url)
      setSelectedIdx(0)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment' },
      })
      videoRef.current.srcObject = stream
      setCameraActive(true)
    } catch {
      setError('Camera access denied')
    }
  }

  const capturePhoto = () => {
    const video = videoRef.current
    const canvas = document.createElement('canvas')
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    canvas.getContext('2d').drawImage(video, 0, 0)
    canvas.toBlob((blob) => {
      const file = new File([blob], 'capture.jpg', { type: 'image/jpeg' })
      stopCamera()
      handleUpload([file])
    }, 'image/jpeg', 0.9)
  }

  const stopCamera = () => {
    const stream = videoRef.current?.srcObject
    if (stream) stream.getTracks().forEach((t) => t.stop())
    setCameraActive(false)
  }

  const handleSearch = async () => {
    if (!searchQuery.trim()) return
    try {
      const res = await fetch(`/api/foods/search?q=${encodeURIComponent(searchQuery)}`)
      const data = await res.json()
      setSearchResults(data)
      setResults(null)
      setImageUrl(null)
    } catch {
      setError('Search failed')
    }
  }

  const selectSearchResult = async (foodId) => {
    try {
      const res = await fetch(`/api/food/${foodId}`)
      const data = await res.json()
      setResults({
        predictions: [{ food_id: foodId, confidence: 1.0, nutrition: data }],
        is_mock: false,
      })
      setSelectedIdx(0)
      setPortion(1.0)
      setSearchResults(null)
    } catch {
      setError('Failed to load food info')
    }
  }

  const addToDiary = async () => {
    if (!results || !results.predictions[selectedIdx]) return
    setAdding(true)
    const food = results.predictions[selectedIdx]
    try {
      await fetch('/api/diary', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          food_id: food.food_id,
          portion_multiplier: portion,
          meal_type: mealType,
        }),
      })
      onFoodAdded()
    } catch {
      setError('Failed to add to diary')
    } finally {
      setAdding(false)
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: handleUpload,
    accept: { 'image/jpeg': [], 'image/png': [], 'image/webp': [] },
    maxSize: 10 * 1024 * 1024,
    multiple: false,
    disabled: loading,
  })

  const currentPrediction = results?.predictions?.[selectedIdx]

  return (
    <div className="space-y-4">
      {/* Camera / Upload area */}
      {!results && !searchResults && (
        <div className="bg-white rounded-xl shadow-sm border border-green-100 overflow-hidden">
          {cameraActive ? (
            <div className="relative">
              <video ref={videoRef} autoPlay playsInline className="w-full max-h-80 object-cover" />
              <div className="absolute bottom-4 left-0 right-0 flex justify-center gap-3">
                <button
                  onClick={capturePhoto}
                  className="px-6 py-2.5 bg-green-600 text-white rounded-full font-medium shadow-lg hover:bg-green-700"
                >
                  Capture
                </button>
                <button
                  onClick={stopCamera}
                  className="px-4 py-2.5 bg-gray-800/70 text-white rounded-full"
                >
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <div className="p-6">
              <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
                  isDragActive ? 'border-green-400 bg-green-50' : 'border-gray-300 hover:border-green-400 hover:bg-green-50/50'
                }`}
              >
                <input {...getInputProps()} />
                {loading ? (
                  <div className="flex flex-col items-center gap-2">
                    <Loader2 className="animate-spin text-green-600" size={36} />
                    <p className="text-green-700 font-medium">Analyzing food...</p>
                  </div>
                ) : (
                  <>
                    <Upload className="mx-auto mb-3 text-gray-400" size={36} />
                    <p className="text-gray-600 font-medium">Drag & drop a food photo here</p>
                    <p className="text-gray-400 text-sm mt-1">or click to browse (JPG, PNG, WebP, max 10MB)</p>
                  </>
                )}
              </div>
              <div className="flex items-center gap-3 mt-4">
                <button
                  onClick={startCamera}
                  className="flex-1 flex items-center justify-center gap-2 py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm font-medium"
                >
                  <Camera size={16} />
                  Use Camera
                </button>
              </div>
            </div>
          )}
          <video ref={cameraActive ? undefined : videoRef} hidden={!cameraActive} />
        </div>
      )}

      {/* Manual search */}
      <div className="bg-white rounded-xl shadow-sm border border-green-100 p-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            placeholder="Search food manually (e.g. 'плов', 'pizza')..."
            className="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
          />
          <button
            onClick={handleSearch}
            className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
          >
            <Search size={16} />
          </button>
        </div>

        {searchResults && (
          <div className="mt-3 space-y-1">
            {searchResults.length === 0 && (
              <p className="text-sm text-gray-400 py-2">No results found</p>
            )}
            {searchResults.map((f) => (
              <button
                key={f.food_id}
                onClick={() => selectSearchResult(f.food_id)}
                className="w-full text-left px-3 py-2 rounded-lg hover:bg-green-50 transition-colors flex items-center justify-between"
              >
                <div>
                  <span className="font-medium text-gray-800">{f.name_en}</span>
                  <span className="ml-2 text-sm text-gray-400">{f.name_uz}</span>
                </div>
                <span className="text-sm text-green-600">{f.calories} kcal/100g</span>
              </button>
            ))}
            <button
              onClick={() => setSearchResults(null)}
              className="text-xs text-gray-400 hover:text-gray-600 mt-1"
            >
              Clear results
            </button>
          </div>
        )}
      </div>

      {/* Error */}
      {error && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm flex items-center justify-between">
          {error}
          <button onClick={() => setError(null)}><X size={16} /></button>
        </div>
      )}

      {/* Results */}
      {results && results.predictions.length > 0 && (
        <div className="space-y-4">
          {/* Uploaded image */}
          {imageUrl && (
            <div className="bg-white rounded-xl shadow-sm border border-green-100 overflow-hidden">
              <img src={imageUrl} alt="Food" className="w-full max-h-64 object-cover" />
            </div>
          )}

          {/* Top predictions */}
          <div className="bg-white rounded-xl shadow-sm border border-green-100 p-4">
            <h3 className="text-sm font-semibold text-gray-600 mb-3">Predictions</h3>
            <div className="flex gap-2">
              {results.predictions.map((pred, i) => (
                <button
                  key={pred.food_id}
                  onClick={() => { setSelectedIdx(i); setPortion(1.0) }}
                  className={`flex-1 p-3 rounded-lg border-2 transition-all text-left ${
                    i === selectedIdx
                      ? 'border-green-500 bg-green-50'
                      : 'border-gray-100 hover:border-gray-200'
                  }`}
                >
                  <p className="font-medium text-gray-800 text-sm truncate">
                    {pred.nutrition?.name_en || pred.food_id}
                  </p>
                  <p className="text-xs text-gray-400 truncate">
                    {pred.nutrition?.name_uz}
                  </p>
                  <div className="mt-1.5 flex items-center gap-1.5">
                    <div className="flex-1 h-1.5 bg-gray-100 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-green-500 rounded-full"
                        style={{ width: `${pred.confidence * 100}%` }}
                      />
                    </div>
                    <span className="text-xs text-gray-500">{(pred.confidence * 100).toFixed(0)}%</span>
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Nutrition details */}
          {currentPrediction && (
            <>
              <PortionSelector portion={portion} onChange={setPortion} />
              <NutritionCard
                nutrition={currentPrediction.nutrition}
                portionMultiplier={portion}
              />

              {/* Add to diary */}
              <div className="bg-white rounded-xl shadow-sm border border-green-100 p-4">
                <div className="flex items-center gap-3">
                  <select
                    value={mealType}
                    onChange={(e) => setMealType(e.target.value)}
                    className="px-3 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-green-500"
                  >
                    <option value="breakfast">Breakfast</option>
                    <option value="lunch">Lunch</option>
                    <option value="dinner">Dinner</option>
                    <option value="snack">Snack</option>
                  </select>
                  <button
                    onClick={addToDiary}
                    disabled={adding}
                    className="flex-1 py-2.5 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 disabled:opacity-50 transition-colors flex items-center justify-center gap-2"
                  >
                    {adding ? <Loader2 size={16} className="animate-spin" /> : null}
                    Add to Diary
                  </button>
                </div>
              </div>

              {/* New scan button */}
              <button
                onClick={() => { setResults(null); setImageUrl(null); setPortion(1.0) }}
                className="w-full py-2.5 bg-gray-100 text-gray-600 rounded-lg text-sm hover:bg-gray-200 transition-colors"
              >
                Scan Another Food
              </button>
            </>
          )}
        </div>
      )}
    </div>
  )
}
