import React from 'react'
import { AlertTriangle, AlertCircle, Info } from 'lucide-react'

const SEVERITY_CONFIG = {
  high: {
    bg: 'bg-red-50',
    border: 'border-red-200',
    badge: 'bg-red-100 text-red-700',
    icon: AlertTriangle,
    iconColor: 'text-red-500',
  },
  medium: {
    bg: 'bg-orange-50',
    border: 'border-orange-200',
    badge: 'bg-orange-100 text-orange-700',
    icon: AlertCircle,
    iconColor: 'text-orange-500',
  },
  low: {
    bg: 'bg-yellow-50',
    border: 'border-yellow-200',
    badge: 'bg-yellow-100 text-yellow-700',
    icon: Info,
    iconColor: 'text-yellow-600',
  },
}

const DAMAGE_LABELS = {
  scratch: 'Scratch / Царапина',
  dent: 'Dent / Вмятина',
  broken_glass: 'Broken Glass / Разбитое стекло',
  broken_lamp: 'Broken Lamp / Разбитая фара',
  flat_tire: 'Flat Tire / Спущенная шина',
  bumper_damage: 'Bumper Damage / Повреждение бампера',
  body_panel_damage: 'Body Panel Damage / Повреждение кузова',
}

export default function DamageSummary({ detections }) {
  if (!detections || detections.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8 text-center">
        <p className="text-slate-500">No damages detected in the uploaded images.</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div className="p-4 border-b border-slate-100">
        <h3 className="font-semibold text-slate-800">Damage Summary</h3>
        <p className="text-sm text-slate-500">
          {detections.length} damage{detections.length !== 1 ? 's' : ''} detected across all images
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-slate-50">
              <th className="text-left py-3 px-4 font-medium text-slate-600">#</th>
              <th className="text-left py-3 px-4 font-medium text-slate-600">Damage Type</th>
              <th className="text-left py-3 px-4 font-medium text-slate-600">Confidence</th>
              <th className="text-left py-3 px-4 font-medium text-slate-600">Severity</th>
              <th className="text-left py-3 px-4 font-medium text-slate-600">Area %</th>
            </tr>
          </thead>
          <tbody>
            {detections.map((d, i) => {
              const sev = SEVERITY_CONFIG[d.severity]
              const Icon = sev.icon
              return (
                <tr key={i} className={`border-t border-slate-100 ${sev.bg}`}>
                  <td className="py-3 px-4 text-slate-400">{i + 1}</td>
                  <td className="py-3 px-4 font-medium text-slate-800">
                    {DAMAGE_LABELS[d.damage_type] || d.damage_type}
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-2">
                      <div className="w-16 h-2 bg-slate-200 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-blue-500 rounded-full"
                          style={{ width: `${d.confidence * 100}%` }}
                        />
                      </div>
                      <span className="text-slate-600">{(d.confidence * 100).toFixed(1)}%</span>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium ${sev.badge}`}>
                      <Icon size={12} />
                      {d.severity.toUpperCase()}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-slate-600">{d.area_percent?.toFixed(1)}%</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
