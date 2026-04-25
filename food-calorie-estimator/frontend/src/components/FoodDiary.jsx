import React, { useState, useEffect } from 'react'
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts'
import { Trash2, Download, Utensils } from 'lucide-react'

const MEAL_ICONS = {
  breakfast: '🌅',
  lunch: '☀️',
  dinner: '🌙',
  snack: '🍪',
}

const MACRO_COLORS = ['#3b82f6', '#f59e0b', '#22c55e']

export default function FoodDiary({ refreshKey, calorieGoal = 2000 }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  const fetchDiary = async () => {
    setLoading(true)
    try {
      const res = await fetch('/api/diary/today')
      const json = await res.json()
      setData(json)
    } catch {
      setData(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchDiary() }, [refreshKey])

  const handleDelete = async (id) => {
    await fetch(`/api/diary/${id}`, { method: 'DELETE' })
    fetchDiary()
  }

  const handleExport = () => {
    window.open('/api/diary/export', '_blank')
  }

  if (loading) {
    return <div className="text-center py-12 text-gray-400">Loading diary...</div>
  }

  if (!data) {
    return <div className="text-center py-12 text-red-400">Failed to load diary</div>
  }

  const { entries, totals } = data
  const calProgress = Math.min((totals.calories / calorieGoal) * 100, 100)

  const macroData = [
    { name: 'Protein', value: totals.protein, color: MACRO_COLORS[0] },
    { name: 'Fat', value: totals.fat, color: MACRO_COLORS[1] },
    { name: 'Carbs', value: totals.carbs, color: MACRO_COLORS[2] },
  ]

  return (
    <div className="space-y-4">
      {/* Calorie progress */}
      <div className="bg-white rounded-xl shadow-sm border border-green-100 p-5">
        <div className="flex items-center justify-between mb-2">
          <h3 className="font-semibold text-gray-800">Today's Calories</h3>
          <span className="text-sm text-gray-500">{data.date}</span>
        </div>
        <div className="flex items-end gap-2 mb-2">
          <span className="text-3xl font-bold text-green-700">{Math.round(totals.calories)}</span>
          <span className="text-gray-400 text-sm pb-1">/ {calorieGoal} kcal</span>
        </div>
        <div className="w-full h-3 bg-gray-100 rounded-full overflow-hidden">
          <div
            className={`h-full rounded-full transition-all duration-500 ${
              calProgress > 100 ? 'bg-red-500' : calProgress > 80 ? 'bg-amber-500' : 'bg-green-500'
            }`}
            style={{ width: `${Math.min(calProgress, 100)}%` }}
          />
        </div>
        <p className="text-xs text-gray-400 mt-1">
          {calProgress >= 100
            ? 'Goal reached!'
            : `${Math.round(calorieGoal - totals.calories)} kcal remaining`}
        </p>
      </div>

      {/* Macro summary */}
      {totals.calories > 0 && (
        <div className="bg-white rounded-xl shadow-sm border border-green-100 p-4">
          <h3 className="font-semibold text-gray-800 mb-3">Macro Distribution</h3>
          <div className="flex items-center gap-4">
            <div style={{ width: 140, height: 140 }}>
              <ResponsiveContainer>
                <PieChart>
                  <Pie
                    data={macroData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    innerRadius={35}
                    outerRadius={60}
                    paddingAngle={3}
                    strokeWidth={0}
                  >
                    {macroData.map((entry, i) => (
                      <Cell key={i} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v) => `${v}g`} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="flex-1 space-y-2">
              {macroData.map((m) => (
                <div key={m.name} className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full" style={{ background: m.color }} />
                  <span className="text-sm text-gray-600 flex-1">{m.name}</span>
                  <span className="text-sm font-bold text-gray-800">{m.value}g</span>
                </div>
              ))}
              <div className="flex items-center gap-2 pt-1 border-t border-gray-100">
                <div className="w-3 h-3 rounded-full bg-purple-500" />
                <span className="text-sm text-gray-600 flex-1">Fiber</span>
                <span className="text-sm font-bold text-gray-800">{totals.fiber}g</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Entries list */}
      <div className="bg-white rounded-xl shadow-sm border border-green-100 overflow-hidden">
        <div className="flex items-center justify-between p-4 border-b border-gray-100">
          <h3 className="font-semibold text-gray-800">
            <Utensils size={16} className="inline mr-1.5 text-green-600" />
            Meals ({entries.length})
          </h3>
          {entries.length > 0 && (
            <button
              onClick={handleExport}
              className="flex items-center gap-1 text-xs text-green-600 hover:text-green-800"
            >
              <Download size={14} />
              Export CSV
            </button>
          )}
        </div>

        {entries.length === 0 ? (
          <div className="p-8 text-center text-gray-400">
            <p>No meals logged today</p>
            <p className="text-xs mt-1">Use the Scan tab to add food</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-50">
            {entries.map((entry) => (
              <div key={entry.id} className="flex items-center gap-3 px-4 py-3 hover:bg-gray-50">
                <span className="text-xl">{MEAL_ICONS[entry.meal_type] || '🍽️'}</span>
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-800 text-sm truncate">{entry.food_name}</p>
                  <p className="text-xs text-gray-400">
                    {entry.portion_g}g · {entry.meal_type}
                  </p>
                </div>
                <div className="text-right">
                  <p className="font-bold text-green-700 text-sm">{Math.round(entry.calories)} kcal</p>
                  <p className="text-xs text-gray-400">
                    P:{entry.protein}g F:{entry.fat}g C:{entry.carbs}g
                  </p>
                </div>
                <button
                  onClick={() => handleDelete(entry.id)}
                  className="p-1.5 text-gray-300 hover:text-red-500 transition-colors"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
