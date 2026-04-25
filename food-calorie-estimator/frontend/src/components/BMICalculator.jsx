import React, { useState } from 'react'
import { Calculator, Target } from 'lucide-react'

export default function BMICalculator({ onGoalChange }) {
  const [form, setForm] = useState({
    weight_kg: '',
    height_cm: '',
    age: '',
    gender: 'male',
    activity_level: 'moderate',
  })
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleChange = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }))
  }

  const handleCalculate = async () => {
    setLoading(true)
    try {
      const res = await fetch('/api/bmi', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          weight_kg: parseFloat(form.weight_kg),
          height_cm: parseFloat(form.height_cm),
          age: parseInt(form.age),
          gender: form.gender,
          activity_level: form.activity_level,
        }),
      })
      if (!res.ok) throw new Error('Calculation failed')
      const data = await res.json()
      setResult(data)
    } catch {
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  const applyGoal = () => {
    if (result) {
      onGoalChange(result.recommended_calories)
    }
  }

  const bmiColor = result
    ? result.category === 'normal' ? 'text-green-600'
      : result.category === 'underweight' ? 'text-blue-600'
      : result.category === 'overweight' ? 'text-amber-600'
      : 'text-red-600'
    : ''

  const isValid = form.weight_kg && form.height_cm && form.age

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-xl shadow-sm border border-green-100 p-5">
        <div className="flex items-center gap-2 mb-4">
          <Calculator className="text-green-600" size={20} />
          <h3 className="font-semibold text-gray-800">BMI & Calorie Calculator</h3>
        </div>

        <div className="grid grid-cols-2 gap-3 mb-4">
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Weight (kg)</label>
            <input
              type="number"
              value={form.weight_kg}
              onChange={(e) => handleChange('weight_kg', e.target.value)}
              placeholder="70"
              className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-green-500"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Height (cm)</label>
            <input
              type="number"
              value={form.height_cm}
              onChange={(e) => handleChange('height_cm', e.target.value)}
              placeholder="175"
              className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-green-500"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Age</label>
            <input
              type="number"
              value={form.age}
              onChange={(e) => handleChange('age', e.target.value)}
              placeholder="25"
              className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-green-500"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Gender</label>
            <select
              value={form.gender}
              onChange={(e) => handleChange('gender', e.target.value)}
              className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-green-500"
            >
              <option value="male">Male</option>
              <option value="female">Female</option>
            </select>
          </div>
        </div>

        <div className="mb-4">
          <label className="block text-xs font-medium text-gray-500 mb-1">Activity Level</label>
          <select
            value={form.activity_level}
            onChange={(e) => handleChange('activity_level', e.target.value)}
            className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-green-500"
          >
            <option value="sedentary">Sedentary (desk job)</option>
            <option value="light">Light (1-3 days/week)</option>
            <option value="moderate">Moderate (3-5 days/week)</option>
            <option value="active">Active (6-7 days/week)</option>
            <option value="very_active">Very Active (athlete)</option>
          </select>
        </div>

        <button
          onClick={handleCalculate}
          disabled={!isValid || loading}
          className="w-full py-2.5 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 disabled:opacity-50 transition-colors"
        >
          Calculate
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="bg-white rounded-xl shadow-sm border border-green-100 p-5">
          <h3 className="font-semibold text-gray-800 mb-4">Your Results</h3>

          <div className="grid grid-cols-2 gap-3 mb-4">
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <p className={`text-3xl font-bold ${bmiColor}`}>{result.bmi}</p>
              <p className="text-xs text-gray-500 mt-1">BMI</p>
              <p className={`text-xs font-medium mt-0.5 ${bmiColor} capitalize`}>{result.category}</p>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <p className="text-3xl font-bold text-green-700">{result.tdee}</p>
              <p className="text-xs text-gray-500 mt-1">Daily Calories (TDEE)</p>
              <p className="text-xs text-gray-400">BMR: {result.bmr} kcal</p>
            </div>
          </div>

          <div className="mb-4">
            <p className="text-sm font-medium text-gray-600 mb-2">Suggested Macros</p>
            <div className="grid grid-cols-3 gap-2">
              <div className="text-center p-2 bg-blue-50 rounded-lg">
                <p className="font-bold text-blue-600">{result.macros_suggestion.protein_g}g</p>
                <p className="text-xs text-gray-500">Protein</p>
              </div>
              <div className="text-center p-2 bg-amber-50 rounded-lg">
                <p className="font-bold text-amber-600">{result.macros_suggestion.fat_g}g</p>
                <p className="text-xs text-gray-500">Fat</p>
              </div>
              <div className="text-center p-2 bg-green-50 rounded-lg">
                <p className="font-bold text-green-600">{result.macros_suggestion.carbs_g}g</p>
                <p className="text-xs text-gray-500">Carbs</p>
              </div>
            </div>
          </div>

          <button
            onClick={applyGoal}
            className="w-full py-2.5 bg-emerald-600 text-white rounded-lg font-medium hover:bg-emerald-700 transition-colors flex items-center justify-center gap-2"
          >
            <Target size={16} />
            Set {result.tdee} kcal as Daily Goal
          </button>
        </div>
      )}
    </div>
  )
}
