import React, { useState, useEffect } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine,
} from 'recharts'

export default function WeeklyView({ calorieGoal = 2000 }) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    (async () => {
      try {
        const res = await fetch('/api/diary/week')
        const json = await res.json()
        // Format dates for display
        const formatted = json.map((d) => ({
          ...d,
          day: new Date(d.date).toLocaleDateString('en', { weekday: 'short' }),
        }))
        setData(formatted)
      } catch {
        setData([])
      } finally {
        setLoading(false)
      }
    })()
  }, [])

  if (loading) {
    return <div className="text-center py-12 text-gray-400">Loading weekly data...</div>
  }

  const daysWithData = data.filter((d) => d.calories > 0)
  const avgCalories = daysWithData.length > 0
    ? Math.round(daysWithData.reduce((s, d) => s + d.calories, 0) / daysWithData.length)
    : 0
  const avgProtein = daysWithData.length > 0
    ? Math.round(daysWithData.reduce((s, d) => s + d.protein, 0) / daysWithData.length)
    : 0
  const avgFat = daysWithData.length > 0
    ? Math.round(daysWithData.reduce((s, d) => s + d.fat, 0) / daysWithData.length)
    : 0
  const avgCarbs = daysWithData.length > 0
    ? Math.round(daysWithData.reduce((s, d) => s + d.carbs, 0) / daysWithData.length)
    : 0

  return (
    <div className="space-y-4">
      {/* Weekly calorie chart */}
      <div className="bg-white rounded-xl shadow-sm border border-green-100 p-5">
        <h3 className="font-semibold text-gray-800 mb-4">Weekly Calorie Trend</h3>
        <div style={{ width: '100%', height: 280 }}>
          <ResponsiveContainer>
            <BarChart data={data} margin={{ top: 5, right: 5, bottom: 5, left: -10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis
                dataKey="day"
                tick={{ fontSize: 12, fill: '#9ca3af' }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tick={{ fontSize: 12, fill: '#9ca3af' }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                contentStyle={{
                  borderRadius: '8px',
                  border: '1px solid #e5e7eb',
                  fontSize: '12px',
                }}
                formatter={(value) => [`${Math.round(value)} kcal`, 'Calories']}
              />
              <ReferenceLine
                y={calorieGoal}
                stroke="#ef4444"
                strokeDasharray="5 5"
                label={{
                  value: `Goal: ${calorieGoal}`,
                  position: 'right',
                  fontSize: 10,
                  fill: '#ef4444',
                }}
              />
              <Bar
                dataKey="calories"
                radius={[6, 6, 0, 0]}
                fill="#22c55e"
                maxBarSize={48}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Weekly averages */}
      <div className="bg-white rounded-xl shadow-sm border border-green-100 p-5">
        <h3 className="font-semibold text-gray-800 mb-3">Weekly Averages</h3>
        {daysWithData.length === 0 ? (
          <p className="text-gray-400 text-sm">No data for this week yet</p>
        ) : (
          <div className="grid grid-cols-4 gap-3">
            <div className="text-center p-3 bg-green-50 rounded-lg">
              <p className="text-2xl font-bold text-green-700">{avgCalories}</p>
              <p className="text-xs text-gray-500">kcal/day</p>
            </div>
            <div className="text-center p-3 bg-blue-50 rounded-lg">
              <p className="text-2xl font-bold text-blue-600">{avgProtein}g</p>
              <p className="text-xs text-gray-500">Protein</p>
            </div>
            <div className="text-center p-3 bg-amber-50 rounded-lg">
              <p className="text-2xl font-bold text-amber-600">{avgFat}g</p>
              <p className="text-xs text-gray-500">Fat</p>
            </div>
            <div className="text-center p-3 bg-emerald-50 rounded-lg">
              <p className="text-2xl font-bold text-emerald-600">{avgCarbs}g</p>
              <p className="text-xs text-gray-500">Carbs</p>
            </div>
          </div>
        )}
        <p className="text-xs text-gray-400 mt-2">
          Based on {daysWithData.length} day{daysWithData.length !== 1 ? 's' : ''} with logged meals
        </p>
      </div>
    </div>
  )
}
