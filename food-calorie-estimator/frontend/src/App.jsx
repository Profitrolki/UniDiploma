import React, { useState, useEffect, useCallback } from 'react'
import FoodScanner from './components/FoodScanner'
import FoodDiary from './components/FoodDiary'
import WeeklyView from './components/WeeklyView'
import WaterTracker from './components/WaterTracker'
import BMICalculator from './components/BMICalculator'
import { Camera, BookOpen, BarChart3, Droplets, Calculator } from 'lucide-react'

const TABS = [
  { id: 'scan', label: 'Scan', icon: Camera },
  { id: 'diary', label: 'Diary', icon: BookOpen },
  { id: 'week', label: 'Week', icon: BarChart3 },
  { id: 'water', label: 'Water', icon: Droplets },
  { id: 'bmi', label: 'BMI', icon: Calculator },
]

export default function App() {
  const [activeTab, setActiveTab] = useState('scan')
  const [diaryRefreshKey, setDiaryRefreshKey] = useState(0)
  const [calorieGoal, setCalorieGoal] = useState(2000)

  const refreshDiary = useCallback(() => {
    setDiaryRefreshKey((k) => k + 1)
  }, [])

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-white to-emerald-50">
      {/* Header */}
      <header className="bg-white border-b border-green-100 shadow-sm">
        <div className="max-w-4xl mx-auto px-4 py-3">
          <h1 className="text-xl font-bold text-green-800">
            Food Calorie Estimator
          </h1>
          <p className="text-xs text-green-600">AI-powered food recognition & nutrition tracking</p>
        </div>
      </header>

      {/* Tab navigation */}
      <nav className="bg-white border-b border-green-100 sticky top-0 z-10">
        <div className="max-w-4xl mx-auto px-4 flex gap-1 overflow-x-auto">
          {TABS.map((tab) => {
            const Icon = tab.icon
            const isActive = activeTab === tab.id
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-1.5 px-4 py-3 text-sm font-medium border-b-2 transition-colors whitespace-nowrap ${
                  isActive
                    ? 'border-green-600 text-green-700'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <Icon size={16} />
                {tab.label}
              </button>
            )
          })}
        </div>
      </nav>

      {/* Tab content */}
      <main className="max-w-4xl mx-auto px-4 py-6">
        {activeTab === 'scan' && (
          <FoodScanner
            onFoodAdded={() => {
              refreshDiary()
              setActiveTab('diary')
            }}
          />
        )}
        {activeTab === 'diary' && (
          <FoodDiary refreshKey={diaryRefreshKey} calorieGoal={calorieGoal} />
        )}
        {activeTab === 'week' && <WeeklyView calorieGoal={calorieGoal} />}
        {activeTab === 'water' && <WaterTracker />}
        {activeTab === 'bmi' && <BMICalculator onGoalChange={setCalorieGoal} />}
      </main>
    </div>
  )
}
