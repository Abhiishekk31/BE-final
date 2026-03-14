import { useState } from 'react'

const FIELDS = [
    { name: 'age', label: 'Age', type: 'number', placeholder: 'e.g. 55', min: 18, max: 100, unit: 'years', group: 'demographics' },
    { name: 'gender', label: 'Gender', type: 'select', options: [{ value: 1, label: 'Male' }, { value: 0, label: 'Female' }], group: 'demographics' },
    { name: 'bmi', label: 'BMI', type: 'number', placeholder: 'e.g. 27.5', min: 10, max: 60, step: 0.1, unit: 'kg/m²', group: 'body' },
    { name: 'systolic_bp', label: 'Systolic BP', type: 'number', placeholder: 'e.g. 140', min: 70, max: 250, unit: 'mmHg', group: 'clinical' },
    { name: 'diastolic_bp', label: 'Diastolic BP', type: 'number', placeholder: 'e.g. 90', min: 40, max: 160, unit: 'mmHg', group: 'clinical' },
    { name: 'cholesterol', label: 'Total Cholesterol', type: 'number', placeholder: 'e.g. 220', min: 80, max: 400, unit: 'mg/dL', group: 'clinical' },
    { name: 'diabetes', label: 'Diabetes', type: 'select', options: [{ value: 0, label: 'No' }, { value: 1, label: 'Yes' }], group: 'clinical' },
    { name: 'smoking', label: 'Smoking', type: 'select', options: [{ value: 0, label: 'No' }, { value: 1, label: 'Yes' }], group: 'lifestyle' },
    { name: 'alcohol', label: 'Alcohol Consumption', type: 'select', options: [{ value: 0, label: 'No' }, { value: 1, label: 'Yes' }], group: 'lifestyle' },
    { name: 'physical_activity', label: 'Physical Activity', type: 'select', options: [{ value: 0, label: 'Low' }, { value: 1, label: 'Medium' }, { value: 2, label: 'High' }], group: 'lifestyle' },
]

const GROUPS = [
    { id: 'demographics', title: 'Demographics', icon: '👤' },
    { id: 'body', title: 'Body Metrics', icon: '⚖️' },
    { id: 'clinical', title: 'Clinical Values', icon: '🩺' },
    { id: 'lifestyle', title: 'Lifestyle Factors', icon: '🏃' },
]

const DEFAULT_VALUES = {
    age: '', gender: 1, bmi: '', smoking: 0, alcohol: 0,
    physical_activity: 1, systolic_bp: '', diastolic_bp: '',
    cholesterol: '', diabetes: 0,
}

export default function InputForm({ onSubmit, loading }) {
    const [formData, setFormData] = useState(DEFAULT_VALUES)

    const handleChange = (name, value) => {
        setFormData(prev => ({ ...prev, [name]: value }))
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        const data = {}
        for (const field of FIELDS) {
            const val = formData[field.name]
            if (field.type === 'number' && (val === '' || val === undefined)) {
                return // validation — required
            }
            data[field.name] = Number(val)
        }
        onSubmit(data)
    }

    const isValid = FIELDS.every(f => {
        if (f.type === 'number') return formData[f.name] !== '' && formData[f.name] !== undefined
        return true
    })

    return (
        <form onSubmit={handleSubmit} className="space-y-8">
            <div className="text-center mb-8">
                <h2 className="font-display text-3xl font-bold bg-gradient-to-r from-white via-blue-200 to-primary-400 bg-clip-text text-transparent">
                    Patient Health Assessment
                </h2>
                <p className="text-gray-500 mt-2 text-sm">Enter patient vitals for heart attack risk analysis</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {GROUPS.map(group => (
                    <div key={group.id} className="glass-card p-6 space-y-4">
                        <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wider flex items-center gap-2">
                            <span>{group.icon}</span>
                            {group.title}
                        </h3>
                        <div className="space-y-4">
                            {FIELDS.filter(f => f.group === group.id).map(field => (
                                <div key={field.name}>
                                    <label className="label-text" htmlFor={field.name}>
                                        {field.label}
                                        {field.unit && <span className="text-gray-600 ml-1">({field.unit})</span>}
                                    </label>
                                    {field.type === 'number' ? (
                                        <input
                                            id={field.name}
                                            type="number"
                                            className="input-field"
                                            placeholder={field.placeholder}
                                            min={field.min}
                                            max={field.max}
                                            step={field.step || 1}
                                            value={formData[field.name]}
                                            onChange={(e) => handleChange(field.name, e.target.value)}
                                            required
                                        />
                                    ) : (
                                        <select
                                            id={field.name}
                                            className="select-field"
                                            value={formData[field.name]}
                                            onChange={(e) => handleChange(field.name, Number(e.target.value))}
                                        >
                                            {field.options.map(opt => (
                                                <option key={opt.value} value={opt.value} className="bg-surface-900">
                                                    {opt.label}
                                                </option>
                                            ))}
                                        </select>
                                    )}
                                </div>
                            ))}
                        </div>
                    </div>
                ))}
            </div>

            {/* Quick Fill Presets */}
            <div className="glass-card p-4">
                <div className="flex items-center justify-between flex-wrap gap-3">
                    <span className="text-xs text-gray-500">Quick Fill:</span>
                    <div className="flex gap-2 flex-wrap">
                        <button
                            type="button"
                            className="btn-secondary text-xs"
                            onClick={() => setFormData({
                                age: 35, gender: 1, bmi: 23.5, smoking: 0, alcohol: 0,
                                physical_activity: 2, systolic_bp: 118, diastolic_bp: 75,
                                cholesterol: 185, diabetes: 0,
                            })}
                        >
                            🟢 Low Risk Profile
                        </button>
                        <button
                            type="button"
                            className="btn-secondary text-xs"
                            onClick={() => setFormData({
                                age: 50, gender: 1, bmi: 28.0, smoking: 1, alcohol: 0,
                                physical_activity: 1, systolic_bp: 138, diastolic_bp: 88,
                                cholesterol: 230, diabetes: 0,
                            })}
                        >
                            🟡 Moderate Risk Profile
                        </button>
                        <button
                            type="button"
                            className="btn-secondary text-xs"
                            onClick={() => setFormData({
                                age: 62, gender: 1, bmi: 32.0, smoking: 1, alcohol: 1,
                                physical_activity: 0, systolic_bp: 165, diastolic_bp: 105,
                                cholesterol: 290, diabetes: 1,
                            })}
                        >
                            🔴 High Risk Profile
                        </button>
                    </div>
                </div>
            </div>

            {/* Submit Button */}
            <div className="flex justify-center">
                <button
                    type="submit"
                    disabled={loading || !isValid}
                    className="btn-primary text-lg px-12 py-4 flex items-center gap-3"
                >
                    {loading ? (
                        <>
                            <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                            </svg>
                            Analyzing...
                        </>
                    ) : (
                        <>
                            🔬 Analyze Heart Attack Risk
                        </>
                    )}
                </button>
            </div>
        </form>
    )
}
