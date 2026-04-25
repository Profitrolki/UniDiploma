import React from 'react'
import MacroChart from './MacroChart'

const MACRO_COLORS = {
  protein: '#3b82f6',  // blue
  fat: '#f59e0b',      // amber
  carbs: '#22c55e',    // green
  fiber: '#8b5cf6',    // purple
}

export default function NutritionCard({ nutrition, portionMultiplier = 1.0 }) {
  if (!nutrition) return null

  const per100 = nutrition.per_100g
  const portion_g = nutrition.portion_g * portionMultiplier
  const scale = portion_g / 100

  const perPortion = {
    calories: Math.round(per100.calories * scale),
    protein: +(per100.protein * scale).toFixed(1),
    fat: +(per100.fat * scale).toFixed(1),
    carbs: +(per100.carbs * scale).toFixed(1),
    fiber: +(per100.fiber * scale).toFixed(1),
  }

  const macroData = [
    { name: 'Protein', value: perPortion.protein, color: MACRO_COLORS.protein },
    { name: 'Fat', value: perPortion.fat, color: MACRO_COLORS.fat },
    { name: 'Carbs', value: perPortion.carbs, color: MACRO_COLORS.carbs },
  ]

  return (
    <div className="bg-white rounded-xl shadow-sm border border-green-100 overflow-hidden">
      {/* Header */}
      <div className="p-4 bg-gradient-to-r from-green-600 to-emerald-600 text-white">
        <h3 className="font-bold text-lg">{nutrition.name_en}</h3>
        <p className="text-green-100 text-sm">{nutrition.name_uz}</p>
        {nutrition.description && (
          <p className="text-green-200 text-xs mt-1">{nutrition.description}</p>
        )}
      </div>

      <div className="p-4">
        {/* Calories headline */}
        <div className="text-center mb-4">
          <p className="text-4xl font-bold text-green-700">{perPortion.calories}</p>
          <p className="text-sm text-gray-500">
            kcal per {Math.round(portion_g)}g portion
          </p>
        </div>

        {/* Macro pie chart */}
        <div className="flex justify-center mb-4">
          <MacroChart data={macroData} />
        </div>

        {/* Macro grid */}
        <div className="grid grid-cols-4 gap-2 mb-4">
          {[
            { label: 'Protein', value: perPortion.protein, unit: 'g', color: 'blue' },
            { label: 'Fat', value: perPortion.fat, unit: 'g', color: 'amber' },
            { label: 'Carbs', value: perPortion.carbs, unit: 'g', color: 'green' },
            { label: 'Fiber', value: perPortion.fiber, unit: 'g', color: 'purple' },
          ].map((m) => (
            <div key={m.label} className={`text-center p-2 rounded-lg bg-${m.color}-50`}>
              <p className={`text-lg font-bold text-${m.color}-600`}>{m.value}</p>
              <p className="text-xs text-gray-500">{m.unit}</p>
              <p className="text-xs font-medium text-gray-600">{m.label}</p>
            </div>
          ))}
        </div>

        {/* Per 100g reference */}
        <details className="text-xs text-gray-400">
          <summary className="cursor-pointer hover:text-gray-600">Per 100g values</summary>
          <div className="mt-1 flex gap-3 flex-wrap">
            <span>{per100.calories} kcal</span>
            <span>P: {per100.protein}g</span>
            <span>F: {per100.fat}g</span>
            <span>C: {per100.carbs}g</span>
            <span>Fiber: {per100.fiber}g</span>
          </div>
        </details>
      </div>
    </div>
  )
}
